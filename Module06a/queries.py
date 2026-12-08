"""Shared, equivalent analytical queries for SQLite and DuckDB."""

DASHBOARD_SQLITE = """SELECT machine_id, site, technician, SUM(part_price) AS cost
FROM report_history
WHERE done_on >= '2026-01-01'
GROUP BY machine_id, site, technician"""

MONTHLY_SQLITE = """SELECT strftime('%Y-%m', done_on) AS month, machine_id,
       COUNT(*) AS jobs, SUM(part_price) AS cost
FROM report_history
GROUP BY month, machine_id
ORDER BY month, machine_id"""


def duckdb_query(query_name: str, parquet_path: str) -> str:
    """Return the matching DuckDB query for a Parquet path."""
    path = parquet_path.replace("'", "''")
    source = f"read_parquet('{path}')"
    if query_name == "dashboard":
        return f"""SELECT machine_id, site, technician, SUM(part_price) AS cost
FROM {source}
WHERE done_on >= DATE '2026-01-01'
GROUP BY machine_id, site, technician"""
    if query_name == "monthly":
        return f"""SELECT strftime(done_on, '%Y-%m') AS month, machine_id,
       COUNT(*) AS jobs, SUM(part_price) AS cost
FROM {source}
GROUP BY month, machine_id
ORDER BY month, machine_id"""
    raise ValueError(f"Unknown analytical query: {query_name}")


def sqlite_query(query_name: str) -> str:
    if query_name == "dashboard":
        return DASHBOARD_SQLITE
    if query_name == "monthly":
        return MONTHLY_SQLITE
    raise ValueError(f"Unknown analytical query: {query_name}")
