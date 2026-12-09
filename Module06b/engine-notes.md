# Module 06b — Engine Notes

## Technical findings

- SQLite stores the vendor metadata in a `STRICT` table with a `json_valid(meta)` check. The saved query plans show that the expression index is used for the matching `json_extract` predicate, while the equivalent `->>` predicate scans the three-row test table. See [JSON experiment results](./json-experiment-results.md) and [saved query plans](./results/json-query-plans.txt).
- The key/value benchmark compares 50,000 session keys over five runs. In this environment `shelve` uses the `dbm.sqlite3` backend; SQLite had a lower median write-plus-read time, while `shelve` reads were faster. See [key/value experiment results](./kv-experiment-results.md).

## Concurrency and server evidence

- **Two writers on one SQLite file:** without a busy timeout the second writer fails with `database is locked`; with a 5 s timeout it waits about 0.5 s and then commits; in WAL mode a reader is not blocked by an open write transaction. See [local concurrency results](./concurrency-results.md).
- **Course PostgreSQL server:** I connected through pgweb to database `pod09`, table `machine`, and tested the two-writer `UPDATE` with my group member, Jom, during the lecture. I no longer have a record of the two-writer outcome. When the database was stopped, the query failed with `connection refused` while pgweb remained open. The [uploaded screenshot](./liveserver-%20test.png) shows the refused connection; the full comparison is in [my local server comparison](./server_comparison.md).
- **Decision:** my engine choice per workload is recorded in [decision-record.md](./decision-record.md).
