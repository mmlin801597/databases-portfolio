"""Save DuckDB EXPLAIN ANALYZE for the exact benchmark queries."""
from contextlib import closing
from pathlib import Path
import sqlite3

import duckdb

from queries import duckdb_query, sqlite_query
from to_parquet import sql_literal

MODULE_DIR = Path(__file__).resolve().parent
OUT = MODULE_DIR / "benchmark-results" / "explain-analyze.txt"
PARQUET = MODULE_DIR / "report_history.parquet"
HISTORY = MODULE_DIR / "history.db"


def capture_explain() -> str:
    if not PARQUET.exists() or not HISTORY.exists():
        raise FileNotFoundError("Run prepare.py and to_parquet.py before explain.py")
    sections = [f"DuckDB {duckdb.__version__} EXPLAIN ANALYZE; source={PARQUET.name}"]
    with closing(duckdb.connect()) as conn, closing(sqlite3.connect(HISTORY.as_uri() + "?mode=ro", uri=True)) as sqlite_conn:
        for name in ("dashboard", "monthly"):
            query = duckdb_query(name, str(PARQUET))
            sections.extend([f"\n=== {name.upper()} (same SQL workload as race.py) ===", query, "\n--- DuckDB EXPLAIN ANALYZE ---"])
            plan = conn.execute("EXPLAIN ANALYZE " + query).fetchone()[1]
            sections.append(plan)
            sections.append("\n--- SQLite EXPLAIN QUERY PLAN ---")
            for row in sqlite_conn.execute("EXPLAIN QUERY PLAN " + sqlite_query(name)):
                sections.append(" | ".join(str(value) for value in row))
    text = "\n".join(sections) + "\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    capture_explain()
    print(f"EXPLAIN ANALYZE plans saved to {OUT}")
