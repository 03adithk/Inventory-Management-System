# Inventory Management System (Python + SQLite3)

A command-line Inventory Management System built with Python and SQLite3,
featuring role-based access control (Admin/Staff), hashed passwords, and
full CRUD operations across a related, multi-table database.

## Features

- **Admin & Staff roles** with different permissions (OOP inheritance/polymorphism)
- **Hashed passwords** (SHA-256) — no plain-text passwords stored
- **Product management** — add, view, update, delete
- **Supplier management** — add, view, update, delete
- **Stock transactions** — record stock IN (purchases) and OUT (sales), with
  automatic quantity updates and full transaction history
- **Low stock report** (via a generator, memory-efficient)
- **Sorting** products by price/quantity/name (lambda functions)
- **Input validation** using regular expressions (username, email, phone, price)
- **Activity logging** — every important action is logged with a timestamp
  to `activity_log.txt` (via a custom `@log_action` decorator)
- **Exception handling** throughout for invalid input and database errors

## Project Structure

```
inventory_project/
├── database.py       # DB connection + table creation (schema)
├── utils.py           # Password hashing + regex validation helpers
├── decorators.py       # @log_action, @login_required, @admin_required
├── users.py            # User / Admin / Staff classes + login/register
├── suppliers.py         # Supplier CRUD
├── products.py           # Product CRUD, sorting, low-stock generator
├── transactions.py        # Stock IN/OUT transactions
├── main.py                 # CLI entry point (run this file)
└── README.md
```

## Database Schema

| Table          | Key Columns                                                        | Related To                     |
|----------------|---------------------------------------------------------------------|---------------------------------|
| `users`        | id, username, password (hashed), role (admin/staff)                | -                                |
| `suppliers`    | id, name, contact, email                                           | -                                |
| `products`     | id, name, category, quantity, price, supplier_id (FK)              | → suppliers                     |
| `transactions` | id, product_id (FK), type (IN/OUT), quantity, date, user_id (FK)   | → products, users                |

## Requirements

- Python 3.8+
- No external libraries required (`sqlite3`, `hashlib`, `re`, `datetime`,
  `functools` are all part of Python's standard library)

## How to Run

1. Make sure all files are in the same folder.
2. Open a terminal in that folder.
3. Run:
   ```
   python3 main.py
   ```
4. On first run, since no users exist yet, you'll be prompted to create the
   first **Admin** account.
5. After that, log in with that Admin account. Only Admins can create
   further Admin or Staff accounts (Menu option 11).

## Usage Notes

- **Admin** can: manage products, suppliers, users, and view all reports.
- **Staff** can: view products/suppliers, record stock transactions, view
  transaction history and low-stock report — but cannot delete products/
  suppliers or create users.
- Product **quantity is never edited directly** — it only changes through
  recorded transactions (IN/OUT), so the transaction history always
  accurately reflects the current stock level.
- `inventory.db` (the database) and `activity_log.txt` (the action log)
  are created automatically the first time you run the program.

## Example Flow

```
1. Login
0. Exit
> 1
Username: admin
Password: ********
Welcome, admin! Role: admin

--- Admin Menu ---
1. View Products
2. Add Product
...
```

## Author's Notes

This project was built to demonstrate: control structures, collections
(list/tuple/dict/set), functions (built-in/user-defined/lambda/recursion),
modules, exception handling, file handling, OOP (inheritance, polymorphism,
abstraction, encapsulation), regular expressions, decorators, generators,
and SQLite3 database integration (CRUD with create/read/update/delete).
