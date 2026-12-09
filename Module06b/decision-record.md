# Engine Decision Record — Kortmann

This is my workload-based engineering recommendation from the measurements and observations recorded in this module. The peer-defence notes are still pending.

| Workload | Engine | Why | Evidence | Cost accepted | If the copy is stale |
|---|---|---|---|---|---|
| Sensor/job ingest every 30 s; a crash must not lose rows | SQLite | Embedded transactional source of truth with constraints; no analytics copy in the write path | Module 4 constraint/UPSERT evidence; Module 6a boundary insert measurements | Single-writer coordination and local-file backup responsibilities | Not a copy workload; protect the source with backups and verify commits |
| Month-end report over two years | DuckDB over Parquet | Columnar scan/aggregation measured faster on this two-million-row report | `Module06a/benchmark-results/sqlite-vs-duckdb.csv`; saved `EXPLAIN ANALYZE` | Extra generated storage and refresh/validation process | Report carries an as-of timestamp; show staleness and retain the last validated snapshot |
| Vendor metadata that gains fields | SQLite JSON | `json_valid`, `STRICT`, and path index keep flexible metadata with relational constraints | `results/json-query-plans.txt`; invalid JSON rejected; equivalent vendor results | JSON paths need documentation; expression-index syntax must match queries | Metadata is local source data; no analytical-copy staleness introduced |
| Dashboard session state | SQLite when writes and relational filtering matter; consider `shelve` when exact-key reads dominate | SQLite's median write-plus-read total was 2.172 s versus 19.299 s for `shelve`; `shelve` reads alone were faster. SQLite also supports SQL across sessions. | `results/kv-benchmark.csv` and `.json`; [key/value results](./kv-experiment-results.md) | SQLite keyed reads were slower in this run; `shelve` backend behavior varies by platform | No analytical copy is required; the application still needs a session expiry/recreation policy |
| Concurrent network users | PostgreSQL when shared network access is required | A server provides a central endpoint for clients; the course pgweb session demonstrated that clients depend on server availability. The two-writer outcome was not recorded. | [Live server comparison](./server_comparison.md); [stopped-server screenshot](./liveserver-%20test.png) | Network/service operations, authentication, and server availability | Clients cannot query while the server is unreachable; the observed error was `connection refused` |

## If Kortmann could run only one engine, which would it be — and what would break first?

**If constrained to one engine, my current recommendation is SQLite** because the plant's 30-second operational writes and crash durability are the irreducible source-of-truth workload; analytical copies can be rebuilt from it. Month-end reporting latency would be the first trade-off as history grows, based on the two-million-row scan measurements. I will review this recommendation after peer defence.

## Personal perspective

Module 6b showed me that flexible JSON still needs deliberate rules: my `json_valid` check rejected malformed data, and the query plan used the vendor expression index only when the query matched its `json_extract` expression. In the 50,000-session benchmark, SQLite had the faster write and write-plus-read totals, while `shelve` had faster keyed reads. Because this run's `shelve` backend was `dbm.sqlite3`, I treat the result as evidence about these tested access patterns, not a universal ranking; SQLite's `GROUP BY` also answered a question across sessions directly. I connected to PostgreSQL through pgweb and tested a two-writer update with Jom, but I did not keep the outcome. When the server was stopped, the query failed with `connection refused`, which made the server-availability dependency concrete. These experiments taught me to match the engine to the workload, include operational costs, and be clear about what my evidence does and does not show.

## Peer defence — not yet recorded

- Peer defence not yet recorded: add the neighbouring pod's challenge and your pod's response after the discussion.
- Peer defence not yet recorded: note which decision row changed, if any, and why.
