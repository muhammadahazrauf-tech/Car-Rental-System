"""Register, login and 'who am I'."""
import datetime as dt

from flask import g, jsonify, request
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash

from config.db import db
from middleware.auth import make_token
from utils.helpers import clean, fail


def register():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    if not name or "@" not in email:
        return fail("Enter your name and a valid email")
    if len(password) < 6:
        return fail("Password must be at least 6 characters")
    user = {
        "name": name,
        "email": email,
        "password_hash": generate_password_hash(password),
        "role": "user",
        "bookings_count": 0,
        "created_at": dt.datetime.now(dt.timezone.utc),
    }
    try:
        user["_id"] = db.users.insert_one(user).inserted_id
    except DuplicateKeyError:
        return fail("That email is already registered", 409)
    return jsonify({"token": make_token(user), "user": clean(user)}), 201


def login():
    data = request.get_json(silent=True) or {}
    user = db.users.find_one({"email": str(data.get("email", "")).strip().lower()})
    if not user or not check_password_hash(user["password_hash"], str(data.get("password", ""))):
        return fail("Wrong email or password", 401)
    return jsonify({"token": make_token(user), "user": clean(user)})


def me():
    return jsonify(clean(g.user))
