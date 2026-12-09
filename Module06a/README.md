# Module 06a — The Analytical Engine

## 🎯 Learning Goals

In Module 06a, I built a larger analytical copy of the Module 5 report data and compared SQLite with DuckDB over Parquet. I also measured Parquet compression and tested workloads where a small transactional database is a better fit.

The main lesson was that the best database depends on the work being done. Analytical scans and aggregations benefited from DuckDB and Parquet in my measurements, while small inserts and indexed lookups were much faster in SQLite.

---

## 🗄️ Learning Goal 1 — Build a reproducible analytical dataset

I used the Module 5 setup to prepare a source dataset, exported the original report rows, and expanded them across ten 91-day shifts. The resulting history contains two million rows and spans 2026-01-01 to 2028-06-27.

The preparation script checks the source schema and aggregates and does not overwrite an existing Module 5 database. The source setup file contained a replacement character in one site label; I preserved that source value in the generated data instead of silently changing it.

### Evidence

- [prepare.py](./prepare.py)
- [Module 5 setup](../Module05/setup.sql)
- [DuckDB notes and source provenance](./duckdb-notes.md)
- [Conversion results with source and generated file sizes](./benchmark-results/conversion-results.json)

The generated database, CSV, and Parquet files are local artifacts and are intentionally not committed. The scripts and saved conversion results document how they can be recreated and validated.

---

## 📦 Learning Goal 2 — Convert the history to Parquet

I exported the two-million-row history to Snappy and Zstandard Parquet. I checked the row count, date bounds, total part price, and a streaming SHA-256 fingerprint across the converted rows.

The two Parquet files contained the same data. Zstandard used **1,384,158 bytes**, compared with **2,325,330 bytes** for Snappy, about 40.5% less space. In the short conversion benchmark, their dashboard medians were close: 15.999 ms for Zstandard and 16.372 ms for Snappy. That run does not show a meaningful query-speed difference.

### Evidence

- [to_parquet.py](./to_parquet.py)
- [DuckDB notes: conversion checks](./duckdb-notes.md#build-and-conversion-evidence)
- [Benchmark outputs](./benchmark-results/README.md)

---

## 🏁 Learning Goal 3 — Compare SQLite and DuckDB for analytics

I ran the same dashboard and monthly aggregation workloads against SQLite and DuckDB reading the Parquet files. The benchmark warmed the engines, interleaved five runs, checked result equality, and recorded medians and ranges.

| Workload | SQLite median | DuckDB with Snappy median | Result rows |
|---|---:|---:|---:|
| Dashboard | 1,667.573 ms | 15.123 ms | 350 |
| Monthly aggregation | 1,880.928 ms | 37.371 ms | 1,500 |

For this generated two-million-row workload, DuckDB with Snappy was about 110 times faster on the dashboard and 50 times faster on the monthly query by median. Both engines returned equivalent results. These are measurements from one machine and one workload, not a general performance guarantee.

The table above summarizes my local five-run measurements. A separate final seven-run comparison completed with my project partner is recorded in [the Friday team benchmark summary](./benchmark-results/friday-team-seven-run.md); its results are kept distinct from the local runs.

### Evidence

- [queries.py](./queries.py)
- [race.py](./race.py)
- [SQLite and DuckDB benchmark results](./benchmark-results/sqlite-vs-duckdb.csv)
- [Detailed observations and ranges](./duckdb-notes.md#sqlite-versus-duckdb-race)

---

## 🔍 Learning Goal 4 — Read query plans

I saved the actual DuckDB `EXPLAIN ANALYZE` output for the benchmark queries and SQLite query plans. DuckDB scanned the Parquet file and projected only the columns needed by each query, then used hash aggregation. The unsorted data was read across all 17 row groups, so this run did not show row-group pruning. SQLite scanned the history table and used a temporary B-tree for grouping.

The explain timings differ from the warm benchmark medians because `EXPLAIN ANALYZE` profiles a single execution and adds instrumentation. I use the repeated race results for the comparison and the plans to understand the work performed.

### Evidence

- [explain.py](./explain.py)
- [EXPLAIN ANALYZE output](./benchmark-results/explain-analyze.txt)
- [Plan observations](./duckdb-notes.md#actual-plan-observations)

---

## ⚖️ Learning Goal 5 — Find the workload boundary

I also tested 1,000 inserts, batch inserts, point lookups, and selective indexed reads. In these in-memory measurements, SQLite's medians were much lower than DuckDB's for all four operations. For example, ten selective indexed reads took a median of 0.041 ms in SQLite and 5.798 ms in DuckDB.

This helped me see why an analytical engine is not automatically the right choice for every database task. These microbenchmarks exclude setup and do not measure durable disk commits or concurrent writers.

### Evidence

- [boundary.py](./boundary.py)
- [Boundary benchmark results](./benchmark-results/boundary-results.csv)
- [Boundary analysis](./duckdb-notes.md#where-duckdb-was-the-wrong-engine)

---

## 🧭 My engineering decision

For this workload, I would keep transactional job and sensor writes in SQLite and use DuckDB over Parquet for the two-year analytical reports. I would refresh the analytical copy from a consistent SQLite snapshot, validate it, and display an `as_of` timestamp so readers can see how current it is. If a refresh fails, the last validated copy should remain available and visibly dated.

The acceptable staleness window and the refresh owner still need to be agreed with the pod or stakeholder. My local measurements alone do not set a production service target.

### Evidence

- [Decision memo](./decision.md)
- [DuckDB notes](./duckdb-notes.md)

---

## 🛠️ Reproducing my work

Run these commands from the repository root with the configured environment:

```powershell
.venv\Scripts\python.exe Module06a\prepare.py
.venv\Scripts\python.exe Module06a\to_parquet.py
.venv\Scripts\python.exe Module06a\race.py
.venv\Scripts\python.exe Module06a\explain.py
.venv\Scripts\python.exe Module06a\boundary.py
```

DuckDB is already included in the repository environment. The scripts save machine-specific results under [benchmark-results](./benchmark-results/README.md).

---

## ✅ Final Take-away

Module 06a showed me how storage layout and workload shape affect database performance. For my measured analytical queries, DuckDB reading Parquet was substantially faster than SQLite. For small transactional operations and indexed lookups, SQLite was the better fit. I would choose engines by testing the real workload and validating that both systems return the same results.
