"""
products.py
-----------
CRUD operations for the products table, plus reporting helpers
that use lambda functions and a generator.
"""

import sqlite3
from database import get_connection
from suppliers import get_supplier_by_id


def add_product(name, category, quantity, price, supplier_id=None):
    if not name.strip():
        raise ValueError("Product name cannot be empty.")
    if quantity < 0:
        raise ValueError("Quantity cannot be negative.")
    if price <= 0:
        raise ValueError("Price must be greater than zero.")
    if supplier_id and not get_supplier_by_id(supplier_id):
        raise ValueError(f"No supplier found with id {supplier_id}")

    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO products (name, category, quantity, price, supplier_id) "
            "VALUES (?, ?, ?, ?, ?)",
            (name, category, quantity, price, supplier_id),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        raise RuntimeError(f"Database error while adding product: {e}")
    finally:
        conn.close()


def get_all_products():
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM products").fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_product_by_id(product_id):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_product(product_id, name=None, category=None, price=None, supplier_id=None):
    """Update product details (NOT quantity -- quantity changes only
    through recorded transactions, so stock history stays accurate).
    """
    existing = get_product_by_id(product_id)
    if not existing:
        raise ValueError(f"No product found with id {product_id}")

    new_name = name if name else existing["name"]
    new_category = category if category else existing["category"]
    new_price = price if price is not None else existing["price"]
    new_supplier = supplier_id if supplier_id is not None else existing["supplier_id"]

    conn = get_connection()
    try:
        conn.execute(
            "UPDATE products SET name = ?, category = ?, price = ?, supplier_id = ? "
            "WHERE id = ?",
            (new_name, new_category, new_price, new_supplier, product_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_product(product_id):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
    finally:
        conn.close()


def _adjust_quantity(product_id, delta):
    """Internal helper: change stock quantity by delta (+ or -).
    Used by transactions.py so that stock IN/OUT stays in sync with the
    products table. Not exposed directly to the CLI.
    """
    conn = get_connection()
    try:
        product = conn.execute(
            "SELECT quantity FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        if product is None:
            raise ValueError(f"No product found with id {product_id}")

        new_qty = product["quantity"] + delta
        if new_qty < 0:
            raise ValueError("Not enough stock for this operation.")

        conn.execute(
            "UPDATE products SET quantity = ? WHERE id = ?", (new_qty, product_id)
        )
        conn.commit()
    finally:
        conn.close()


# ---- Reporting helpers ----

def sort_products_by(products, key="price", descending=False):
    """Sort a list of product dicts by a given key, using a lambda.

    Example: sort_products_by(products, key='quantity')
    """
    return sorted(products, key=lambda p: p[key], reverse=descending)


def low_stock_report(threshold=10):
    """Generator that yields products below the given stock threshold,
    one at a time, instead of building the whole list in memory at once.
    Useful if the inventory grows large.
    """
    for product in get_all_products():
        if product["quantity"] < threshold:
            yield product
