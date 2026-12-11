from flask import Blueprint

from controllers import auth_controller as c
from middleware.auth import auth_required

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

bp.post("/register")(c.register)
bp.post("/login")(c.login)
bp.get("/me")(auth_required()(c.me))
