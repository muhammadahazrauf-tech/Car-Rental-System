"""Indexes for the queries the app really runs.

Run once:  python database/indexes/indexes.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "backend"))
from config.db import db  # noqa: E402

INDEXES = {
    "users": [
        ([("email", 1)], {"unique": True}),
    ],
    "cars": [
        ([("type", 1), ("available", 1), ("price_per_day", 1)], {}),
        ([("brand", 1), ("name", 1)], {}),
        ([("price_per_day", 1), ("_id", 1)], {}),
    ],
    "bookings": [
        # overlap check when someone books a car
        ([("car_id", 1), ("status", 1), ("start_date", 1), ("end_date", 1)], {}),
        # "my bookings"
        ([("user_id", 1), ("created_at", -1)], {}),
        # admin list, newest first, optional status filter
        ([("status", 1), ("created_at", -1)], {}),
        ([("created_at", -1)], {}),
    ],
}


def create_all():
    for collection, specs in INDEXES.items():
        for keys, options in specs:
            name = db[collection].create_index(keys, **options)
            print(f"{collection}: {name}")


if __name__ == "__main__":
    create_all()
