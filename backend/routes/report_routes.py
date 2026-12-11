from flask import Blueprint

from controllers import report_controller as c
from middleware.auth import auth_required

bp = Blueprint("reports", __name__, url_prefix="/api")
admin = auth_required(admin=True)

bp.get("/stats")(admin(c.stats))
bp.get("/reports/revenue-by-type")(admin(c.revenue_by_type))
bp.get("/reports/monthly-revenue")(admin(c.monthly_revenue))
bp.get("/reports/top-cars")(admin(c.top_cars))
