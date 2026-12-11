"""Concurrency test: 10 people try to book the same car for the same dates.

Start the backend first, then run:  python database/queries/concurrency_test.py
Expected: exactly 1 booking succeeds (201), the other 9 are rejected (409).
This needs MongoDB running as a replica set (see README). The test books
dates far in the future and cancels the winning booking afterwards.
"""
import datetime as dt
import json
import pathlib
import sys
import threading
import urllib.error
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "backend"))
from config import settings  # noqa: E402
from config.db import db  # noqa: E402

API = f"http://localhost:{settings.PORT}/api"
ATTEMPTS = 10


def call(method, path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(API + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.status, json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def main():
    _, login = call("POST", "/auth/login", {"email": settings.ADMIN_EMAIL, "password": settings.ADMIN_PASSWORD})
    token = login["token"]
    car = db.cars.find_one({"available": True})
    start = dt.date.today() + dt.timedelta(days=900)
    body = {"car_id": str(car["_id"]), "start_date": start.isoformat(),
            "end_date": (start + dt.timedelta(days=2)).isoformat()}
    results, lock = [], threading.Lock()

    def attempt():
        outcome = call("POST", "/bookings", body, token)
        with lock:
            results.append(outcome)

    threads = [threading.Thread(target=attempt) for _ in range(ATTEMPTS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    won = [data for status, data in results if status == 201]
    print(f"{ATTEMPTS} parallel requests for {car['brand']} {car['name']} on {body['start_date']}")
    print("succeeded:", len(won), "| rejected:", sum(1 for s, _ in results if s == 409),
          "| other:", sum(1 for s, _ in results if s not in (201, 409)))
    for booking in won:
        call("PATCH", f"/bookings/{booking['_id']}/cancel", token=token)
    print("test booking cancelled, data left clean")


if __name__ == "__main__":
    main()
