from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class HotelRoomType(models.Model):
    _name = "hotel.room.type"
    _description = "Tipe Kamar"
    _order = "name"

    name = fields.Char(string="Nama Tipe Kamar", required=True)
    capacity = fields.Integer(
        string="Kapasitas (Dewasa)",
        required=True,
        default=2,
        help="Jumlah dewasa maksimal untuk tipe kamar ini.",
    )
    active = fields.Boolean(string="Aktif", default=True)

    @api.constrains("capacity")
    def _check_capacity(self):
        for room_type in self:
            if room_type.capacity < 1:
                raise ValidationError(
                    _("Kapasitas tipe kamar %(name)s minimal 1 orang.", name=room_type.name)
                )
