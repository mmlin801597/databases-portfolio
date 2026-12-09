# Friday Team Benchmark — Seven-Run Comparison

This is my local portfolio summary of the final seven-run interleaved comparison completed with my project partner on Friday. It is separate from the locally generated five-run results in `sqlite-vs-duckdb.csv` and `boundary-results.csv`. The figures below are transcribed from the results we reviewed together; raw seven-run files are not included in this local folder.

## SQLite versus DuckDB over Parquet

Both engines returned equivalent results from the same two-million-row dataset.

| Workload | SQLite median | DuckDB median | DuckDB speedup |
|---|---:|---:|---:|
| Dashboard | 2,343.552 ms | 43.281 ms | 54.147× |
| Monthly aggregation | 2,769.866 ms | 39.437 ms | 70.235× |

The recorded DuckDB plans scanned 2,000,000 rows through `READ_PARQUET`, then used `HASH_GROUP_BY` to produce 350 dashboard groups or 1,500 month-machine groups.

## Transactional boundary experiment

The seven-run, 1,000-row boundary medians were:

| Operation | SQLite median | DuckDB median |
|---|---:|---:|
| Single-row inserts | 1.339 ms | 4,396.705 ms |
| Repeated/batched inserts | 0.704 ms | 4,117.495 ms |
| Point lookups | 1.838 ms | 1,688.830 ms |
| Selective query | 0.025 ms | 3.475 ms |

## Parquet format comparison

Snappy Parquet was 2,323,412 bytes; Zstandard Parquet was 1,367,276 bytes, 41.15% smaller. The interleaved dashboard medians were 24.772 ms for Snappy and 22.928 ms for Zstandard, with overlapping ranges. This run supports a storage reduction, but not a reliable speed claim for the timing difference.
