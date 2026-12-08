"""Interleaved SQLite/DuckDB analytics benchmark with result equivalence checks."""
import csv
from contextlib import closing
import json
import platform
from pathlib import Path
import sqlite3
import statistics
import sys
import time

import duckdb

from queries import duckdb_query, sqlite_query

MODULE_DIR = Path(__file__).resolve().parent
RESULTS = MODULE_DIR / "benchmark-results"
HISTORY_DB = MODULE_DIR / "history.db"
SNAPPY = MODULE_DIR / "report_history.parquet"
ZSTD = MODULE_DIR / "report_history_zstd.parquet"
RUNS = 5
QUERY_NAMES = ("dashboard", "monthly")


def _canonical(rows: list[tuple]) -> list[tuple]:
    normalized = []
    for row in rows:
        normalized.append(tuple(format(value, ".2f") if isinstance(value, (float, int)) and i == len(row)-1 else str(value)
                               for i, value in enumerate(row)))
    return sorted(normalized)


def _run_sqlite(conn: sqlite3.Connection, name: str) -> list[tuple]:
    return conn.execute(sqlite_query(name)).fetchall()


def _run_duckdb(conn: duckdb.DuckDBPyConnection, name: str, path: Path) -> list[tuple]:
    return conn.execute(duckdb_query(name, str(path))).fetchall()


def run_race(runs: int = RUNS) -> dict:
    for path in (HISTORY_DB, SNAPPY, ZSTD):
        if not path.exists():
            raise FileNotFoundError(f"Missing benchmark input {path}; run prepare.py and to_parquet.py first")
    RESULTS.mkdir(parents=True, exist_ok=True)
    variants = {"sqlite": None, "duckdb_snappy": SNAPPY, "duckdb_zstd": ZSTD}
    all_rows = []
    summary = {"run_count": runs, "queries": {}, "environment": {
        "python": sys.version.split()[0], "sqlite": sqlite3.sqlite_version,
        "duckdb": duckdb.__version__, "platform": platform.platform(),
        "processor": platform.processor(), "parquet_snappy_bytes": SNAPPY.stat().st_size,
        "parquet_zstd_bytes": ZSTD.stat().st_size,
        "history_db_bytes": HISTORY_DB.stat().st_size}}

    with closing(sqlite3.connect(HISTORY_DB.as_uri() + "?mode=ro", uri=True)) as sqlite_conn, closing(duckdb.connect()) as duck_conn:
        for query_name in QUERY_NAMES:
            def execute(variant: str) -> list[tuple]:
                if variant == "sqlite":
                    return _run_sqlite(sqlite_conn, query_name)
                return _run_duckdb(duck_conn, query_name, variants[variant])

            expected = _canonical(execute("sqlite"))
            query_results = {"sqlite": expected}
            for variant in ("duckdb_snappy", "duckdb_zstd"):
                observed = _canonical(execute(variant))
                if observed != expected:
                    raise AssertionError(f"{query_name} results differ: SQLite vs {variant}")
                query_results[variant] = observed

            times = {name: [] for name in variants}
            for run_no in range(runs):
                order = list(variants)
                offset = run_no % len(order)
                order = order[offset:] + order[:offset]
                for variant in order:
                    start = time.perf_counter()
                    rows = execute(variant)
                    elapsed_ms = (time.perf_counter() - start) * 1000
                    if _canonical(rows) != expected:
                        raise AssertionError(f"{query_name} result changed during {variant} benchmark")
                    times[variant].append(elapsed_ms)
            query_info = {"result_rows": len(expected), "equivalent": True, "engines": {}}
            sqlite_median = statistics.median(times["sqlite"])
            for variant, samples in times.items():
                median = statistics.median(samples)
                query_info["engines"][variant] = {
                    "runs_ms": [round(x, 3) for x in samples],
                    "median_ms": round(median, 3), "min_ms": round(min(samples), 3),
                    "max_ms": round(max(samples), 3),
                    "speedup_vs_sqlite": round(sqlite_median / median, 3) if variant != "sqlite" else 1.0}
                all_rows.append({"query": query_name, "engine": variant,
                    "storage": "SQLite row store" if variant == "sqlite" else variant.removeprefix("duckdb_"),
                    "result_rows": len(expected), "runs_ms": ";".join(f"{x:.3f}" for x in samples),
                    "median_ms": round(median, 3), "min_ms": round(min(samples), 3),
                    "max_ms": round(max(samples), 3),
                    "speedup_vs_sqlite": round(sqlite_median / median, 3) if variant != "sqlite" else 1.0})
            summary["queries"][query_name] = query_info

    with (RESULTS / "sqlite-vs-duckdb.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    (RESULTS / "sqlite-vs-duckdb.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    print(json.dumps(run_race(), indent=2))


if __name__ == "__main__":
    main()
