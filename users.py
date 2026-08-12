"""
users.py
--------
Defines the User class hierarchy (OOP: inheritance & polymorphism)
and handles user-related database operations (register/login).
"""

from database import get_connection
from utils import hash_password, verify_password, is_valid_username


class User:
    """Base class for any logged-in user. Demonstrates encapsulation
    (data + behavior bundled together) and is the parent for Admin/Staff.
    """

    def __init__(self, user_id, username, role):
        self.id = user_id
        self.username = username
        self.role = role

    def permissions(self):
        """Overridden by subclasses -- this is polymorphism in action:
        the same method name behaves differently depending on the
        actual class of the object.
        """
        return "No permissions assigned."

    def __str__(self):
        return f"{self.username} ({self.role})"


class Admin(User):
    """Admin has full access to the system."""

    def __init__(self, user_id, username):
        super().__init__(user_id, username, role="admin")

    def permissions(self):
        return ("Full access: manage products, suppliers, users, "
                "and view all transaction reports.")


class Staff(User):
    """Staff has limited access: can manage stock but not products/users."""

    def __init__(self, user_id, username):
        super().__init__(user_id, username, role="staff")

    def permissions(self):
        return "Limited access: view products, record stock IN/OUT."


def _row_to_user(row):
    """Convert a database row into the correct User subclass (Admin/Staff).

    This is the piece that makes polymorphism actually useful here --
    calling code doesn't need to know or care whether it gets an Admin
    or a Staff object back; it just calls .permissions() and gets the
    right behavior either way.
    """
    if row["role"] == "admin":
        return Admin(row["id"], row["username"])
    return Staff(row["id"], row["username"])


def register_user(username, password, role):
    """Create a new user account with a hashed password."""
    if not is_valid_username(username):
        raise ValueError("Invalid username. Use 3-20 letters/numbers/underscore.")
    if role not in ("admin", "staff"):
        raise ValueError("Role must be 'admin' or 'staff'.")

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, hash_password(password), role),
        )
        conn.commit()
    except Exception as e:
        # e.g. sqlite3.IntegrityError if username already exists
        raise ValueError(f"Could not create user: {e}")
    finally:
        conn.close()


def login(username, password):
    """Authenticate a user. Returns an Admin/Staff object, or None."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        return None
    if not verify_password(password, row["password"]):
        return None
    return _row_to_user(row)
