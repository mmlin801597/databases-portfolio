"""Compare 50,000 keyed session writes/reads in shelve and SQLite."""
import csv
import dbm
import json
import platform
from pathlib import Path
import shelve
import sqlite3
import statistics
import sys
import tempfile
import time

MODULE_DIR = Path(__file__).resolve().parent
RESULTS = MODULE_DIR / "results"
N = 50_000
RUNS = 5


def session_rows(n: int = N):
    return [(f"session-{i}", f"user-{i % 100}:filter=city:{i % 4}") for i in range(n)]


def _size_for_shelf(prefix: Path) -> int:
    return sum(path.stat().st_size for path in prefix.parent.glob(prefix.name + "*") if path.is_file())


def run_once(directory: Path, run_no: int, n: int = N) -> dict:
    expected = session_rows(n)
    shelf_prefix = directory / f"shelf-{run_no}"
    start_open = time.perf_counter()
    with shelve.open(str(shelf_prefix), flag="n", writeback=False) as store:
        shelf_open_ms = (time.perf_counter() - start_open) * 1000
        start = time.perf_counter()
        for key, value in expected:
            store[key] = value
        store.sync()
        shelf_write_ms = (time.perf_counter() - start) * 1000
        backend = dbm.whichdb(str(shelf_prefix)) or "unknown"
        start = time.perf_counter()
        shelf_values = [store[key] for key, _ in expected]
        shelf_read_ms = (time.perf_counter() - start) * 1000
    if shelf_values != [value for _, value in expected]:
        raise AssertionError("shelve read-back mismatch")
    shelf_bytes = _size_for_shelf(shelf_prefix)

    sqlite_path = directory / f"sessions-{run_no}.db"
    conn = sqlite3.connect(sqlite_path)
    conn.execute("CREATE TABLE session(k TEXT PRIMARY KEY,v TEXT NOT NULL) STRICT")
    start = time.perf_counter()
    conn.executemany("INSERT OR REPLACE INTO session(k,v) VALUES(?,?)", expected)
    conn.commit()
    sqlite_write_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    sqlite_values = [conn.execute("SELECT v FROM session WHERE k=?", (key,)).fetchone()[0]
                     for key, _ in expected]
    sqlite_read_ms = (time.perf_counter() - start) * 1000
    if sqlite_values != shelf_values:
        raise AssertionError("SQLite and shelve read-back values differ")
    city_counts = conn.execute("""SELECT substr(v,instr(v,'filter=city:')+12) AS city_filter,
        COUNT(*) FROM session GROUP BY city_filter ORDER BY city_filter""").fetchall()
    if city_counts != [(str(i), n // 4) for i in range(4)]:
        raise AssertionError(f"SQLite cross-session query returned unexpected groups: {city_counts}")
    sqlite_total = conn.execute("SELECT COUNT(*) FROM session").fetchone()[0]
    conn.close()
    if sqlite_total != n:
        raise AssertionError(f"SQLite stored {sqlite_total} sessions, expected {n}")
    return {"run": run_no, "rows": n, "shelve_backend": backend,
            "shelve_open_ms": shelf_open_ms, "shelve_write_ms": shelf_write_ms,
            "shelve_read_ms": shelf_read_ms, "shelve_total_ms": shelf_write_ms + shelf_read_ms,
            "shelve_bytes": shelf_bytes, "sqlite_write_ms": sqlite_write_ms,
            "sqlite_read_ms": sqlite_read_ms, "sqlite_total_ms": sqlite_write_ms + sqlite_read_ms,
            "sqlite_bytes": sqlite_path.stat().st_size,
            "sqlite_city_filter_counts": city_counts}


def run_benchmark(runs: int = RUNS, n: int = N) -> dict:
    RESULTS.mkdir(parents=True, exist_ok=True)
    samples=[]
    with tempfile.TemporaryDirectory(prefix="module06b-kv-") as directory:
        base=Path(directory)
        for run_no in range(1,runs+1):
            samples.append(run_once(base,run_no,n))
    metrics=("shelve_write_ms","shelve_read_ms","shelve_total_ms","sqlite_write_ms","sqlite_read_ms","sqlite_total_ms")
    summary={metric:{"runs_ms":[round(r[metric],3) for r in samples],
        "median_ms":round(statistics.median(r[metric] for r in samples),3),
        "min_ms":round(min(r[metric] for r in samples),3),"max_ms":round(max(r[metric] for r in samples),3)} for metric in metrics}
    output={"sessions_per_run":n,"repeat_runs":runs,"platform":platform.platform(),
        "python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,
        "shelve_backend":samples[-1]["shelve_backend"],"runs":samples,"summary":summary,
        "access_pattern":f"write all {n:,} keys, then read each key once in the same order",
        "equivalent_values_validated":True}
    fields=["run","rows","shelve_backend","shelve_write_ms","shelve_read_ms","shelve_total_ms","shelve_bytes","sqlite_write_ms","sqlite_read_ms","sqlite_total_ms","sqlite_bytes"]
    with (RESULTS/"kv-benchmark.csv").open("w",newline="",encoding="utf-8") as file:
        writer=csv.DictWriter(file,fieldnames=fields);writer.writeheader();writer.writerows([{k:r[k] for k in fields} for r in samples])
    (RESULTS/"kv-benchmark.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    return output


if __name__ == "__main__":
    print(json.dumps(run_benchmark(),indent=2))
