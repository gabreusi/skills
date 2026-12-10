import functools
import sqlite3
import time


def ttl_cache(seconds):
    def deco(fn):
        state = {}

        @functools.wraps(fn)
        def wrapper():
            now = time.time()
            if "value" not in state or now - state["at"] > seconds:
                state["value"] = fn()
                state["at"] = now
            return state["value"]
        return wrapper
    return deco


@ttl_cache(seconds=3600)
def sales_summary():
    conn = sqlite3.connect("shop.db")
    total, count = conn.execute("SELECT sum(total), count(*) FROM orders").fetchone()
    return {"total": total or 0, "count": count}
