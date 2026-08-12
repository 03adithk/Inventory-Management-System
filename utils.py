"""
utils.py
--------
Shared helper functions used across the project:
    - password hashing (hashlib)
    - input validation using regex
"""

import hashlib
import re


def hash_password(password: str) -> str:
    """Return a SHA-256 hash of the given password.

    We never store plain-text passwords in the database. Hashing is
    one-way -- you cannot reverse a hash back into the original password,
    which is exactly why it's safer than storing plain text.
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """Check a plain-text password against a stored hash."""
    return hash_password(password) == hashed


# ---- Regex validation helpers ----

def is_valid_username(username: str) -> bool:
    """Username: 3-20 characters, letters/numbers/underscore only."""
    return bool(re.match(r"^[A-Za-z0-9_]{3,20}$", username))


def is_valid_email(email: str) -> bool:
    """Basic email format check."""
    return bool(re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email))


def is_valid_phone(phone: str) -> bool:
    """Phone number: 10 digits, optionally starting with +."""
    return bool(re.match(r"^\+?\d{10,13}$", phone))


def is_positive_number(value: str) -> bool:
    """Check a string represents a positive number (int or float)."""
    return bool(re.match(r"^\d+(\.\d+)?$", value)) and float(value) > 0
