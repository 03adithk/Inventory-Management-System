"""
main.py
-------
Command-line interface for the Inventory Management System.
Run this file to start the program: python3 main.py

Flow:
    1. Login (no self-registration -- only Admins can create accounts)
    2. Admin sees full menu; Staff sees a limited menu
    3. Every important action is logged to activity_log.txt via @log_action
"""

from database import create_tables, get_connection
from users import login, register_user, Admin
from suppliers import (
    add_supplier, get_all_suppliers, update_supplier, delete_supplier,
)
from products import (
    add_product, get_all_products, update_product, delete_product,
    sort_products_by, low_stock_report,
)
from transactions import record_transaction, get_all_transactions
from decorators import log_action, login_required, admin_required
from utils import is_positive_number


# ---------------------------------------------------------------------
# Wrapped operations: business logic + decorators (logging / access control)
# ---------------------------------------------------------------------

@login_required
@log_action("Add Supplier")
def do_add_supplier(current_user):
    name = input("Supplier name: ").strip()
    contact = input("Contact number: ").strip()
    email = input("Email: ").strip()
    try:
        sid = add_supplier(name, contact, email)
        print(f"Supplier added with id {sid}")
    except ValueError as e:
        print(f"Error: {e}")


@login_required
@log_action("Add Product")
def do_add_product(current_user):
    name = input("Product name: ").strip()
    category = input("Category: ").strip()
    qty = input("Initial quantity: ").strip()
    price = input("Price: ").strip()
    supplier_id = input("Supplier id (leave blank if none): ").strip()

    try:
        if not qty.isdigit():
            raise ValueError("Quantity must be a whole number.")
        if not is_positive_number(price):
            raise ValueError("Price must be a positive number.")

        pid = add_product(
            name, category, int(qty), float(price),
            int(supplier_id) if supplier_id else None,
        )
        print(f"Product added with id {pid}")
    except ValueError as e:
        print(f"Error: {e}")


@login_required
@log_action("Record Transaction")
def do_record_transaction(current_user):
    pid = input("Product id: ").strip()
    txn_type = input("Type (IN/OUT): ").strip().upper()
    qty = input("Quantity: ").strip()

    try:
        if not pid.isdigit() or not qty.isdigit():
            raise ValueError("Product id and quantity must be whole numbers.")
        record_transaction(int(pid), txn_type, int(qty), current_user.id)
        print("Transaction recorded and stock updated.")
    except ValueError as e:
        print(f"Error: {e}")


@login_required
@admin_required
@log_action("Delete Product")
def do_delete_product(current_user):
    pid = input("Product id to delete: ").strip()
    try:
        delete_product(int(pid))
        print("Product deleted.")
    except Exception as e:
        print(f"Error: {e}")


@login_required
@admin_required
@log_action("Delete Supplier")
def do_delete_supplier(current_user):
    sid = input("Supplier id to delete: ").strip()
    try:
        delete_supplier(int(sid))
        print("Supplier deleted.")
    except ValueError as e:
        print(f"Error: {e}")


@login_required
@admin_required
@log_action("Create User Account")
def do_create_user(current_user):
    username = input("New username: ").strip()
    password = input("New password: ").strip()
    role = input("Role (admin/staff): ").strip().lower()
    try:
        register_user(username, password, role)
        print(f"User '{username}' created with role '{role}'.")
    except ValueError as e:
        print(f"Error: {e}")


def view_products():
    products = get_all_products()
    if not products:
        print("No products in inventory yet.")
        return
    print(f"\n{'ID':<4}{'Name':<15}{'Category':<12}{'Qty':<6}{'Price':<10}{'Supplier':<10}")
    print("-" * 57)
    for p in products:
        print(f"{p['id']:<4}{p['name']:<15}{p['category'] or '-':<12}"
              f"{p['quantity']:<6}{p['price']:<10}{p['supplier_id'] or '-':<10}")


def view_suppliers():
    suppliers = get_all_suppliers()
    if not suppliers:
        print("No suppliers yet.")
        return
    print(f"\n{'ID':<4}{'Name':<20}{'Contact':<15}{'Email':<25}")
    print("-" * 64)
    for s in suppliers:
        print(f"{s['id']:<4}{s['name']:<20}{s['contact'] or '-':<15}{s['email'] or '-':<25}")


