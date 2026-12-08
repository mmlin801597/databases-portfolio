"""Rebuild Module 5's source if absent, then create the ten-quarter history."""
from contextlib import closing
import csv
import os
from pathlib import Path
import sqlite3
import tempfile

ROOT = Path(__file__).resolve().parent.parent
MODULE_DIR = Path(__file__).resolve().parent
SOURCE_DB = ROOT / "Module05" / "normalize.db"
SOURCE_SETUP = ROOT / "Module05" / "setup.sql"
HISTORY_DB = MODULE_DIR / "history.db"
CSV_PATH = MODULE_DIR / "report_jobpart.csv"
QUARTERS = 10
ROWS_PER_QUARTER = 200_000
EXPECTED_SOURCE_COLUMNS = [
    "job_id", "machine_id", "site", "technician", "part_no", "part_price", "done_on"
]


def _validate_source(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Module 5 database not found: {path}")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as conn:
        tables = {row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )}
        if "report_jobpart" not in tables:
            raise ValueError(f"{path} exists but has no report_jobpart table; preserving it unchanged")
        columns = [row[1] for row in conn.execute("PRAGMA table_info(report_jobpart)")]
        if columns != EXPECTED_SOURCE_COLUMNS:
            raise ValueError(f"Unexpected report_jobpart columns in {path}: {columns}")
        rows = conn.execute("SELECT COUNT(*) FROM report_jobpart").fetchone()[0]
        if rows != ROWS_PER_QUARTER:
            raise ValueError(f"Expected {ROWS_PER_QUARTER:,} Module 5 rows, found {rows:,}")
        aggregate = conn.execute("""SELECT ROUND(SUM(part_price), 2), MIN(done_on), MAX(done_on),
            COUNT(DISTINCT machine_id), COUNT(DISTINCT site),
            COUNT(DISTINCT technician), COUNT(DISTINCT part_no)
            FROM report_jobpart""").fetchone()
        if aggregate[0] != 2_100_000.0 or aggregate[3:] != (50, 2, 7, 10):
            raise ValueError(f"Module 5 source aggregates do not match setup.sql: {aggregate}")
        return {"rows": rows, "columns": columns, "sum_part_price": aggregate[0],
                "min_done_on": aggregate[1], "max_done_on": aggregate[2],
                "distinct_machines": aggregate[3], "distinct_sites": aggregate[4],
                "distinct_technicians": aggregate[5], "distinct_parts": aggregate[6]}


def ensure_source_database() -> bool:
    """Create the ignored Module 5 database only if it is absent; never replace it."""
    if SOURCE_DB.exists():
        _validate_source(SOURCE_DB)
        return False
    if not SOURCE_SETUP.exists():
        raise FileNotFoundError(f"Cannot rebuild the missing Module 5 DB; setup file absent: {SOURCE_SETUP}")
    SOURCE_DB.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix="normalize-rebuild-", suffix=".db", dir=SOURCE_DB.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        with closing(sqlite3.connect(temp_path)) as conn:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.executescript(SOURCE_SETUP.read_text(encoding="utf-8"))
            conn.commit()
        _validate_source(temp_path)
        try:
            # A hard link is atomic and refuses to overwrite a file created concurrently.
            os.link(temp_path, SOURCE_DB)
        except FileExistsError:
            _validate_source(SOURCE_DB)
        except OSError:
            if SOURCE_DB.exists():
                _validate_source(SOURCE_DB)
            else:
                os.rename(temp_path, SOURCE_DB)
        return True
    finally:
        temp_path.unlink(missing_ok=True)


def _export_source_csv(source_db: Path, output_path: Path) -> None:
    fd, temp_name = tempfile.mkstemp(prefix="report-jobpart-", suffix=".csv", dir=output_path.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        with closing(sqlite3.connect(source_db.as_uri() + "?mode=ro", uri=True)) as conn:
            with temp_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(EXPECTED_SOURCE_COLUMNS)
                cursor = conn.execute("SELECT job_id,machine_id,site,technician,part_no,part_price,done_on FROM report_jobpart ORDER BY job_id,part_no")
                while batch := cursor.fetchmany(10_000):
                    writer.writerows(batch)
        os.replace(temp_path, output_path)
    finally:
        temp_path.unlink(missing_ok=True)


def build_history(source_db: Path = SOURCE_DB, history_db: Path = HISTORY_DB,
                  csv_path: Path = CSV_PATH) -> dict:
    """Create the expanded SQLite history and the unexpanded 200k CSV export."""
    source_metrics = _validate_source(source_db)
    history_db.parent.mkdir(parents=True, exist_ok=True)
    _export_source_csv(source_db, csv_path)
    fd, temp_name = tempfile.mkstemp(prefix="history-build-", suffix=".db", dir=history_db.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        with closing(sqlite3.connect(temp_path)) as conn:
            conn.execute("PRAGMA journal_mode=DELETE")
            conn.execute("ATTACH DATABASE ? AS original", (str(source_db),))
            conn.execute("""CREATE TABLE report_history(
                job_id INTEGER NOT NULL, machine_id TEXT NOT NULL, site TEXT NOT NULL,
                technician TEXT NOT NULL, part_no TEXT NOT NULL,
                part_price REAL NOT NULL, done_on TEXT NOT NULL)""")
            conn.execute("""WITH RECURSIVE quarter(k) AS (
                    SELECT 0 UNION ALL SELECT k+1 FROM quarter WHERE k+1 < ?)
                INSERT INTO report_history
                SELECT r.job_id + quarter.k * 1000000, r.machine_id, r.site,
                       r.technician, r.part_no, r.part_price,
                       date(r.done_on, printf('+%d days', quarter.k * 91))
                FROM original.report_jobpart AS r CROSS JOIN quarter""", (QUARTERS,))
            conn.commit()
            actual_rows = conn.execute("SELECT COUNT(*) FROM report_history").fetchone()[0]
            aggregate = conn.execute("SELECT ROUND(SUM(part_price),2),MIN(done_on),MAX(done_on),MIN(job_id),MAX(job_id) FROM report_history").fetchone()
            expected_max_date = conn.execute("SELECT date(?, '+819 days')", (source_metrics["max_done_on"],)).fetchone()[0]
            if actual_rows != ROWS_PER_QUARTER * QUARTERS:
                raise AssertionError(f"Expected 2,000,000 historical rows, got {actual_rows:,}")
            if aggregate != (source_metrics["sum_part_price"] * QUARTERS,
                             source_metrics["min_done_on"], expected_max_date, 1, 9_020_000):
                raise AssertionError(f"Unexpected historical aggregates: {aggregate}")
        os.replace(temp_path, history_db)
    finally:
        temp_path.unlink(missing_ok=True)

    with csv_path.open("r", newline="", encoding="utf-8") as file:
        csv_rows = sum(1 for _ in file) - 1
    if csv_rows != ROWS_PER_QUARTER:
        raise AssertionError(f"Expected 200,000 CSV data rows, got {csv_rows:,}")
    return {"source": source_metrics, "history_rows": actual_rows,
            "history_sum_part_price": aggregate[0], "history_min_date": aggregate[1],
            "history_max_date": aggregate[2], "csv_rows": csv_rows,
            "history_db_bytes": history_db.stat().st_size,
            "csv_bytes": csv_path.stat().st_size}


def main() -> None:
    rebuilt = ensure_source_database()
    print("source_rebuilt_from_Module05_setup_sql:", rebuilt)
    print("source_path:", SOURCE_DB)
    print("source_bytes:", SOURCE_DB.stat().st_size)
    print("history_and_csv:", build_history())


if __name__ == "__main__":
    main()
