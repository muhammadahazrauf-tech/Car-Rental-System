"""Car CRUD, search and pagination."""
import datetime as dt
import re

from flask import jsonify, request

from config.db import db
from utils.helpers import clean, fail, page_args, paged, to_oid
from utils.realtime import announce

CASTS = {
    "name": str, "brand": str, "type": str, "seats": int, "transmission": str,
    "fuel": str, "price_per_day": float, "image": str, "description": str, "available": bool,
}


def read_car_fields(data):
    """Pick only known fields and convert them to the right type."""
    out = {}
    for key, cast in CASTS.items():
        if key in data:
            out[key] = bool(data[key]) if cast is bool else cast(data[key])
            if cast is str:
                out[key] = out[key].strip()
    return out


def busy_car_ids(only_ids=None):
    """Cars that have a confirmed booking covering today."""
    today = dt.date.today().isoformat()
    query = {"status": "confirmed", "start_date": {"$lte": today}, "end_date": {"$gte": today}}
    if only_ids is not None:
        query["car_id"] = {"$in": only_ids}
    return set(db.bookings.distinct("car_id", query))


def build_filter():
    query = {}
    search = request.args.get("search", "").strip()
    if search:
        rx = {"$regex": re.escape(search), "$options": "i"}
        query["$or"] = [{"name": rx}, {"brand": rx}]
    if request.args.get("type"):
        query["type"] = request.args["type"]
    if request.args.get("available") == "true":
        query["available"] = True
        query["_id"] = {"$nin": list(busy_car_ids())}
    return query


def list_cars():
    page, limit = page_args(12)
    query = build_filter()
    total = db.cars.count_documents(query)
    cursor = (
        db.cars.find(query)
        .sort([("price_per_day", 1), ("_id", 1)])
        .skip((page - 1) * limit)
        .limit(limit)
    )
    cars = list(cursor)
    busy = busy_car_ids([c["_id"] for c in cars])
    for car in cars:
        car["booked_today"] = car["_id"] in busy
    return jsonify(paged([clean(c) for c in cars], total, page, limit))


def booked_dates(car_id):
    today = dt.date.today().isoformat()
    rows = db.bookings.find(
        {"car_id": to_oid(car_id), "status": "confirmed", "end_date": {"$gte": today}},
        {"start_date": 1, "end_date": 1},
    ).sort("start_date", 1)
    return jsonify([{"start_date": r["start_date"], "end_date": r["end_date"]} for r in rows])


def add_car():
    try:
        fields = read_car_fields(request.get_json(silent=True) or {})
    except (ValueError, TypeError):
        return fail("Some car fields have the wrong format")
    if not fields.get("name") or not fields.get("brand") or fields.get("price_per_day", 0) <= 0:
        return fail("Name, brand and a price per day are required")
    car = {
        "type": "Sedan", "seats": 4, "transmission": "Manual", "fuel": "Petrol",
        "image": "", "description": "", "available": True, "booking_count": 0, "revenue": 0,
        **fields, "created_at": dt.datetime.now(dt.timezone.utc),
    }
    car["_id"] = db.cars.insert_one(car).inserted_id
    announce(f"New car added: {car['brand']} {car['name']}", "cars_changed")
    return jsonify(clean(car)), 201


def update_car(car_id):
    try:
        fields = read_car_fields(request.get_json(silent=True) or {})
    except (ValueError, TypeError):
        return fail("Some car fields have the wrong format")
    if not fields:
        return fail("Nothing to update")
    car = db.cars.find_one_and_update({"_id": to_oid(car_id)}, {"$set": fields}, return_document=True)
    if not car:
        return fail("Car not found", 404)
    announce(f"{car['brand']} {car['name']} was updated", "cars_changed")
    return jsonify(clean(car))


def delete_car(car_id):
    cid = to_oid(car_id)
    if db.bookings.find_one({"car_id": cid, "status": "confirmed"}):
        return fail("This car has active bookings. Cancel them first.", 409)
    if not db.cars.delete_one({"_id": cid}).deleted_count:
        return fail("Car not found", 404)
    announce("A car was removed from the fleet", "cars_changed")
    return jsonify({"ok": True})
