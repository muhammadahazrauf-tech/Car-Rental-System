"""Login check and role check (access control)."""
import datetime as dt
from functools import wraps

import jwt
from flask import g, request

from config import settings
from config.db import db
from utils.helpers import fail, to_oid


def make_token(user):
    exp = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=settings.JWT_HOURS)
    return jwt.encode({"sub": str(user["_id"]), "exp": exp}, settings.SECRET_KEY, algorithm="HS256")


def read_user():
    """Return (user, error_response) from the Authorization header."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None, fail("Please log in first", 401)
    try:
        payload = jwt.decode(header[7:], settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None, fail("Session expired, please log in again", 401)
    user = db.users.find_one({"_id": to_oid(payload.get("sub"))})
    return (user, None) if user else (None, fail("User not found", 401))


def auth_required(admin=False):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user, error = read_user()
            if error:
                return error
            if admin and user.get("role") != "admin":
                return fail("Admin access only", 403)
            g.user = user
            return fn(*args, **kwargs)

        return wrapper

    return decorator
