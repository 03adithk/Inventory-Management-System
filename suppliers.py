"""
suppliers.py
------------
CRUD operations for the suppliers table.
"""

import sqlite3
from database import get_connection
from utils import is_valid_email, is_valid_phone


def add_supplier(name, contact, email):
    """Insert a new supplier. Validates contact/email with regex first."""
    if not name.strip():
        raise ValueError("Supplier name cannot be empty.")
    if contact and not is_valid_phone(contact):
        raise ValueError("Invalid contact number format.")
    if email and not is_valid_email(email):
        raise ValueError("Invalid email format.")

    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO suppliers (name, contact, email) VALUES (?, ?, ?)",
            (name, contact, email),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        raise RuntimeError(f"Database error while adding supplier: {e}")
    finally:
        conn.close()


def get_all_suppliers():
    """Return all suppliers as a list of dictionaries."""
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM suppliers").fetchall()
        # convert sqlite3.Row objects into plain dicts for easier use elsewhere
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_supplier_by_id(supplier_id):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM suppliers WHERE id = ?", (supplier_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_supplier(supplier_id, name=None, contact=None, email=None):
    """Update only the fields that are provided (partial update)."""
    existing = get_supplier_by_id(supplier_id)
    if not existing:
        raise ValueError(f"No supplier found with id {supplier_id}")

    if contact and not is_valid_phone(contact):
        raise ValueError("Invalid contact number format.")
    if email and not is_valid_email(email):
        raise ValueError("Invalid email format.")

    new_name = name if name else existing["name"]
    new_contact = contact if contact else existing["contact"]
    new_email = email if email else existing["email"]

    conn = get_connection()
    try:
        conn.execute(
            "UPDATE suppliers SET name = ?, contact = ?, email = ? WHERE id = ?",
            (new_name, new_contact, new_email, supplier_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_supplier(supplier_id):
    """Delete a supplier. Blocks deletion if products still reference it."""
    conn = get_connection()
    try:
        linked = conn.execute(
            "SELECT COUNT(*) FROM products WHERE supplier_id = ?", (supplier_id,)
        ).fetchone()[0]
        if linked > 0:
            raise ValueError(
                f"Cannot delete supplier: {linked} product(s) still reference it."
            )
        conn.execute("DELETE FROM suppliers WHERE id = ?", (supplier_id,))
        conn.commit()
    finally:
        conn.close()
