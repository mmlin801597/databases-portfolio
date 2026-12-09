# Module 6a Benchmark Results

Generated locally by the scripts in `../` using Python 3.14.9, SQLite 3.53.1, and DuckDB 2.0.0 (environment values are recorded in result JSON). No workbook timing values are copied into these files.

- `conversion-results.json`: source/CSV/history/Parquet counts, aggregate checks, row fingerprint, byte sizes, and five interleaved Snappy-versus-Zstandard dashboard timings.
- `sqlite-vs-duckdb.csv` and `.json`: five interleaved measurements for dashboard and monthly queries across SQLite, DuckDB/Snappy, and DuckDB/Zstandard. Result equality is checked before and during timing; JSON includes environment and speedup ratios.
- `explain-analyze.txt`: actual DuckDB `EXPLAIN ANALYZE` for those exact two DuckDB benchmark queries, plus SQLite `EXPLAIN QUERY PLAN`.
- `boundary-results.csv` and `.json`: five runs for single-row inserts, batch inserts, point lookups, and selective indexed queries, with medians and min/max.
- [Friday team seven-run summary](./friday-team-seven-run.md): supplementary collaborative results transcribed from the Friday run; separate from the locally generated five-run files above.

Recreate the files by running `prepare.py`, `to_parquet.py`, `race.py`, `explain.py`, and `boundary.py` in that order. Timings are machine-specific observations.
