# Module 06b — Polyglot Persistence & the Decision

## 🎯 Learning Goals

In Module 06b, I explored JSON metadata in SQLite, compared a key/value workload using Python `shelve` and SQLite, and considered how database choice depends on application needs. I also prepared a PostgreSQL comparison for the instructor's live server.

My experiments show there is no single winner for every operation. SQLite provided useful constraints and SQL across records, while `shelve` had faster keyed reads in this environment. I also connected to the course PostgreSQL service through pgweb and recorded what happened when the database was stopped. The exact outcome of the PostgreSQL two-writer update and peer-defence notes are still pending.

---

## 🧩 Learning Goal 1 — Store and query JSON metadata

I used a SQLite `STRICT` table with a `json_valid(meta)` constraint to store device metadata. The experiment demonstrated `json_extract`, the `->>` shorthand, and `json_each`. A malformed JSON value was rejected by the constraint.

I also created an expression index on the vendor field. SQLite used that index for a predicate written with the matching `json_extract` expression. The equivalent `->>` predicate scanned the three-row test table. This showed me that equivalent-looking expressions may produce different query plans. Because the table is small, this plan check is evidence about index matching, not a claim about real-world speed.

### Evidence

- [json_bench.py](./json_bench.py)
- [JSON experiment results](./json-experiment-results.md)
- [Actual SQLite query plans](./results/json-query-plans.txt)
- [Saved JSON results](./results/json-results.json)

---

## 🔑 Learning Goal 2 — Compare key/value session storage

I compared writing and reading 50,000 session keys using `shelve` and SQLite over five runs. Values were checked for equivalence. The write measurement included `shelve.sync()` or SQLite `COMMIT`.

| Measurement | `shelve` median | SQLite median |
|---|---:|---:|
| Write and save | 19.051 s | 0.053 s |
| Read | 0.248 s | 2.120 s |
| Write plus read | 19.299 s | 2.172 s |

In this run SQLite wrote and saved the sessions much faster, while `shelve` read keyed values faster. SQLite also supported a `GROUP BY` query across sessions; a simple `shelve` interface would need to iterate through values and group them in Python.

The active `shelve` backend was `dbm.sqlite3`, which uses SQLite internally. The APIs and write patterns were different, so these numbers compare the tested access patterns on this platform rather than independent database engines in general. Other machines may use a different backend.

### Evidence

- [kv_compare.py](./kv_compare.py)
- [Key/value experiment results](./kv-experiment-results.md)
- [Benchmark CSV](./results/kv-benchmark.csv)
- [Saved benchmark details](./results/kv-benchmark.json)

---

## 🌐 Learning Goal 3 — Consider embedded and server databases

SQLite is an embedded database that the application accesses locally. PostgreSQL is a client/server database that clients reach over a network. That can support centralized access and coordination across clients, and it also introduces dependencies such as a reachable host, authentication, and server availability.

I connected through pgweb to the course server's `pod09` database and used its `machine` table for the two-writer update with my group member, Jom, during the lecture. A browser SQL interface made it possible to connect without installing a local database client. I no longer have a record of whether the second update waited, blocked, or committed, so I cannot report that outcome. When the database was stopped, a query failed with `connection refused` while pgweb remained open. This showed the extra availability dependency of a client/server database.

My SQLite concurrency observations provide a comparison: without a busy timeout, a second writer received `database is locked`; with a 5-second timeout, it waited about 0.5 seconds and committed; in WAL mode, a reader was not blocked by an open write transaction.

### Evidence

- [PostgreSQL comparison and live-server observations](./server_comparison.md)
- [SQLite concurrency results](./concurrency-results.md)
- [Screenshot of the stopped-server error](./liveserver-%20test.png)
- [Engine notes](./engine-notes.md)
- [Database theory notes](./theory.md)

### Evidence still to add

- The observed wait, blocking, or commit outcome of the PostgreSQL two-writer update, if it can be recovered from Jom, pgweb history, or class notes.
- Pod and neighbouring-pod findings from the comparison and peer defence.

The procedure and known observations are in [server_comparison.md](./server_comparison.md).

---

## 🧠 Learning Goal 4 — Connect ACID, BASE, and CAP to engine choice

I reviewed ACID transactions and the different meanings of consistency in database constraints and distributed systems. I learned that CAP describes a trade-off during a network partition, rather than a simple choice of any two labels for every database.

I related these ideas to the experiments: SQLite can enforce constraints and handle local transactions, DuckDB is suited to analytical scans, and PostgreSQL provides a server that clients can access over a network. Each choice has trade-offs in performance, query capabilities, operations, and concurrency.

### Evidence

- [ACID, BASE, CAP, and engine fit](./theory.md)
- [Project ticket](./project-ticket.md)

---

## 🧭 Workload engine choices

I would use SQLite as the operational source, with DuckDB over validated Parquet for large recurring reports where freshness can be managed. For session state, I would choose SQLite when writes and relational filtering matter, and consider `shelve` when exact-key reads dominate. This follows the saved write/read measurements, SQLite's cross-session SQL query, and the analytical results from Module 06a.

My current one-engine fallback is SQLite; I will review it during peer defence and record any resulting changes in the [decision record](./decision-record.md).

### Evidence

- [Project ticket](./project-ticket.md)
- [Decision record](./decision-record.md)
- [JSON results](./json-experiment-results.md)
- [Key/value results](./kv-experiment-results.md)

---

## 🛠️ Reproducing my work

Run these commands from the repository root with the configured environment:

```powershell
.venv\Scripts\python.exe Module06b\json_bench.py
.venv\Scripts\python.exe Module06b\kv_compare.py
```

These experiments use Python's standard-library `shelve` and SQLite. Their generated results are saved under [results](./results/README.md).

---

## ✅ Final Take-away

Module 06b helped me compare database choices using both capabilities and measured workloads. Flexible JSON benefits from validation and well-matched indexes. SQLite supports transactional operational data and cross-session queries; DuckDB over Parquet suits large recurring analytical scans when freshness is managed. The live PostgreSQL test also showed that server availability is an additional dependency. The two-writer outcome and peer-defence notes remain to be added.
