"""Before and after index test using explain("executionStats").

Run:  python database/queries/explain.py
It DROPS the secondary indexes on bookings, measures, recreates them with
database/indexes/indexes.py, and measures again. Run seed.py first.
Screenshot the printed table for your report.
"""
import datetime as dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "database" / "indexes"))
from config.db import db  # noqa: E402
import indexes  # noqa: E402


def pick_examples():
    car = db.bookings.find_one({"seeded": True})
    return car["car_id"], car["user_id"], car["start_date"], car["end_date"]


def build_queries():
    car_id, user_id, start, end = pick_examples()
    return {
        "overlap check (car + dates)": {
            "find": "bookings",
            "filter": {"car_id": car_id, "status": "confirmed",
                       "start_date": {"$lte": end}, "end_date": {"$gte": start}},
        },
        "my bookings (user, newest first)": {
            "find": "bookings", "filter": {"user_id": user_id}, "sort": {"created_at": -1},
        },
        "admin list (status, newest first)": {
            "find": "bookings", "filter": {"status": "confirmed"},
            "sort": {"created_at": -1}, "limit": 10,
        },
    }


def explain(command):
    result = db.command({"explain": command, "verbosity": "executionStats"})
    stats = result["executionStats"]
    plan = json.dumps(result["queryPlanner"]["winningPlan"])
    scan = "IXSCAN" if "IXSCAN" in plan else "COLLSCAN"
    return scan, stats["totalDocsExamined"], stats["nReturned"], stats["executionTimeMillis"]


def report(title, queries):
    print(f"\n=== {title} ===")
    print(f"{'query':38} {'plan':9} {'examined':>9} {'returned':>9} {'ms':>5}")
    for name, command in queries.items():
        scan, examined, returned, ms = explain(command)
        print(f"{name:38} {scan:9} {examined:>9} {returned:>9} {ms:>5}")


def main():
    total = db.bookings.count_documents({})
    print(f"bookings in collection: {total}")
    queries = build_queries()
    db.bookings.drop_indexes()
    report("BEFORE indexes", queries)
    indexes.create_all()
    report("AFTER indexes", queries)


if __name__ == "__main__":
    main()
