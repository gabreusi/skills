import sqlite3


def create_user(conn: sqlite3.Connection, email: str, password: str) -> None:
    conn.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
    conn.commit()


def check_login(conn: sqlite3.Connection, email: str, password: str) -> bool:
    row = conn.execute("SELECT password FROM users WHERE email = ?", (email,)).fetchone()
    return row is not None and row[0] == password
