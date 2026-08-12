"""
decorators.py
-------------
Custom decorators used across the project:
    - log_action: logs every important action to a text file (file handling)
    - login_required: blocks access if no user is logged in
    - admin_required: blocks access unless the current user is an Admin
"""

from datetime import datetime
from functools import wraps

LOG_FILE = "activity_log.txt"


def log_action(action_name):
    """Decorator factory: logs when a function runs, with a timestamp.

    Usage:
        @log_action("Add Product")
        def add_product(...): ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(LOG_FILE, "a") as f:
                f.write(f"[{timestamp}] Action performed: {action_name}\n")
            return result
        return wrapper
    return decorator


def login_required(func):
    """Decorator: ensures a user is logged in before running the function.

    Expects the calling context to pass current_user as the first argument.
    """
    @wraps(func)
    def wrapper(current_user, *args, **kwargs):
        if current_user is None:
            print("You must be logged in to do that.")
            return None
        return func(current_user, *args, **kwargs)
    return wrapper


def admin_required(func):
    """Decorator: ensures the current user has the Admin role."""
    @wraps(func)
    def wrapper(current_user, *args, **kwargs):
        if current_user is None or current_user.role != "admin":
            print("Access denied: this action requires Admin privileges.")
            return None
        return func(current_user, *args, **kwargs)
    return wrapper
