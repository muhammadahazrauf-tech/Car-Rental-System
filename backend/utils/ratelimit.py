"""Very small in-memory rate limiter (per user, sliding window)."""
import time
from collections import defaultdict, deque

_hits = defaultdict(deque)


def allow(key, limit=15, window=60):
    now = time.monotonic()
    hits = _hits[key]
    while hits and now - hits[0] > window:
        hits.popleft()
    if len(hits) >= limit:
        return False
    hits.append(now)
    return True
