"""Compare small transactional workloads without persistent benchmark files."""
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

MODULE_DIR = Path(__file__).resolve().parent
OUT = MODULE_DIR / "benchmark-results" / "boundary-results.csv"
N = 1_000
RUNS = 5
INSERT = "INSERT INTO s(id,k,v) VALUES(?,?,?)"


def _sqlite_run() -> dict:
    with closing(sqlite3.connect(":memory:")) as conn:
        conn.execute("CREATE TABLE s(id INTEGER PRIMARY KEY,k TEXT NOT NULL,v REAL NOT NULL)")
        conn.execute("CREATE INDEX ix_s_k ON s(k)")
        conn.commit()
        rows = [(i, f"k{i}", i * 1.5) for i in range(N)]
        results = {}
        start = time.perf_counter(); conn.execute("BEGIN")
        for row in rows: conn.execute(INSERT, row)
        conn.commit(); results["single_row_inserts"] = (time.perf_counter()-start)*1000
        conn.execute("DELETE FROM s")
        conn.commit()
        start = time.perf_counter(); conn.execute("BEGIN")
        conn.executemany(INSERT, rows); conn.commit()
        results["repeated_batch_inserts"] = (time.perf_counter()-start)*1000
        start = time.perf_counter()
        values = [conn.execute("SELECT v FROM s WHERE id=?", (i,)).fetchone()[0] for i in range(N)]
        results["point_lookups"] = (time.perf_counter()-start)*1000
        if values != [i*1.5 for i in range(N)]: raise AssertionError("SQLite point lookup mismatch")
        start = time.perf_counter()
        selective = [conn.execute("SELECT id,k,v FROM s WHERE k=?", (f"k{i}",)).fetchone() for i in range(490,500)]
        results["small_selective_queries"] = (time.perf_counter()-start)*1000
        if len(selective) != 10 or any(row is None for row in selective): raise AssertionError("SQLite selective query mismatch")
        if conn.execute("SELECT COUNT(*) FROM s").fetchone()[0] != N: raise AssertionError("SQLite row count mismatch")
        return results


def _duckdb_run() -> dict:
    with closing(duckdb.connect()) as conn:
        conn.execute("CREATE TABLE s(id BIGINT PRIMARY KEY,k VARCHAR NOT NULL,v DOUBLE NOT NULL)")
        conn.execute("CREATE INDEX ix_s_k ON s(k)")
        rows = [(i, f"k{i}", i * 1.5) for i in range(N)]
        results = {}
        start = time.perf_counter(); conn.execute("BEGIN TRANSACTION")
        for row in rows: conn.execute(INSERT, row)
        conn.execute("COMMIT"); results["single_row_inserts"] = (time.perf_counter()-start)*1000
        conn.execute("DELETE FROM s")
        start = time.perf_counter(); conn.execute("BEGIN TRANSACTION")
        conn.executemany(INSERT, rows); conn.execute("COMMIT")
        results["repeated_batch_inserts"] = (time.perf_counter()-start)*1000
        start = time.perf_counter()
        values = [conn.execute("SELECT v FROM s WHERE id=?", [i]).fetchone()[0] for i in range(N)]
        results["point_lookups"] = (time.perf_counter()-start)*1000
        if values != [i*1.5 for i in range(N)]: raise AssertionError("DuckDB point lookup mismatch")
        start = time.perf_counter()
        selective = [conn.execute("SELECT id,k,v FROM s WHERE k=?", [f"k{i}"]).fetchone() for i in range(490,500)]
        results["small_selective_queries"] = (time.perf_counter()-start)*1000
        if len(selective) != 10 or any(row is None for row in selective): raise AssertionError("DuckDB selective query mismatch")
        if conn.execute("SELECT COUNT(*) FROM s").fetchone()[0] != N: raise AssertionError("DuckDB row count mismatch")
        return results


def run_boundary(runs: int = RUNS) -> dict:
    timings = {engine: {work: [] for work in ("single_row_inserts", "repeated_batch_inserts", "point_lookups", "small_selective_queries")}
               for engine in ("sqlite", "duckdb")}
    for _ in range(runs):
        for engine, runner in (("sqlite", _sqlite_run), ("duckdb", _duckdb_run)):
            for workload, value in runner().items(): timings[engine][workload].append(value)
    rows=[]; summaries={}
    for workload in timings["sqlite"]:
        summaries[workload]={}
        for engine in ("sqlite","duckdb"):
            samples=timings[engine][workload]; median=statistics.median(samples)
            summaries[workload][engine]={"runs_ms":[round(x,3) for x in samples],"median_ms":round(median,3),"min_ms":round(min(samples),3),"max_ms":round(max(samples),3)}
            rows.append({"workload":workload,"engine":engine,"runs_ms":";".join(f"{x:.3f}" for x in samples),"median_ms":round(median,3),"min_ms":round(min(samples),3),"max_ms":round(max(samples),3),"rows":N})
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open("w",newline="",encoding="utf-8") as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    result={"runs":runs,"rows_per_write_workload":N,"platform":platform.platform(),"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,"duckdb":duckdb.__version__,"summary":summaries}
    (OUT.parent/"boundary-results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_boundary(),indent=2))
