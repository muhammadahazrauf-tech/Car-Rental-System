"""Schema validation: $jsonSchema rules for every collection.

Run once:  python database/schema/validators.py
MongoDB itself will now reject bad documents, even if the API has a bug.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "backend"))
from config.db import db  # noqa: E402

DATE_TEXT = {"bsonType": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}

USERS = {
    "bsonType": "object",
    "required": ["name", "email", "password_hash", "role", "created_at"],
    "properties": {
        "name": {"bsonType": "string", "minLength": 1},
        "email": {"bsonType": "string", "pattern": r"^.+@.+\..+$"},
        "password_hash": {"bsonType": "string"},
        "role": {"enum": ["user", "admin"]},
        "bookings_count": {"bsonType": "number"},
        "created_at": {"bsonType": "date"},
    },
}

CARS = {
    "bsonType": "object",
    "required": ["name", "brand", "type", "price_per_day", "available", "created_at"],
    "properties": {
        "name": {"bsonType": "string", "minLength": 1},
        "brand": {"bsonType": "string", "minLength": 1},
        "type": {"enum": ["Hatchback", "Sedan", "SUV", "Van", "Luxury"]},
        "seats": {"bsonType": "int", "minimum": 1, "maximum": 20},
        "transmission": {"enum": ["Automatic", "Manual"]},
        "fuel": {"enum": ["Petrol", "Diesel", "Hybrid", "Electric"]},
        "price_per_day": {"bsonType": "number", "minimum": 1},
        "available": {"bsonType": "bool"},
        "booking_count": {"bsonType": "number"},
        "revenue": {"bsonType": "number"},
        "created_at": {"bsonType": "date"},
    },
}

BOOKINGS = {
    "bsonType": "object",
    "required": ["car_id", "user_id", "start_date", "end_date", "days", "total_price", "status", "created_at"],
    "properties": {
        "car_id": {"bsonType": "objectId"},
        "user_id": {"bsonType": "objectId"},
        "start_date": DATE_TEXT,
        "end_date": DATE_TEXT,
        "days": {"bsonType": "int", "minimum": 1},
        "total_price": {"bsonType": "number", "minimum": 0},
        "status": {"enum": ["confirmed", "completed", "cancelled"]},
        "created_at": {"bsonType": "date"},
    },
}

SCHEMAS = {"users": USERS, "cars": CARS, "bookings": BOOKINGS}


def apply_validators():
    existing = db.list_collection_names()
    for name, schema in SCHEMAS.items():
        options = {
            "validator": {"$jsonSchema": schema},
            "validationLevel": "strict",
            "validationAction": "error",
        }
        if name in existing:
            db.command({"collMod": name, **options})
        else:
            db.create_collection(name, **options)
        print(f"validator applied to {name}")


def demo_rejection():
    """Try to insert a bad car so you can screenshot the rejection."""
    try:
        db.cars.insert_one({"name": "Bad", "brand": "X", "type": "Spaceship",
                            "price_per_day": -5, "available": True})
    except Exception as e:  # noqa: BLE001
        print("bad document rejected:", type(e).__name__, "(code", getattr(e, "code", "?"), ")")


if __name__ == "__main__":
    apply_validators()
    demo_rejection()
