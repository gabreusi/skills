import sqlite3

from orders import list_orders


def make_db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(open("schema.sql").read())
    conn.execute("INSERT INTO customers VALUES (1, 'Ana', 'ana@example.com')")
    conn.execute("INSERT INTO orders VALUES (1, 1, 10.0, '2026-01-01')")
    conn.execute("INSERT INTO order_items VALUES (1, 1, 'caneca')")
    return conn


def test_list_orders():
    out = list_orders(make_db())
    assert out[0]["customer"] == "Ana"
    assert out[0]["items"] == 1
