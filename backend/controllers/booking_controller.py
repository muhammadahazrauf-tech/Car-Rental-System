"""Bookings. Creating and cancelling run inside a MongoDB transaction."""
import datetime as dt

from flask import g, jsonify, request
from pymongo import ReturnDocument

from config.db import db, run_transaction
from utils.helpers import clean, fail, page_args, paged, parse_date, to_oid
from utils.realtime import announce


class BookingError(Exception):
    def __init__(self, message, code=400):
        super().__init__(message)
        self.message = message
        self.code = code


def validate_dates(data):
    start, end = parse_date(data.get("start_date")), parse_date(data.get("end_date"))
    if not start or not end:
        raise BookingError("Pick a start and end date")
    if start < dt.date.today():
        raise BookingError("Start date can't be in the past")
    if end < start:
        raise BookingError("End date must be on or after the start date")
    return start, end


def overlap_filter(car_id, start, end):
    return {
        "car_id": car_id,
        "status": "confirmed",
        "start_date": {"$lte": end.isoformat()},
        "end_date": {"$gte": start.isoformat()},
    }


def new_booking(car, user, start, end):
    days = (end - start).days + 1
    return {
        "car_id": car["_id"],
        "car_name": f"{car['brand']} {car['name']}",
        "car_image": car.get("image", ""),
        "user_id": user["_id"],
        "user_name": user["name"],
        "user_email": user["email"],
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "days": days,
        "total_price": days * car["price_per_day"],
        "status": "confirmed",
        "created_at": dt.datetime.now(dt.timezone.utc),
    }


def book_car(session, car_id, user, start, end):
    """Everything here commits together or not at all."""
    # Touching the car first makes two parallel bookings for the same car
    # collide. MongoDB aborts one, the helper retries it, and the retry then
    # sees the other booking and is rejected.
    car = db.cars.find_one_and_update(
        {"_id": car_id}, {"$inc": {"version": 1}},
        return_document=ReturnDocument.AFTER, session=session,
    )
    if not car:
        raise BookingError("Car not found", 404)
    if not car.get("available", True):
        raise BookingError("This car is not available right now", 409)
    clash = db.bookings.find_one(overlap_filter(car_id, start, end), session=session)
    if clash:
        raise BookingError(f"Already booked from {clash['start_date']} to {clash['end_date']}", 409)

    booking = new_booking(car, user, start, end)
    booking["_id"] = db.bookings.insert_one(booking, session=session).inserted_id
    db.cars.update_one(
        {"_id": car_id},
        {"$inc": {"booking_count": 1, "revenue": booking["total_price"]}}, session=session,
    )
    db.users.update_one({"_id": user["_id"]}, {"$inc": {"bookings_count": 1}}, session=session)
    return booking


def cancel_one(session, booking_id, user):
    booking = db.bookings.find_one({"_id": booking_id}, session=session)
    if not booking:
        raise BookingError("Booking not found", 404)
    if booking["user_id"] != user["_id"] and user["role"] != "admin":
        raise BookingError("You can only cancel your own bookings", 403)
    if booking["status"] != "confirmed":
        raise BookingError("This booking is already cancelled")
    db.bookings.update_one({"_id": booking_id}, {"$set": {"status": "cancelled"}}, session=session)
    db.cars.update_one(
        {"_id": booking["car_id"]},
        {"$inc": {"booking_count": -1, "revenue": -booking["total_price"]}}, session=session,
    )
    db.users.update_one({"_id": booking["user_id"]}, {"$inc": {"bookings_count": -1}}, session=session)
    return booking


def create_booking():
    data = request.get_json(silent=True) or {}
    car_id, user = to_oid(data.get("car_id")), g.user
    if not car_id:
        return fail("Car not found", 404)
    try:
        start, end = validate_dates(data)
        booking = run_transaction(lambda s: book_car(s, car_id, user, start, end))
    except BookingError as e:
        return fail(e.message, e.code)
    announce(f"{booking['car_name']} was just booked for {booking['days']} day(s)",
             "cars_changed", "bookings_changed")
    return jsonify(clean(booking)), 201


def cancel_booking(booking_id):
    bid, user = to_oid(booking_id), g.user
    try:
        booking = run_transaction(lambda s: cancel_one(s, bid, user))
    except BookingError as e:
        return fail(e.message, e.code)
    announce(f"Booking for {booking['car_name']} was cancelled, the car is free again",
             "cars_changed", "bookings_changed")
    return jsonify({"ok": True})


def my_bookings():
    rows = db.bookings.find({"user_id": g.user["_id"]}).sort("created_at", -1).limit(100)
    return jsonify([clean(r) for r in rows])


def all_bookings():
    page, limit = page_args(10)
    query = {"status": request.args["status"]} if request.args.get("status") else {}
    total = db.bookings.count_documents(query)
    rows = (
        db.bookings.find(query)
        .sort([("created_at", -1), ("_id", -1)])
        .skip((page - 1) * limit)
        .limit(limit)
    )
    return jsonify(paged([clean(r) for r in rows], total, page, limit))
