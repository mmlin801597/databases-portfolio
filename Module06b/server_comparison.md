# PostgreSQL Server Comparison

I connected to the course PostgreSQL service through pgweb using database `pod09` and table `machine`. This file records the live-server observations and keeps the SQL procedure for reference. No credentials are stored here.

## Course sample SQL (reference)

The following is the course workbook's sample setup for a comparable table and query. In my live session I used the existing `machine` table in `pod09`; the actual update is recorded below.

Run in a disposable course schema or use a unique table name agreed with the instructor:

```sql
CREATE TABLE module6_demo_device (
    device_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    vendor TEXT NOT NULL,
    firmware TEXT NOT NULL
);

INSERT INTO module6_demo_device(device_id, name, vendor, firmware) VALUES
    (1, 'cnc-01', 'Siemens', '4.2'),
    (2, 'cnc-02', 'Fanuc', '3.9'),
    (3, 'molder-07', 'Arburg', '8.1');

SELECT vendor, COUNT(*) AS device_count
FROM module6_demo_device
GROUP BY vendor
ORDER BY vendor;
```

If repeating the exercise with this sample, record the output and whether the SQL needed any changes. Clean up only a table you created, if permitted:

```sql
DROP TABLE module6_demo_device;
```

## Two-writer check

Use two browser tabs or two clients. In client A, begin a transaction and update one row without committing. In client B, update that same row and note whether it waits, errors, or proceeds. Commit A, then observe B. Repeat with two writers updating different rows if the instructor permits. Do not assume the outcome; PostgreSQL's isolation level, locks, client timeout, and exact statements matter.

```sql
BEGIN;
UPDATE module6_demo_device SET firmware = '4.3' WHERE device_id = 1;
-- Pause here in client A; in client B, update device_id=1 and observe.
COMMIT;
```

## Actual PostgreSQL observations

- **Easier:** pgweb provided browser access to the shared course database without requiring a local PostgreSQL client installation.
- **Two-writer test:** During the lecture section, I tested the update `UPDATE machine SET parts_produced = parts_produced + 1 WHERE machine_id = 1` with my group member, Jom. I no longer have a record of whether the second update waited, blocked, or committed after the first transaction, so I cannot report that specific outcome.
- **Harder:** unlike opening a local SQLite file, querying PostgreSQL required pgweb to reach the remote database service and depended on its availability.
- **Failure observed:** with pgweb still open after the database was stopped, the query failed with `dial tcp 127.0.0.1:5432: connect: connection refused`. The [screenshot](./liveserver-%20test.png) captures this error.

## SQLite concurrency comparison

Separate SQLite concurrency observations are recorded in [concurrency-results.md](./concurrency-results.md), including the lock error without a busy timeout, a wait with a 5-second timeout, and reader behavior in WAL mode.
