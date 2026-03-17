"""Tests for NL-to-SQL Generator."""

import pytest
import os
import sqlite3
from database.db_manager import setup_database, execute_query, get_schema_description, DB_PATH


@pytest.fixture(scope="module", autouse=True)
def db():
    """Set up test database."""
    setup_database()
    yield
    # Leave db for inspection after tests


class TestDatabaseSetup:
    def test_database_file_created(self):
        assert os.path.exists(DB_PATH)

    def test_customers_table_populated(self):
        result = execute_query("SELECT COUNT(*) AS count FROM customers")
        assert result["rows"][0]["count"] > 0

    def test_products_table_populated(self):
        result = execute_query("SELECT COUNT(*) AS count FROM products")
        assert result["rows"][0]["count"] > 0

    def test_orders_table_populated(self):
        result = execute_query("SELECT COUNT(*) AS count FROM orders")
        assert result["rows"][0]["count"] > 0

    def test_employees_table_populated(self):
        result = execute_query("SELECT COUNT(*) AS count FROM employees")
        assert result["rows"][0]["count"] > 0


class TestExecuteQuery:
    def test_simple_select(self):
        result = execute_query("SELECT name, country FROM customers LIMIT 3")
        assert result["error"] is None
        assert len(result["rows"]) == 3
        assert "name" in result["columns"]
        assert "country" in result["columns"]

    def test_aggregation_query(self):
        result = execute_query("""
            SELECT country, COUNT(*) AS customer_count
            FROM customers
            GROUP BY country
            ORDER BY customer_count DESC
        """)
        assert result["error"] is None
        assert result["row_count"] > 0

    def test_join_query(self):
        result = execute_query("""
            SELECT c.name AS customer, o.total_amount
            FROM customers c
            JOIN orders o ON c.customer_id = o.customer_id
            WHERE o.status = 'completed'
            ORDER BY o.total_amount DESC
            LIMIT 5
        """)
        assert result["error"] is None
        assert len(result["rows"]) <= 5

    def test_invalid_sql_returns_error(self):
        result = execute_query("SELECT * FROM nonexistent_table")
        assert result["error"] is not None
        assert result["rows"] == []

    def test_returns_column_names(self):
        result = execute_query("SELECT customer_id, name FROM customers LIMIT 1")
        assert "customer_id" in result["columns"]
        assert "name" in result["columns"]

    def test_top_customers_query(self):
        result = execute_query("""
            SELECT c.name, SUM(o.total_amount) AS total_revenue
            FROM customers c
            JOIN orders o ON c.customer_id = o.customer_id
            WHERE o.status = 'completed'
            GROUP BY c.customer_id, c.name
            ORDER BY total_revenue DESC
            LIMIT 5
        """)
        assert result["error"] is None
        assert result["row_count"] > 0
        assert "total_revenue" in result["columns"]


class TestSchemaDescription:
    def test_schema_contains_all_tables(self):
        schema = get_schema_description()
        for table in ["customers", "products", "orders", "order_items", "employees"]:
            assert table in schema

    def test_schema_contains_key_columns(self):
        schema = get_schema_description()
        for col in ["customer_id", "total_amount", "salary", "product_id"]:
            assert col in schema
