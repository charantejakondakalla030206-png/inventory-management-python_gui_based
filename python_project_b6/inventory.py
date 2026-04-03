"""
inventory.py — Backend logic for Inventory Management System
Uses SQLite3 (built-in). No input() usage. Each function manages its own connection.
Compatible with Python 3.9+
"""

import sqlite3
from typing import List, Tuple, Optional

DB_NAME = "inventory.db"


# ─────────────────────────────────────────────
#  DATABASE INIT
# ─────────────────────────────────────────────

def init_db() -> None:
    """Create the database and products table if they don't exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT    NOT NULL,
            quantity INTEGER DEFAULT 0,
            price    REAL    DEFAULT 0.0,
            category TEXT    DEFAULT ''
        )
    """)
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  CRUD OPERATIONS
# ─────────────────────────────────────────────

def add_product(name: str, quantity: int, price: float, category: str) -> None:
    """Insert a new product record."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO products (name, quantity, price, category) VALUES (?, ?, ?, ?)",
        (name.strip(), int(quantity), float(price), category.strip())
    )
    conn.commit()
    conn.close()


def get_all_products() -> List[Tuple]:
    """Return all product records as a list of tuples."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, quantity, price, category FROM products ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_product(product_id: int, name: str, quantity: int, price: float, category: str) -> None:
    """Update an existing product by ID."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE products
           SET name = ?, quantity = ?, price = ?, category = ?
           WHERE id = ?""",
        (name.strip(), int(quantity), float(price), category.strip(), int(product_id))
    )
    conn.commit()
    conn.close()


def delete_product(product_id: int) -> None:
    """Delete a product by ID."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (int(product_id),))
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  SEARCH & FILTER
# ─────────────────────────────────────────────

def search_products(keyword: str) -> List[Tuple]:
    """Search products by name or category (case-insensitive)."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    pattern = f"%{keyword.strip()}%"
    cursor.execute(
        """SELECT id, name, quantity, price, category
           FROM products
           WHERE name LIKE ? OR category LIKE ?
           ORDER BY id ASC""",
        (pattern, pattern)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def low_stock_products(threshold: int = 5) -> List[Tuple]:
    """Return products whose quantity is at or below the threshold."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """SELECT id, name, quantity, price, category
           FROM products
           WHERE quantity <= ?
           ORDER BY quantity ASC""",
        (int(threshold),)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows