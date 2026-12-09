# ACID, BASE, CAP, and Engine Fit

## ACID

- **Atomicity:** a transaction's changes commit together or roll back together.
- **Consistency:** a committed transaction preserves the database's declared invariants, such as keys, checks, and foreign keys. The database cannot enforce business rules that were never encoded.
- **Isolation:** concurrent transactions are protected from one another according to the engine's isolation rules.
- **Durability:** after a successful commit, changes survive the failures covered by the engine and storage configuration.

The Module 6b SQLite checks show constraints and transactional writes in one local process. They do not measure PostgreSQL's concurrent-client behavior; that remains a live-server exercise.

## BASE and consistency

BASE is commonly expanded as **Basically Available, Soft state, Eventual consistency**. It describes a family of distributed design trade-offs, not a property every NoSQL product must have. Eventual consistency means replicas may temporarily disagree but are expected to converge if updates stop and propagation succeeds. Stronger consistency can also be offered by distributed stores, often with different availability or latency costs.

Consistency has several meanings. In ACID, it refers to valid state transitions under database constraints. In distributed systems, it often refers to what reads may observe relative to writes, such as linearizability or eventual consistency. State which meaning is intended.

## CAP theorem

CAP is not a menu where an architect freely picks any two labels for every situation. It describes a distributed system during a network partition: the system cannot guarantee both a linearizable response to every request and a successful response from every non-failing node. A design may reject or delay some operations to preserve consistency (a CP response under partition), or continue responding with potentially stale/conflicting data (an AP response under partition). Partition tolerance matters because a network partition is a failure the system must handle; outside a partition, the trade-off may look different. The theorem does not say that a standalone database is automatically more correct, nor does it replace an explicit consistency and availability requirement.

## Embedded and server engines in these experiments

SQLite is an embedded relational database: the application loads a library and reads/writes a local file. It has no separate database service to discover or keep reachable. Its workload here is transactional session and device data, with SQL constraints and cross-row queries.

DuckDB is also embedded, but is designed for analytical scans and vectorized aggregation. The Module 6a run measured its Parquet dashboard and monthly workloads against the same two-million-row SQLite table. Parquet stores column chunks, allowing a scan to read only projected columns; the saved `EXPLAIN ANALYZE` shows the actual scan and aggregate operators for those queries.

PostgreSQL is a client/server database. Network access enables multiple clients and centralized authentication/transaction coordination, but introduces host, port, credentials, routing, TLS, and server-availability dependencies. In the course session I connected through pgweb to `pod09` and tested a two-writer update with a group member. The exact two-writer outcome was not recorded. When the database was stopped, a query failed with `connection refused` while pgweb remained open. See [server_comparison.md](./server_comparison.md) and its linked screenshot.

## JSON and key/value are still design choices

The JSON experiment uses a `STRICT` SQLite table, a `json_valid` check, documented JSON paths, and an expression index for the vendor path. This is a schema: it permits flexible document fields while enforcing a boundary. It gives up some column-level typing and simple relational joins for those fields. SQLite's measured plan confirms that expression spelling matters: the indexed `json_extract` predicate used the index in this run, while the equivalent `->>` expression scanned the three-row table.

The key/value experiment uses `shelve` for direct key access and SQLite for the same keys and values. Key/value storage suits a simple get/set workload; relational SQL adds filters, grouping, joins, and constraints across records. The local timings and `shelve` backend are platform-specific, so use them as evidence for this run rather than a universal ranking.
