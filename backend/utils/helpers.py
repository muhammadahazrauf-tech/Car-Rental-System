"""Small helpers shared by every controller."""
import datetime as dt

from bson import ObjectId
from bson.errors import InvalidId
from flask import jsonify, request


def clean(value):
    """Make Mongo documents JSON friendly and hide password hashes."""
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, (dt.datetime, dt.date)):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items() if k != "password_hash"}
    if isinstance(value, list):
        return [clean(v) for v in value]
    return value


def fail(message, code=400):
    return jsonify({"error": message}), code


def to_oid(value):
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None


def parse_date(value):
    try:
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def page_args(default_limit=12, max_limit=100):
    """Read ?page= and ?limit= safely."""
    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        page = 1
    try:
        limit = min(max_limit, max(1, int(request.args.get("limit", default_limit))))
    except ValueError:
        limit = default_limit
    return page, limit


def paged(items, total, page, limit):
    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": max(1, -(-total // limit)),
    }
