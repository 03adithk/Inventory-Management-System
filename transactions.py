"""
transactions.py
----------------
Records stock movements (IN = purchase/restock, OUT = sale/usage)
and keeps the products table's quantity in sync.
"""

import sqlite3
from datetime import datetime
from database import get_connection
from products import get_product_by_id, _adjust_quantity


def record_transaction(product_id, txn_type, quantity, user_id):
    """Record a stock transaction and update product quantity accordingly.

    txn_type must be 'IN' (stock added) or 'OUT' (stock removed).
    """
    if txn_type not in ("IN", "OUT"):
        raise ValueError("Transaction type must be 'IN' or 'OUT'.")
    if quantity <= 0:
        raise ValueError("Transaction quantity must be positive.")
    if not get_product_by_id(product_id):
        raise ValueError(f"No product found with id {product_id}")

    delta = quantity if txn_type == "IN" else -quantity

    # Adjust stock first -- this also validates there's enough stock
    # for an OUT transaction (raises ValueError if not).
    _adjust_quantity(product_id, delta)

    conn = get_connection()
    try:
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            "INSERT INTO transactions (product_id, type, quantity, date, user_id) "
            "VALUES (?, ?, ?, ?, ?)",
            (product_id, txn_type, quantity, date_str, user_id),
        )
        conn.commit()
    except sqlite3.Error as e:
        raise RuntimeError(f"Database error while recording transaction: {e}")
    finally:
        conn.close()


def get_all_transactions():
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT t.id, p.name AS product_name, t.type, t.quantity, t.date,
                   u.username AS done_by
            FROM transactions t
            JOIN products p ON t.product_id = p.id
            LEFT JOIN users u ON t.user_id = u.id
            ORDER BY t.date DESC
        """).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_transactions_for_product(product_id):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE product_id = ? ORDER BY date DESC",
            (product_id,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
