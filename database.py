"""
database.py
------------
Handles the SQLite database connection and creates all required tables.

Schema:
    users        -> login accounts (admin / staff)
    suppliers    -> companies that supply products
    products     -> inventory items (linked to suppliers)
    transactions -> stock IN / OUT history (linked to products and users)
"""

import sqlite3

DB_NAME = "inventory.db"


def get_connection():
    """Create and return a connection to the SQLite database.

    We enable foreign key support explicitly because SQLite disables it
    by default -- without this line, foreign key relationships between
    tables would not actually be enforced.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    return conn


def create_tables():
    """Create all tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # --- users table (Admin + Staff) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'staff'))
        )
    """)

    # --- suppliers table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact TEXT,
            email TEXT
        )
    """)

    # --- products table (linked to suppliers) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            quantity INTEGER NOT NULL DEFAULT 0,
            price REAL NOT NULL,
            supplier_id INTEGER,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """)

    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('IN', 'OUT')),
            quantity INTEGER NOT NULL,
            date TEXT NOT NULL,
            user_id INTEGER,
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    
    create_tables()
    print("Database and tables created successfully (inventory.db)")
