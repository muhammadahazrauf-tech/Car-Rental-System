from flask import Blueprint

from controllers import ai_controller as c
from middleware.auth import auth_required

bp = Blueprint("ai", __name__, url_prefix="/api/ai")

bp.post("/chat")(auth_required()(c.chat))
