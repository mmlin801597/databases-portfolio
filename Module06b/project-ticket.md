# Module06b — Project Ticket

## Title
Choose a suitable database engine for the plant application

## Problem

The plant application needs to store operational sensor data, flexible JSON metadata, and dashboard/session information. The database choice should consider performance, data integrity, flexibility, and concurrent access.

## Evidence from Module06b

### JSON metadata

SQLite successfully stored and validated JSON metadata using a STRICT table and json_valid(meta). The JSON experiment also showed that an expression index on json_extract(meta, '$.vendor') was used by SQLite.

### Key/value session workload

I compared Python shelve with SQLite using 50,000 session keys over five runs.

The median results were:

| Measurement | Shelve | SQLite |
|---|---:|---:|
| Write | 19050.926 ms | 52.811 ms |
| Read | 248.174 ms | 2119.635 ms |
| Total | 19299.100 ms | 2172.446 ms |

The values were validated as equivalent in both implementations.

SQLite had much faster writes and a much lower total time for this workload, while shelve had faster individual reads.

### Concurrent writers and PostgreSQL

During the lecture, I connected to the course PostgreSQL service through pgweb (`pod09`, table `machine`) and tested a two-writer update with my group member, Jom. I no longer have a record of whether the second update waited, blocked, or committed, so I do not claim a specific concurrency outcome. When the database was stopped, pgweb remained open but the query failed with `connection refused`; see [the server comparison](./server_comparison.md) and [screenshot](./liveserver-%20test.png).

In separate SQLite tests, a second writer received `database is locked` without a busy timeout. With a 5-second timeout it waited about 0.5 seconds and committed; in WAL mode a reader was not blocked by an open write transaction. Details are in [concurrency results](./concurrency-results.md).

## Decision

I would use SQLite as the operational source and for vendor metadata. I would use DuckDB over validated Parquet for large recurring reports when freshness can be managed. For session state, I would choose SQLite when writes and relational filtering matter, and consider `shelve` when exact-key reads dominate. These choices follow the saved measurements and the Module 6a analytical results.

## Trade-offs

SQLite has an important limitation: concurrent writes are more restricted than in a server database. If the application grows into a multi-user network service with many concurrent writers, PostgreSQL would become a stronger choice.

The decision should therefore be reviewed if the application requirements change from a local application to a multi-user network service.

## Next Step

Use the peer defence to review the workload choices and single-engine fallback, then record any feedback or changes in `decision-record.md`.
