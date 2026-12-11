"""First-run setup: admin account, safety indexes and a few starter cars."""
import datetime as dt

from werkzeug.security import generate_password_hash

from config import settings
from config.db import db

STARTER_CARS = [
    ("Alto VXL", "Suzuki", "Hatchback", 4, "Manual", "Petrol", 5000, "Small, cheap and easy to park in the city."),
    ("City Aspire", "Honda", "Sedan", 5, "Automatic", "Petrol", 9000, "Comfortable family sedan with good mileage."),
    ("Corolla Altis", "Toyota", "Sedan", 5, "Automatic", "Petrol", 10000, "Reliable all-rounder for any trip."),
    ("Civic Oriel", "Honda", "Sedan", 5, "Automatic", "Petrol", 12000, "Sporty ride with a roomy cabin."),
    ("Sportage Alpha", "Kia", "SUV", 5, "Automatic", "Petrol", 18000, "High seating and plenty of boot space."),
    ("Fortuner", "Toyota", "SUV", 7, "Automatic", "Diesel", 25000, "Seven seats and strong on long highway drives."),
    ("Hiace", "Toyota", "Van", 12, "Manual", "Diesel", 15000, "Best for big groups and family events."),
    ("E-Class", "Mercedes", "Luxury", 5, "Automatic", "Petrol", 45000, "Premium ride for weddings and business trips."),
]


def ensure_admin():
    if db.users.find_one({"email": settings.ADMIN_EMAIL}):
        return
    db.users.insert_one({
        "name": settings.ADMIN_NAME,
        "email": settings.ADMIN_EMAIL,
        "password_hash": generate_password_hash(settings.ADMIN_PASSWORD),
        "role": "admin",
        "bookings_count": 0,
        "created_at": dt.datetime.now(dt.timezone.utc),
    })


def ensure_starter_cars():
    if db.cars.count_documents({}) > 0:
        return
    now = dt.datetime.now(dt.timezone.utc)
    db.cars.insert_many([
        {"name": n, "brand": b, "type": t, "seats": s, "transmission": tr, "fuel": f,
         "price_per_day": p, "description": d, "image": "", "available": True,
         "booking_count": 0, "revenue": 0, "created_at": now}
        for n, b, t, s, tr, f, p, d in STARTER_CARS
    ])


def bootstrap():
    db.users.create_index("email", unique=True)  # same index database/indexes creates
    ensure_admin()
    ensure_starter_cars()
