"""Exercise SQLite JSON, expression indexing, plans, and JSON validation."""
import json
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

MODULE_DIR = Path(__file__).resolve().parent
DB_PATH = MODULE_DIR / "polyglot.db"
RESULTS = MODULE_DIR / "results"
VENDOR_PATH = "$.vendor"
DEVICES = [
    ("cnc-01", {"vendor": "Siemens", "firmware": "4.2", "calibrated": "2026-01-10"}),
    ("cnc-02", {"vendor": "Fanuc", "firmware": "3.9"}),
    ("molder-07", {"vendor": "Arburg", "firmware": "8.1", "calibrated": "2025-11-02", "nozzle_mm": 2.5}),
]


def run_json(db_path: Path = DB_PATH, results_dir: Path = RESULTS) -> dict:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as conn, conn:
        if sqlite3.sqlite_version_info < (3, 38, 0):
            raise RuntimeError(f"SQLite {sqlite3.sqlite_version} is too old for STRICT tables and ->> JSON shorthand")
        conn.execute("PRAGMA journal_mode=DELETE")
        conn.execute("DROP TABLE IF EXISTS device")
        conn.execute("""CREATE TABLE device(
            device_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            meta TEXT NOT NULL CHECK(json_valid(meta))
        ) STRICT""")
        conn.executemany("INSERT INTO device(name,meta) VALUES(?,?)",
                         [(name, json.dumps(meta, separators=(",", ":"))) for name, meta in DEVICES])
        extracted = conn.execute("SELECT name,json_extract(meta,?) FROM device ORDER BY device_id", (VENDOR_PATH,)).fetchall()
        firmware = conn.execute("SELECT name,meta ->> '$.firmware' FROM device ORDER BY device_id").fetchall()
        each = conn.execute("SELECT d.name,j.key,j.value FROM device AS d,json_each(d.meta) AS j WHERE d.name=? ORDER BY j.key", ("cnc-01",)).fetchall()
        expected_vendors = [(name, meta["vendor"]) for name, meta in DEVICES]
        expected_firmware = [(name, meta["firmware"]) for name, meta in DEVICES]
        if extracted != expected_vendors or firmware != expected_firmware:
            raise AssertionError("JSON path extraction returned unexpected values")
        if [row[1] for row in each] != ["calibrated", "firmware", "vendor"]:
            raise AssertionError("json_each did not expand the expected cnc-01 keys")
        conn.execute("CREATE INDEX ix_device_vendor ON device(json_extract(meta, '$.vendor'))")
        index_exists = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='index' AND name='ix_device_vendor'").fetchone()[0] == 1
        if not index_exists:
            raise AssertionError("Vendor expression index was not created")
        indexed_sql = "SELECT name FROM device WHERE json_extract(meta, '$.vendor') = ? ORDER BY name"
        shorthand_sql = "SELECT name FROM device WHERE meta ->> '$.vendor' = ? ORDER BY name"
        indexed_rows = conn.execute(indexed_sql, ("Fanuc",)).fetchall()
        shorthand_rows = conn.execute(shorthand_sql, ("Fanuc",)).fetchall()
        if indexed_rows != shorthand_rows or indexed_rows != [("cnc-02",)]:
            raise AssertionError("Equivalent JSON vendor filters returned different rows")
        plans = {
            "json_extract": [list(row) for row in conn.execute("EXPLAIN QUERY PLAN " + indexed_sql, ("Fanuc",))],
            "arrow_shorthand_same_path": [list(row) for row in conn.execute("EXPLAIN QUERY PLAN " + shorthand_sql, ("Fanuc",))],
        }
        conn.execute("SAVEPOINT invalid_json_test")
        try:
            conn.execute("INSERT INTO device(name,meta) VALUES(?,?)", ("invalid", "{not valid json"))
        except sqlite3.IntegrityError as exc:
            invalid_rejected = str(exc)
        else:
            raise AssertionError("json_valid CHECK accepted malformed JSON")
        finally:
            conn.execute("ROLLBACK TO invalid_json_test")
            conn.execute("RELEASE invalid_json_test")
        if conn.execute("SELECT COUNT(*) FROM device").fetchone()[0] != 3:
            raise AssertionError("Invalid JSON test changed the device rows")
        result = {
            "sqlite_version": sqlite3.sqlite_version,
            "database": str(db_path),
            "strict_table": True,
            "expression_index_created": index_exists,
            "device_count": 3,
            "json_extract_vendors": extracted,
            "arrow_firmware": firmware,
            "json_each_cnc01": each,
            "vendor_filter_rows": indexed_rows,
            "equivalent_results": True,
            "invalid_json_rejected": invalid_rejected,
            "plans": plans,
        }
    (results_dir / "json-query-plans.txt").write_text(
        "Expression-index predicate (same path, function expression):\n" +
        "\n".join(" | ".join(map(str, row)) for row in plans["json_extract"]) +
        "\n\nArrow shorthand predicate (same path and value):\n" +
        "\n".join(" | ".join(map(str, row)) for row in plans["arrow_shorthand_same_path"]) + "\n",
        encoding="utf-8")
    (results_dir / "json-results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_json(), indent=2))
