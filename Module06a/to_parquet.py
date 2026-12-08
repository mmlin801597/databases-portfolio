"""Expand the original Module 5 CSV tenfold into Snappy and Zstandard Parquet."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import time

import duckdb

MODULE_DIR = Path(__file__).resolve().parent
ROOT = MODULE_DIR.parent
CSV_PATH = MODULE_DIR / "report_jobpart.csv"
HISTORY_DB = MODULE_DIR / "history.db"
PARQUET_PATH = MODULE_DIR / "report_history.parquet"
ZSTD_PATH = MODULE_DIR / "report_history_zstd.parquet"
RESULTS_DIR = MODULE_DIR / "benchmark-results"
ROWS = 2_000_000


def sql_literal(path: Path) -> str:
    return "'" + str(path.resolve()).replace("'", "''") + "'"


def _source_fingerprint_sqlite(db_path: Path) -> str:
    digest = hashlib.sha256()
    with closing(sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)) as conn:
        cursor = conn.execute("""SELECT job_id,machine_id,site,technician,part_no,
            part_price,done_on FROM report_history ORDER BY job_id,part_no""")
        while batch := cursor.fetchmany(20_000):
            for row in batch:
                normalized = [str(row[0]), row[1], row[2], row[3], row[4],
                              format(float(row[5]), ".2f"), row[6]]
                digest.update(("\x1f".join(normalized) + "\n").encode("utf-8"))
    return digest.hexdigest()


def _fingerprint_duckdb(conn: duckdb.DuckDBPyConnection, parquet_path: Path) -> str:
    digest = hashlib.sha256()
    cursor = conn.execute(f"""SELECT job_id,machine_id,site,technician,part_no,
        part_price,done_on FROM read_parquet({sql_literal(parquet_path)})
        ORDER BY job_id,part_no""")
    while batch := cursor.fetchmany(20_000):
        for row in batch:
            day = row[6].isoformat() if hasattr(row[6], "isoformat") else str(row[6])
            normalized = [str(row[0]), row[1], row[2], row[3], row[4],
                          format(float(row[5]), ".2f"), day]
            digest.update(("\x1f".join(normalized) + "\n").encode("utf-8"))
    return digest.hexdigest()


def _write_parquet(conn: duckdb.DuckDBPyConnection, csv_path: Path,
                   output_path: Path, compression: str) -> None:
    fd, name = tempfile.mkstemp(prefix="parquet-build-", suffix=".parquet", dir=output_path.parent)
    os.close(fd)
    temp_path = Path(name)
    try:
        conn.execute(f"""COPY (
            SELECT CAST(r.job_id + q.quarter * 1000000 AS BIGINT) AS job_id,
                   r.machine_id, r.site, r.technician, r.part_no,
                   CAST(r.part_price AS DOUBLE) AS part_price,
                   CAST(CAST(r.done_on AS DATE) + CAST(q.quarter * 91 AS INTEGER) AS DATE) AS done_on
            FROM read_csv_auto({sql_literal(csv_path)}, header=true) AS r
            CROSS JOIN range(0, 10) AS q(quarter)
        ) TO {sql_literal(temp_path)} (FORMAT PARQUET, COMPRESSION {compression})""")
        os.replace(temp_path, output_path)
    finally:
        temp_path.unlink(missing_ok=True)


def build_parquet(csv_path: Path = CSV_PATH, history_db: Path = HISTORY_DB,
                  parquet_path: Path = PARQUET_PATH, zstd_path: Path = ZSTD_PATH,
                  results_dir: Path = RESULTS_DIR) -> dict:
    """Create both Parquet encodings and prove row-level equivalence to history.db."""
    for path in (csv_path, history_db):
        if not path.exists():
            raise FileNotFoundError(f"Required Module 6a input missing: {path}. Run prepare.py first.")
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(duckdb.connect()) as conn:
        csv_rows = conn.execute(f"SELECT COUNT(*) FROM read_csv_auto({sql_literal(csv_path)}, header=true)").fetchone()[0]
        if csv_rows != 200_000:
            raise ValueError(f"Expected original 200,000-row CSV, found {csv_rows:,} rows")
        _write_parquet(conn, csv_path, parquet_path, "SNAPPY")
        _write_parquet_from_parquet(conn, parquet_path, zstd_path)

        hist_metrics = _sqlite_metrics(history_db)
        parquet_metrics = _duckdb_metrics(conn, parquet_path)
        zstd_metrics = _duckdb_metrics(conn, zstd_path)
        history_hash = _source_fingerprint_sqlite(history_db)
        parquet_hash = _fingerprint_duckdb(conn, parquet_path)
        zstd_hash = _fingerprint_duckdb(conn, zstd_path)
        if history_metrics_equivalent(hist_metrics, parquet_metrics) is False:
            raise AssertionError(f"History and Snappy Parquet aggregates differ: {hist_metrics} != {parquet_metrics}")
        if history_hash != parquet_hash or history_hash != zstd_hash:
            raise AssertionError("Row-level SHA-256 differs between history SQLite and Parquet")

        # The same dashboard workload is used for both compression variants.
        query = f"""SELECT machine_id,site,technician,SUM(part_price) AS cost
            FROM read_parquet({sql_literal(parquet_path)})
            WHERE done_on >= DATE '2026-01-01'
            GROUP BY machine_id,site,technician"""
        zstd_query = query.replace(sql_literal(parquet_path), sql_literal(zstd_path))
        conn.execute(query).fetchall()
        conn.execute(zstd_query).fetchall()
        compression_samples = {"snappy": [], "zstd": []}
        for run in range(5):
            order = ("snappy", "zstd") if run % 2 == 0 else ("zstd", "snappy")
            for variant in order:
                start = time.perf_counter()
                conn.execute(query if variant == "snappy" else zstd_query).fetchall()
                compression_samples[variant].append((time.perf_counter() - start) * 1000)

        output = {
            "rows": ROWS,
            "csv_rows": csv_rows,
            "history": hist_metrics,
            "parquet_snappy": parquet_metrics,
            "parquet_zstd": zstd_metrics,
            "sha256_row_fingerprint": history_hash,
            "files": {
                "module05_source_db_bytes": (ROOT / "Module05" / "normalize.db").stat().st_size,
                "original_csv_bytes": csv_path.stat().st_size,
                "history_db_bytes": history_db.stat().st_size,
                "snappy_parquet_bytes": parquet_path.stat().st_size,
                "zstd_parquet_bytes": zstd_path.stat().st_size,
            },
            "compression_dashboard_ms": compression_samples,
        }
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "conversion-results.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output


def _write_parquet_from_parquet(conn: duckdb.DuckDBPyConnection,
                                input_path: Path, output_path: Path) -> None:
    fd, name = tempfile.mkstemp(prefix="zstd-build-", suffix=".parquet", dir=output_path.parent)
    os.close(fd)
    temp_path = Path(name)
    try:
        conn.execute(f"COPY (SELECT * FROM read_parquet({sql_literal(input_path)})) "
                     f"TO {sql_literal(temp_path)} (FORMAT PARQUET, COMPRESSION ZSTD)")
        os.replace(temp_path, output_path)
    finally:
        temp_path.unlink(missing_ok=True)


def _sqlite_metrics(db_path: Path) -> dict:
    with closing(sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)) as conn:
        return {"rows": conn.execute("SELECT COUNT(*) FROM report_history").fetchone()[0],
                "sum_part_price": conn.execute("SELECT ROUND(SUM(part_price),2) FROM report_history").fetchone()[0],
                "min_date": conn.execute("SELECT MIN(done_on) FROM report_history").fetchone()[0],
                "max_date": conn.execute("SELECT MAX(done_on) FROM report_history").fetchone()[0]}


def _duckdb_metrics(conn: duckdb.DuckDBPyConnection, path: Path) -> dict:
    row = conn.execute(f"SELECT COUNT(*),ROUND(SUM(part_price),2),MIN(done_on),MAX(done_on) FROM read_parquet({sql_literal(path)})").fetchone()
    return {"rows": row[0], "sum_part_price": float(row[1]),
            "min_date": row[2].isoformat(), "max_date": row[3].isoformat()}


def history_metrics_equivalent(left: dict, right: dict) -> bool:
    return (left["rows"] == right["rows"] == ROWS
            and float(left["sum_part_price"]) == float(right["sum_part_price"])
            and left["min_date"] == right["min_date"]
            and left["max_date"] == right["max_date"])


def main() -> None:
    result = build_parquet()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
