def list_orders(db):
    return db.query('SELECT * FROM orders ORDER BY created_at DESC')
