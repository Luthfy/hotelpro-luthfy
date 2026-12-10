{
    "name": "Hotel",
    "version": "18.0.1.0.0",
    "summary": "Manajemen reservasi hotel",
    "category": "Services",
    "license": "LGPL-3",
    "depends": ["base", "mail"],
    "data": [
        "security/ir.model.access.csv",
        "data/ir_sequence.xml",
        "views/hotel_room_type_views.xml",
        "views/hotel_reservation_views.xml",
        "views/hotel_menus.xml",
    ],
    "application": True,
    "installable": True,
}
