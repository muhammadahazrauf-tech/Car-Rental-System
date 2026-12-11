"""Fills the database with 10,000 bookings (plus 200 cars and 500 customers).

Run:  python database/seed/seed.py
Safe to run again: it only deletes documents it created itself (seeded=True).
Run validators.py first so every inserted document is checked by MongoDB.
"""
import datetime as dt
import pathlib
import random
import sys
from collections import Counter

from bson import ObjectId
from werkzeug.security import generate_password_hash

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "backend"))
from config.db import db  # noqa: E402

CARS, USERS, BOOKINGS_PER_CAR = 200, 500, 50   # 200 x 50 = 10,000 bookings
random.seed(42)

# brand, model, type, seats, transmission, fuel, price range (PKR per day)
MODELS = [
    ("Suzuki", "Alto", "Hatchback", 4, "Manual", "Petrol", 4500, 6000),
    ("Suzuki", "Cultus", "Hatchback", 5, "Manual", "Petrol", 5500, 7500),
    ("Suzuki", "Swift", "Hatchback", 5, "Automatic", "Petrol", 7000, 9000),
    ("Honda", "City", "Sedan", 5, "Automatic", "Petrol", 8500, 11000),
    ("Honda", "Civic", "Sedan", 5, "Automatic", "Petrol", 11000, 15000),
    ("Toyota", "Corolla", "Sedan", 5, "Automatic", "Petrol", 9500, 13000),
    ("Toyota", "Yaris", "Sedan", 5, "Automatic", "Petrol", 8000, 10000),
    ("Hyundai", "Elantra", "Sedan", 5, "Automatic", "Petrol", 10000, 13500),
    ("Kia", "Sportage", "SUV", 5, "Automatic", "Petrol", 16000, 21000),
    ("Hyundai", "Tucson", "SUV", 5, "Automatic", "Petrol", 17000, 22000),
    ("Toyota", "Fortuner", "SUV", 7, "Automatic", "Diesel", 23000, 30000),
    ("Toyota", "Hiace", "Van", 12, "Manual", "Diesel", 14000, 18000),
    ("Toyota", "Coaster", "Van", 20, "Manual", "Diesel", 22000, 28000),
    ("Mercedes", "E-Class", "Luxury", 5, "Automatic", "Petrol", 40000, 55000),
    ("BMW", "5 Series", "Luxury", 5, "Automatic", "Petrol", 42000, 58000),
    ("Audi", "A6", "Luxury", 5, "Automatic", "Hybrid", 38000, 52000),
]
FIRST = ["Ali", "Ahmed", "Hamza", "Usman", "Bilal", "Fatima", "Ayesha", "Zainab", "Hassan", "Sara",
         "Omar", "Maryam", "Talha", "Hira", "Saad", "Noor", "Imran", "Khadija", "Zain", "Iqra"]
LAST = ["Khan", "Malik", "Butt", "Sheikh", "Raza", "Chaudhry", "Iqbal", "Qureshi", "Ansari", "Mirza"]


def utc(day, extra_days=0):
    return dt.datetime.combine(day, dt.time(10, 0), tzinfo=dt.timezone.utc) + dt.timedelta(days=extra_days)


def make_users():
    pw = generate_password_hash("password123")   # one hash reused, hashing 500 times is slow
    users = []
    for i in range(USERS):
        name = f"{random.choice(FIRST)} {random.choice(LAST)}"
        users.append({"_id": ObjectId(), "name": name, "email": f"customer{i}@seed.com",
                      "password_hash": pw, "role": "user", "bookings_count": 0,
                      "created_at": utc(dt.date.today(), -random.randint(30, 400)), "seeded": True})
    return users


def make_car(i):
    brand, model, kind, seats, trans, fuel, low, high = random.choice(MODELS)
    return {"_id": ObjectId(), "name": f"{model} {random.randint(2018, 2025)}", "brand": brand,
            "type": kind, "seats": seats, "transmission": trans, "fuel": fuel,
            "price_per_day": random.randrange(low, high + 1, 500), "image": "",
            "description": f"{brand} {model} ready for rent.", "available": random.random() > 0.05,
            "plate": f"LE{random.choice('ABCD')}-{random.randint(1000, 9999)}",
            "booking_count": 0, "revenue": 0, "created_at": utc(dt.date.today(), -random.randint(100, 700)),
            "seeded": True}


def status_for(end):
    if random.random() < 0.1:
        return "cancelled"
    return "completed" if end < dt.date.today() else "confirmed"


def bookings_for(car, users):
    """Back-to-back bookings per car, never overlapping."""
    cursor = dt.date.today() - dt.timedelta(days=200)
    rows = []
    for _ in range(BOOKINGS_PER_CAR):
        start = cursor + dt.timedelta(days=random.randint(0, 4))
        days = random.randint(1, 6)
        end = start + dt.timedelta(days=days - 1)
        cursor = end + dt.timedelta(days=1)
        user = random.choice(users)
        rows.append({
            "car_id": car["_id"], "car_name": f"{car['brand']} {car['name']}", "car_image": "",
            "user_id": user["_id"], "user_name": user["name"], "user_email": user["email"],
            "start_date": start.isoformat(), "end_date": end.isoformat(), "days": days,
            "total_price": days * car["price_per_day"], "status": status_for(end),
            "created_at": utc(start, -random.randint(1, 30)), "seeded": True,
        })
    return rows


def insert_in_batches(collection, docs, size=1000):
    for i in range(0, len(docs), size):
        db[collection].insert_many(docs[i:i + size], ordered=False)


def main():
    for name in ("bookings", "cars", "users"):
        db[name].delete_many({"seeded": True})
    users, cars, bookings = make_users(), [make_car(i) for i in range(CARS)], []
    for car in cars:
        rows = bookings_for(car, users)
        active = [b for b in rows if b["status"] != "cancelled"]
        car["booking_count"] = len(active)
        car["revenue"] = sum(b["total_price"] for b in active)
        bookings.extend(rows)
    per_user = Counter(b["user_id"] for b in bookings if b["status"] != "cancelled")
    for user in users:
        user["bookings_count"] = per_user[user["_id"]]
    insert_in_batches("users", users)
    insert_in_batches("cars", cars)
    insert_in_batches("bookings", bookings)
    print(f"seeded {len(users)} users, {len(cars)} cars, {len(bookings)} bookings")
    print("total bookings in database:", db.bookings.count_documents({}))


if __name__ == "__main__":
    main()
