from flask import Blueprint

from controllers import car_controller as c
from middleware.auth import auth_required

bp = Blueprint("cars", __name__, url_prefix="/api/cars")
admin = auth_required(admin=True)

bp.get("")(c.list_cars)
bp.get("/<car_id>/booked-dates")(c.booked_dates)
bp.post("")(admin(c.add_car))
bp.put("/<car_id>")(admin(c.update_car))
bp.delete("/<car_id>")(admin(c.delete_car))