def view_low_stock():
    threshold = input("Low stock threshold (default 10): ").strip()
    threshold = int(threshold) if threshold.isdigit() else 10
    found = False
    print(f"\nProducts below {threshold} units:")
    for p in low_stock_report(threshold):
        found = True
        print(f"  {p['name']} - {p['quantity']} left")
    if not found:
        print("  None -- stock levels are healthy.")


def view_products_sorted():
    key = input("Sort by (price/quantity/name): ").strip().lower()
    if key not in ("price", "quantity", "name"):
        print("Invalid field, defaulting to price.")
        key = "price"
    order = input("Order (asc/desc): ").strip().lower()
    descending = order == "desc"

    products = sort_products_by(get_all_products(), key=key, descending=descending)
    for p in products:
        print(f"  {p['name']:<15} qty={p['quantity']:<5} price={p['price']}")


def view_transactions():
    txns = get_all_transactions()
    if not txns:
        print("No transactions recorded yet.")
        return
    print(f"\n{'ID':<4}{'Product':<15}{'Type':<6}{'Qty':<6}{'Date':<20}{'By':<10}")
    print("-" * 61)
    for t in txns:
        print(f"{t['id']:<4}{t['product_name']:<15}{t['type']:<6}{t['quantity']:<6}"
              f"{t['date']:<20}{t['done_by'] or '-':<10}")


# ---------------------------------------------------------------------
# Menus
# ---------------------------------------------------------------------

def staff_menu(current_user):
    while True:
        print(f"\n--- Staff Menu ({current_user.username}) ---")
        print("1. View Products")
        print("2. View Suppliers")
        print("3. Record Stock Transaction (IN/OUT)")
        print("4. View Transactions")
        print("5. View Low Stock Report")
        print("0. Logout")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            view_products()
        elif choice == "2":
            view_suppliers()
        elif choice == "3":
            do_record_transaction(current_user)
        elif choice == "4":
            view_transactions()
        elif choice == "5":
            view_low_stock()
        elif choice == "0":
            print("Logging out...")
            break
        else:
            print("Invalid option, try again.")


def admin_menu(current_user):
    while True:
        print(f"\n--- Admin Menu ({current_user.username}) ---")
        print("1. View Products")
        print("2. Add Product")
        print("3. Delete Product")
        print("4. View Suppliers")
        print("5. Add Supplier")
        print("6. Delete Supplier")
        print("7. Record Stock Transaction (IN/OUT)")
        print("8. View Transactions")
        print("9. View Low Stock Report")
        print("10. View Products (sorted)")
        print("11. Create New User (Admin/Staff)")
        print("0. Logout")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            view_products()
        elif choice == "2":
            do_add_product(current_user)
        elif choice == "3":
            do_delete_product(current_user)
        elif choice == "4":
            view_suppliers()
        elif choice == "5":
            do_add_supplier(current_user)
        elif choice == "6":
            do_delete_supplier(current_user)
        elif choice == "7":
            do_record_transaction(current_user)
        elif choice == "8":
            view_transactions()
        elif choice == "9":
            view_low_stock()
        elif choice == "10":
            view_products_sorted()
        elif choice == "11":
            do_create_user(current_user)
        elif choice == "0":
            print("Logging out...")
            break
        else:
            print("Invalid option, try again.")


def ensure_first_admin_exists():
    """If no users exist yet, prompt to create the very first Admin account.
    This solves the chicken-and-egg problem of 'only Admins can create
    accounts, but no Admin exists yet.'
    """
    conn = get_connection()
    try:
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        conn.close()

    if count == 0:
        print("No users exist yet. Let's create the first Admin account.")
        username = input("Admin username: ").strip()
        password = input("Admin password: ").strip()
        register_user(username, password, "admin")
        print("Admin account created. Please log in.")


def main():
    create_tables()
    ensure_first_admin_exists()

    print("\n=== Inventory Management System ===")
    while True:
        print("\n1. Login")
        print("0. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            user = login(username, password)
            if user is None:
                print("Invalid username or password.")
                continue

            print(f"Welcome, {user.username}! Role: {user.role}")
            print(user.permissions())

            if isinstance(user, Admin):
                admin_menu(user)
            else:
                staff_menu(user)

        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()
