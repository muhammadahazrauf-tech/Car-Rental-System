"""MongoDB connection and the transaction helper."""
import os
from functools import lru_cache

from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from config import settings  # noqa: F401  (loads .env before we read it)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "car_rental")

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client[DB_NAME]


@lru_cache(maxsize=1)
def supports_transactions():
    """Transactions only work on a replica set (or a sharded cluster)."""
    try:
        info = client.admin.command("hello")
        return "setName" in info or info.get("msg") == "isdbgrid"
    except Exception:
        return False


def run_transaction(work):
    """Run work(session) atomically. Retries automatically on write conflicts.

    On a standalone MongoDB there are no transactions, so work(None) runs
    without one. That is fine for development but is NOT safe against
    two people booking the same car at the same moment.
    """
    if not supports_transactions():
        return work(None)
    with client.start_session() as session:
        return session.with_transaction(
            work,
            read_concern=ReadConcern("snapshot"),
            write_concern=WriteConcern(w="majority"),
        )
