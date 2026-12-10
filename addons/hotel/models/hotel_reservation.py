from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class HotelReservation(models.Model):
    _name = "hotel.reservation"
    _description = "Reservasi Hotel"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "checkin_date desc, id desc"

    name = fields.Char(
        string="No. Reservasi",
        required=True,
        readonly=True,
        copy=False,
        default=lambda self: _("Baru"),
    )
    partner_id = fields.Many2one(
        "res.partner", string="Tamu", required=True, tracking=True
    )
    room_type_id = fields.Many2one(
        "hotel.room.type", string="Tipe Kamar", required=True, tracking=True
    )
    checkin_date = fields.Date(string="Tanggal Check-in", required=True, tracking=True)
    checkout_date = fields.Date(string="Tanggal Check-out", required=True, tracking=True)
    adults = fields.Integer(string="Jumlah Dewasa", required=True, default=1, tracking=True)
    nights = fields.Integer(
        string="Jumlah Malam", compute="_compute_nights", store=True
    )
    state = fields.Selection(
        [
            ("pending", "Pending"),
            ("confirmed", "Confirmed"),
            ("checked_in", "Check-in"),
            ("checked_out", "Check-out"),
            ("cancelled", "Dibatalkan"),
        ],
        string="Status",
        required=True,
        default="pending",
        copy=False,
        tracking=True,
    )

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", _("Baru")) == _("Baru"):
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "hotel.reservation"
                ) or _("Baru")
        return super().create(vals_list)

    # ------------------------------------------------------------------
    # Compute
    # ------------------------------------------------------------------
    @api.depends("checkin_date", "checkout_date")
    def _compute_nights(self):
        for reservation in self:
            if reservation.checkin_date and reservation.checkout_date:
                delta = reservation.checkout_date - reservation.checkin_date
                reservation.nights = max(delta.days, 0)
            else:
                reservation.nights = 0

    # ------------------------------------------------------------------
    # Constraints
    # ------------------------------------------------------------------
    @api.constrains("checkin_date", "checkout_date")
    def _check_dates(self):
        for reservation in self:
            if reservation.checkout_date <= reservation.checkin_date:
                raise ValidationError(
                    _("Tanggal check-out harus setelah tanggal check-in (minimal 1 malam).")
                )

    @api.constrains("adults", "room_type_id")
    def _check_adults(self):
        for reservation in self:
            if reservation.adults < 1:
                raise ValidationError(_("Jumlah dewasa minimal 1 orang."))
            capacity = reservation.room_type_id.capacity
            if reservation.adults > capacity:
                raise ValidationError(
                    _(
                        "Jumlah dewasa (%(adults)s) melebihi kapasitas tipe kamar "
                        "%(room_type)s (%(capacity)s orang).",
                        adults=reservation.adults,
                        room_type=reservation.room_type_id.name,
                        capacity=capacity,
                    )
                )

    # ------------------------------------------------------------------
    # Transisi status
    # ------------------------------------------------------------------
    def _check_state(self, allowed_states, message):
        for reservation in self:
            if reservation.state not in allowed_states:
                raise UserError(message)

    def action_confirm(self):
        self._check_state(
            ("pending",),
            _("Hanya reservasi berstatus Pending yang bisa dikonfirmasi."),
        )
        self.write({"state": "confirmed"})

    def action_check_in(self):
        self._check_state(
            ("confirmed",),
            _("Hanya reservasi berstatus Confirmed yang bisa di-check-in."),
        )
        self.write({"state": "checked_in"})

    def action_check_out(self):
        self._check_state(
            ("checked_in",),
            _("Hanya reservasi berstatus Check-in yang bisa di-check-out."),
        )
        self.write({"state": "checked_out"})

    def action_cancel(self):
        self._check_state(
            ("pending", "confirmed"),
            _("Hanya reservasi berstatus Pending atau Confirmed yang bisa dibatalkan."),
        )
        self.write({"state": "cancelled"})

    def action_reset_to_pending(self):
        self._check_state(
            ("cancelled",),
            _("Hanya reservasi yang Dibatalkan yang bisa dikembalikan ke Pending."),
        )
        self.write({"state": "pending"})
