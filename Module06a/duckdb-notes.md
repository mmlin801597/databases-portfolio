# Module 6a — DuckDB Notes

## Source provenance and validation

`Module05/normalize.db` was absent at implementation time. `prepare.py` rebuilt it from the checked-in `Module05/setup.sql`; this is the Module 5 reproducible dataset, not a recovered copy of a prior local database. The rebuild is atomic and only occurs when the path is absent. It refuses to overwrite an existing database and validates its schema and aggregates before use.

The rebuilt source file is 40,488,960 bytes. The source is `report_jobpart(job_id, machine_id, site, technician, part_no, part_price, done_on)`: 200,000 rows, 50 machines, 2 sites, 7 technicians, 10 parts, dates 2026-01-01 through 2026-03-31, and `SUM(part_price)=2,100,000.00`. The checked-in Module 5 setup contains U+FFFD (a replacement character) in one site label. The generated analytical copies preserve that source value rather than silently changing the dataset.

## Build and conversion evidence

`prepare.py` exported the original 200,000 rows to a 10,805,002-byte CSV and crossed them with quarter offsets 0 through 9. Each shift is 91 days; the history contains 2,000,000 rows, spans 2026-01-01 through 2028-06-27, and totals 21,000,000.00 in part prices. `history.db` is 112,685,056 bytes.

`to_parquet.py` reads the original CSV—not the already-expanded history—and applies the same ten shifts. History SQLite, Snappy Parquet, and Zstandard Parquet all contain 2,000,000 rows and the same total/date bounds. A streaming row-by-row SHA-256 fingerprint also matched: `20867b5a2a3295d86d974378dd892d14c98b45ecccfef30c696ca28b42ee59e4`.

Snappy Parquet is 2,325,330 bytes; Zstandard is 1,384,158 bytes, about 40.5% smaller. In the conversion script's five interleaved dashboard runs, Snappy's median was 16.372 ms and Zstandard's was 15.999 ms. The medians are close in this short local run, so it does not establish a meaningful warm-query difference. Exact output is in `benchmark-results/conversion-results.json`.

## SQLite versus DuckDB race

On Windows 11, Python 3.14.9, SQLite 3.53.1, and DuckDB 2.0.0, `race.py` warmed all three variants, verified equivalent query results, and ran five interleaved measurements per query and storage format.

| Workload | SQLite median (range) | DuckDB Snappy median (range) | DuckDB Zstandard median (range) | Result rows |
|---|---:|---:|---:|---:|
| Dashboard | 1,667.573 ms (1,647.697–1,698.363) | 15.123 ms (12.262–18.431) | 15.757 ms (13.485–20.472) | 350 |
| Monthly | 1,880.928 ms (1,845.594–1,901.873) | 37.371 ms (33.502–47.808) | 37.398 ms (31.355–38.415) | 1,500 |

Snappy DuckDB was 110.271× faster for the dashboard and 50.331× for monthly aggregation by the median ratio in this run. This is one generated workload and one workstation, not a production guarantee.

## Actual plan observations

`benchmark-results/explain-analyze.txt` contains `EXPLAIN ANALYZE` for the exact dashboard and monthly DuckDB queries used in `race.py`. For the dashboard, DuckDB's `READ_PARQUET` scan read 2,000,000 rows across all 17 row groups, projecting only `machine_id`, `site`, `technician`, and `part_price`; the `HASH_GROUP_BY` produced 350 rows. The monthly scan projected `done_on`, `machine_id`, and `part_price`; its hash aggregation produced 1,500 rows before ordering. SQLite's plans were full `SCAN report_history` operations with a temporary B-tree for grouping. The plan confirms column projection, but no row groups were skipped in this unsorted file. Operator timings can overlap under parallel execution and should not be added as though they were serial wall time.

The single-run DuckDB `EXPLAIN ANALYZE` summaries reported 25.4 ms for the dashboard and 41.5 ms for monthly, compared with five-run warm Snappy medians of 15.123 ms and 37.371 ms in `race.py`. These are not contradictory: the explain call profiles one execution and adds instrumentation, while the benchmark reports warm interleaved medians. The scan and hash aggregation explain what work is performed; use the race for the comparative timing.

## Where DuckDB was the wrong engine

`boundary.py` tested 1,000 inserts in one committed transaction, 1,000 `executemany` inserts, 1,000 point reads, and ten indexed selective reads per run, for five runs. Median SQLite/DuckDB times were:

| Workload | SQLite median | DuckDB median | DuckDB/SQLite |
|---|---:|---:|---:|
| Single-row statements | 1.335 ms | 588.048 ms | 440× |
| Batch `executemany` | 0.742 ms | 563.906 ms | 760× |
| Point lookups | 1.312 ms | 517.427 ms | 394× |
| Ten selective indexed reads | 0.041 ms | 5.798 ms | 141× |

These are in-memory microbenchmarks with setup excluded; they isolate statement/API overhead and do not measure durable disk commits or concurrent writers. They show why SQLite is the better fit for this small OLTP-shaped access pattern on this machine. Full samples and ranges are in `benchmark-results/boundary-results.csv` and `.json`.


