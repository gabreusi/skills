import sqlite3

DB_PATH = "shop.db"


def get_conn():
    return sqlite3.connect(DB_PATH)


def list_orders(conn):
    rows = conn.execute(
        "SELECT id, customer_id, total, created_at FROM orders ORDER BY created_at DESC"
    ).fetchall()
    result = []
    for order_id, customer_id, total, created_at in rows:
        customer = conn.execute(
            "SELECT name, email FROM customers WHERE id = ?", (customer_id,)
        ).fetchone()
        n_items = conn.execute(
            "SELECT count(*) FROM order_items WHERE order_id = ?", (order_id,)
        ).fetchone()[0]
        result.append({
            "id": order_id,
            "customer": customer[0],
            "email": customer[1],
            "total": total,
            "items": n_items,
            "created_at": created_at,
        })
    return result
