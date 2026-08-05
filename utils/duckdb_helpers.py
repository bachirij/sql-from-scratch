"""
utils/duckdb_helpers.py
-----------------------
Utility functions for loading datasets and displaying query results
inside notebooks.
"""

import os
import duckdb
import pandas as pd

# Project root directory (one level above /utils)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATASETS = os.path.join(ROOT, "datasets")


def get_conn() -> duckdb.DuckDBPyConnection:
    """Return an in-memory DuckDB connection with all datasets loaded."""
    conn = duckdb.connect()
    _load_all(conn)
    return conn


def _load_all(conn: duckdb.DuckDBPyConnection) -> None:
    """Load all CSV files as DuckDB views."""
    tables = {
        "customers": "customers.csv",
        "products": "products.csv",
        "orders": "orders.csv",
        "order_items": "order_items.csv",
        "energy": "energy.csv",
    }

    for table, filename in tables.items():
        path = os.path.join(DATASETS, filename)
        if os.path.exists(path):
            conn.execute(
                f"CREATE OR REPLACE VIEW {table} AS SELECT * FROM read_csv_auto('{path}')"
            )


def sql(query: str, conn: duckdb.DuckDBPyConnection = None) -> pd.DataFrame:
    """
    Execute a SQL query and return the result as a pandas DataFrame.
    Creates a temporary connection if none is provided.
    """
    if conn is None:
        conn = get_conn()
    return conn.execute(query).df()


def show_tables(conn: duckdb.DuckDBPyConnection = None) -> pd.DataFrame:
    """Display the available tables along with their row counts."""
    if conn is None:
        conn = get_conn()

    tables = ["customers", "products", "orders", "order_items", "energy"]
    rows = []

    for t in tables:
        try:
            count = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            cols = conn.execute(f"DESCRIBE {t}").df()["column_name"].tolist()

            rows.append({
                "table": t,
                "rows": count,
                "columns": len(cols),
                "column_names": ", ".join(cols),
            })

        except Exception:
            rows.append({
                "table": t,
                "rows": "[ERROR] Not loaded",
                "columns": "-",
                "column_names": "-",
            })

    return pd.DataFrame(rows)


def schema(table: str, conn: duckdb.DuckDBPyConnection = None) -> pd.DataFrame:
    """Display the schema of a table (column names and data types)."""
    if conn is None:
        conn = get_conn()

    return conn.execute(f"DESCRIBE {table}").df()[["column_name", "column_type"]]