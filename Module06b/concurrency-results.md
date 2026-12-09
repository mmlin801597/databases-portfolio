# Module 06b — SQLite Concurrency Results

## Two writers on one SQLite file

- With no busy timeout, the second writer failed with `database is locked` while the first writer held a write transaction.
- With a 5-second busy timeout, the second writer waited about 0.5 seconds and then committed after the lock was released.
- In WAL mode, a reader was not blocked by an open write transaction.

These observations show that SQLite can wait for a competing writer when configured with a busy timeout, while WAL allows readers to continue during a write transaction. They describe the tested setup; they are not a guarantee about every workload or configuration.
