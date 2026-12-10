from datetime import date

from odoo.exceptions import UserError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestHotelReservation(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.guest = cls.env["res.partner"].create({"name": "Budi Santoso"})
        cls.room_deluxe = cls.env["hotel.room.type"].create(
            {"name": "Deluxe", "capacity": 2}
        )
        cls.room_family = cls.env["hotel.room.type"].create(
            {"name": "Family", "capacity": 4}
        )

    def _create_reservation(self, **overrides):
        vals = {
            "partner_id": self.guest.id,
            "room_type_id": self.room_deluxe.id,
            "checkin_date": date(2027, 1, 10),
            "checkout_date": date(2027, 1, 12),
            "adults": 2,
        }
        vals.update(overrides)
        return self.env["hotel.reservation"].create(vals)

    # ------------------------------------------------------------------
    # Pembuatan & hitungan
    # ------------------------------------------------------------------
    def test_create_valid_reservation(self):
        reservation = self._create_reservation()
        self.assertEqual(reservation.state, "pending")
        self.assertEqual(reservation.nights, 2)
        self.assertTrue(reservation.name.startswith("RSV/"))

    def test_one_night_is_allowed(self):
        reservation = self._create_reservation(checkout_date=date(2027, 1, 11))
        self.assertEqual(reservation.nights, 1)

    # ------------------------------------------------------------------
    # Aturan tanggal
    # ------------------------------------------------------------------
    def test_checkout_same_day_rejected(self):
        with self.assertRaisesRegex(ValidationError, "minimal 1 malam"):
            self._create_reservation(checkout_date=date(2027, 1, 10))

    def test_checkout_before_checkin_rejected(self):
        with self.assertRaisesRegex(ValidationError, "minimal 1 malam"):
            self._create_reservation(checkout_date=date(2027, 1, 9))

    def test_write_invalid_dates_rejected(self):
        reservation = self._create_reservation()
        with self.assertRaisesRegex(ValidationError, "minimal 1 malam"):
            reservation.checkin_date = date(2027, 1, 15)

    # ------------------------------------------------------------------
    # Aturan kapasitas
    # ------------------------------------------------------------------
    def test_adults_equal_capacity_allowed(self):
        reservation = self._create_reservation(
            room_type_id=self.room_family.id, adults=4
        )
        self.assertEqual(reservation.adults, 4)

    def test_adults_over_capacity_rejected(self):
        with self.assertRaisesRegex(ValidationError, "melebihi kapasitas"):
            self._create_reservation(adults=3)

    def test_change_to_smaller_room_type_rejected(self):
        reservation = self._create_reservation(
            room_type_id=self.room_family.id, adults=3
        )
        with self.assertRaisesRegex(ValidationError, "melebihi kapasitas"):
            reservation.room_type_id = self.room_deluxe

    def test_zero_adults_rejected(self):
        with self.assertRaisesRegex(ValidationError, "minimal 1 orang"):
            self._create_reservation(adults=0)

    def test_room_type_capacity_minimum(self):
        with self.assertRaisesRegex(ValidationError, "minimal 1 orang"):
            self.env["hotel.room.type"].create({"name": "Rusak", "capacity": 0})

    # ------------------------------------------------------------------
    # Transisi status
    # ------------------------------------------------------------------
    def test_full_flow(self):
        reservation = self._create_reservation()
        reservation.action_confirm()
        self.assertEqual(reservation.state, "confirmed")
        reservation.action_check_in()
        self.assertEqual(reservation.state, "checked_in")
        reservation.action_check_out()
        self.assertEqual(reservation.state, "checked_out")

    def test_check_in_from_pending_rejected(self):
        reservation = self._create_reservation()
        with self.assertRaises(UserError):
            reservation.action_check_in()

    def test_check_out_from_confirmed_rejected(self):
        reservation = self._create_reservation()
        reservation.action_confirm()
        with self.assertRaises(UserError):
            reservation.action_check_out()

    def test_cancel_and_reset(self):
        reservation = self._create_reservation()
        reservation.action_confirm()
        reservation.action_cancel()
        self.assertEqual(reservation.state, "cancelled")
        reservation.action_reset_to_pending()
        self.assertEqual(reservation.state, "pending")

    def test_cancel_checked_in_rejected(self):
        reservation = self._create_reservation()
        reservation.action_confirm()
        reservation.action_check_in()
        with self.assertRaises(UserError):
            reservation.action_cancel()

    def test_cancel_checked_out_rejected(self):
        reservation = self._create_reservation()
        reservation.action_confirm()
        reservation.action_check_in()
        reservation.action_check_out()
        with self.assertRaises(UserError):
            reservation.action_cancel()
