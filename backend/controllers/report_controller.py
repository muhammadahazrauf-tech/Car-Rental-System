"""Admin reports built with the aggregation pipeline."""
from flask import jsonify

from config.db import db

EARNING = {"status": {"$in": ["confirmed", "completed"]}}


def stats():
    totals = list(db.bookings.aggregate([
        {"$match": EARNING},
        {"$group": {"_id": None, "revenue": {"$sum": "$total_price"}}},
    ]))
    return jsonify({
        "cars": db.cars.count_documents({}),
        "bookings": db.bookings.count_documents({"status": "confirmed"}),
        "users": db.users.count_documents({"role": "user"}),
        "revenue": totals[0]["revenue"] if totals else 0,
    })


def revenue_by_type():
    """bookings -> join cars -> group by car type."""
    pipeline = [
        {"$match": EARNING},
        {"$lookup": {"from": "cars", "localField": "car_id", "foreignField": "_id", "as": "car"}},
        {"$unwind": "$car"},
        {"$group": {
            "_id": "$car.type",
            "bookings": {"$sum": 1},
            "revenue": {"$sum": "$total_price"},
            "avg_days": {"$avg": "$days"},
        }},
        {"$sort": {"revenue": -1}},
    ]
    return jsonify([
        {"type": r["_id"], "bookings": r["bookings"], "revenue": r["revenue"],
         "avg_days": round(r["avg_days"], 1)}
        for r in db.bookings.aggregate(pipeline)
    ])


def monthly_revenue():
    """Group by the YYYY-MM part of start_date, newest first."""
    pipeline = [
        {"$match": EARNING},
        {"$group": {
            "_id": {"$substrCP": ["$start_date", 0, 7]},
            "bookings": {"$sum": 1},
            "revenue": {"$sum": "$total_price"},
        }},
        {"$sort": {"_id": -1}},
        {"$limit": 12},
    ]
    return jsonify([
        {"month": r["_id"], "bookings": r["bookings"], "revenue": r["revenue"]}
        for r in db.bookings.aggregate(pipeline)
    ])


def top_cars():
    pipeline = [
        {"$match": EARNING},
        {"$group": {"_id": "$car_name", "bookings": {"$sum": 1}, "revenue": {"$sum": "$total_price"}}},
        {"$sort": {"revenue": -1}},
        {"$limit": 5},
    ]
    return jsonify([
        {"car": r["_id"], "bookings": r["bookings"], "revenue": r["revenue"]}
        for r in db.bookings.aggregate(pipeline)
    ])
