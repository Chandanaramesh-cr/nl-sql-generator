"""
Database Schema Manager
Sets up a sample SQLite database with realistic business data
for the NL-to-SQL demonstration.
"""

import sqlite3
import os
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

DB_PATH = "database/sample.db"

# ─── Schema Definition ─────────────────────────────────────────────────────────

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS customers (
    customer_id   INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    email         TEXT UNIQUE,
    country       TEXT,
    segment       TEXT,  -- 'Enterprise', 'SMB', 'Consumer'
    created_at    DATE
);

CREATE TABLE IF NOT EXISTS products (
    product_id    INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    category      TEXT,
    price         REAL,
    stock         INTEGER
);

CREATE TABLE IF NOT EXISTS orders (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER REFERENCES customers(customer_id),
    order_date    DATE,
    status        TEXT,  -- 'completed', 'pending', 'cancelled'
    total_amount  REAL
);

CREATE TABLE IF NOT EXISTS order_items (
    item_id       INTEGER PRIMARY KEY,
    order_id      INTEGER REFERENCES orders(order_id),
    product_id    INTEGER REFERENCES products(product_id),
    quantity      INTEGER,
    unit_price    REAL
);

CREATE TABLE IF NOT EXISTS employees (
    employee_id   INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    department    TEXT,
    salary        REAL,
    hire_date     DATE,
    manager_id    INTEGER REFERENCES employees(employee_id)
);
"""

SAMPLE_DATA_SQL = """
INSERT OR IGNORE INTO customers VALUES
(1, 'Acme Corp',      'acme@example.com',    'USA',    'Enterprise', '2022-01-15'),
(2, 'Beta LLC',       'beta@example.com',    'UK',     'SMB',        '2022-03-20'),
(3, 'Gamma Inc',      'gamma@example.com',   'Canada', 'Enterprise', '2021-11-05'),
(4, 'Delta Co',       'delta@example.com',   'USA',    'Consumer',   '2023-02-10'),
(5, 'Epsilon Ltd',    'epsilon@example.com', 'Germany','SMB',        '2022-07-18'),
(6, 'Zeta Partners',  'zeta@example.com',    'USA',    'Enterprise', '2021-09-01'),
(7, 'Eta Solutions',  'eta@example.com',     'France', 'SMB',        '2023-04-25'),
(8, 'Theta Group',    'theta@example.com',   'USA',    'Consumer',   '2022-12-01');

INSERT OR IGNORE INTO products VALUES
(1, 'Analytics Pro',  'Software',   299.99, 500),
(2, 'Data Suite',     'Software',   499.99, 300),
(3, 'Cloud Storage',  'Services',   99.99,  999),
(4, 'AI Assistant',   'Software',   799.99, 200),
(5, 'Security Pack',  'Services',   149.99, 750),
(6, 'Mobile SDK',     'Software',   199.99, 400),
(7, 'Support Plan',   'Services',   59.99,  999),
(8, 'Enterprise Suite','Software',  1499.99,100);

INSERT OR IGNORE INTO orders VALUES
(1,  1, '2024-01-10', 'completed', 1299.97),
(2,  2, '2024-01-15', 'completed',  499.99),
(3,  3, '2024-01-20', 'completed', 2399.97),
(4,  4, '2024-02-01', 'pending',    299.99),
(5,  5, '2024-02-10', 'completed',  749.98),
(6,  1, '2024-02-15', 'completed', 1599.98),
(7,  6, '2024-03-01', 'completed', 3999.96),
(8,  7, '2024-03-10', 'cancelled',  199.99),
(9,  8, '2024-03-20', 'completed',  159.98),
(10, 3, '2024-04-01', 'completed', 1499.99);

INSERT OR IGNORE INTO order_items VALUES
(1,  1, 1, 2, 299.99),(2,  1, 3, 3, 99.99),(3,  2, 2, 1, 499.99),
(4,  3, 4, 2, 799.99),(5,  3, 3, 4, 99.99),(6,  4, 1, 1, 299.99),
(7,  5, 5, 3, 149.99),(8,  5, 7, 2, 59.99),(9,  6, 6, 4, 199.99),
(10, 6, 5, 2, 149.99),(11, 7, 8, 2,1499.99),(12, 7, 1, 3, 299.99),
(13, 8, 6, 1, 199.99),(14, 9, 7, 2, 59.99),(15,10, 8, 1,1499.99);

INSERT OR IGNORE INTO employees VALUES
(1, 'Sarah Johnson', 'Engineering',  95000, '2020-03-01', NULL),
(2, 'Mike Chen',     'Engineering',  88000, '2021-06-15', 1),
(3, 'Lisa Park',     'Sales',        75000, '2021-08-20', NULL),
(4, 'Tom Wilson',    'Sales',        68000, '2022-01-10', 3),
(5, 'Amy Brown',     'Marketing',    72000, '2022-03-05', NULL),
(6, 'James Davis',   'Engineering',  92000, '2020-11-01', 1),
(7, 'Emma White',    'Marketing',    65000, '2023-02-14', 5),
(8, 'Chris Lee',     'Sales',        71000, '2022-07-20', 3);
"""


def get_schema_description() -> str:
    """Return a human-readable schema description for the LLM prompt."""
    return """
Database Schema:

TABLE customers:
  - customer_id (INTEGER, PK)
  - name (TEXT)
  - email (TEXT)
  - country (TEXT) — e.g. 'USA', 'UK', 'Canada', 'Germany', 'France'
  - segment (TEXT) — 'Enterprise', 'SMB', 'Consumer'
  - created_at (DATE)

TABLE products:
  - product_id (INTEGER, PK)
  - name (TEXT)
  - category (TEXT) — 'Software', 'Services'
  - price (REAL)
  - stock (INTEGER)

TABLE orders:
  - order_id (INTEGER, PK)
  - customer_id (INTEGER, FK → customers)
  - order_date (DATE)
  - status (TEXT) — 'completed', 'pending', 'cancelled'
  - total_amount (REAL)

TABLE order_items:
  - item_id (INTEGER, PK)
  - order_id (INTEGER, FK → orders)
  - product_id (INTEGER, FK → products)
  - quantity (INTEGER)
  - unit_price (REAL)

TABLE employees:
  - employee_id (INTEGER, PK)
  - name (TEXT)
  - department (TEXT) — 'Engineering', 'Sales', 'Marketing'
  - salary (REAL)
  - hire_date (DATE)
  - manager_id (INTEGER, FK → employees, self-referential)
"""


def setup_database(db_path: str = DB_PATH) -> None:
    """Create and populate the sample database."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.executescript(SAMPLE_DATA_SQL)
    conn.commit()
    conn.close()
    logger.info(f"Database ready at {db_path}")


def execute_query(sql: str, db_path: str = DB_PATH) -> Dict:
    """
    Execute a SQL query and return results.

    Returns:
        Dict with 'columns', 'rows', and 'row_count'
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.execute(sql)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        return {
            "columns": columns,
            "rows": [dict(row) for row in rows],
            "row_count": len(rows),
            "error": None,
        }
    except Exception as e:
        return {"columns": [], "rows": [], "row_count": 0, "error": str(e)}
    finally:
        conn.close()
