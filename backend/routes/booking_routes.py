from flask import Blueprint

from controllers import booking_controller as c
from middleware.auth import auth_required

bp = Blueprint("bookings", __name__, url_prefix="/api/bookings")

bp.post("")(auth_required()(c.create_booking))
bp.get("/my")(auth_required()(c.my_bookings))
bp.get("")(auth_required(admin=True)(c.all_bookings))
bp.patch("/<booking_id>/cancel")(auth_required()(c.cancel_booking))
