# Module 6b Key-Value Experiment Results

## Four primary timings

The same 50,000 `(session key, value)` pairs were written and then read once in key order, with five independent runs. The reported write time includes `shelve.sync()` or SQLite `COMMIT`.

| Measurement | Median | Min–max across runs |
|---|---:|---:|
| `shelve` write/set | **19.051 s** | 18.156–21.102 s |
| `shelve` read/get | **0.248 s** | 0.244–0.260 s |
| SQLite write/set | **0.053 s** | 0.052–0.072 s |
| SQLite read/get | **2.120 s** | 2.068–2.263 s |

Median write-plus-read totals were 19.299 s for `shelve` and 2.172 s for SQLite in this run. The implementation follows the course access patterns: one `shelve` assignment per key and one SQLite `executemany` batch followed by a single commit; reads perform one keyed lookup per session in both systems. The write APIs/transaction costs are therefore not identical, and the timings should be interpreted with that method visible. `shelve` won the repeated keyed-read portion here; SQLite had the much faster write and total in this backend/configuration.

## Backend, platform, and storage

The run used Windows 11, Python 3.14.9, SQLite 3.53.1, and the active `shelve` backend `dbm.sqlite3`. In this environment, `shelve` therefore used Python's SQLite-backed DBM implementation; this is an API/access-pattern comparison, not a comparison against an unrelated storage engine. Observed footprints were 4,083,712 bytes for the shelve store and 3,321,856 bytes for the direct SQLite table. Python's default DBM backend can vary by platform and build (for example, GNU dbm, NDBM, the standard-library dumb backend, or `dbm.sqlite3`); implementation, filesystem, caching, and transaction behavior can substantially change the result. These machine-specific numbers are not a universal ranking.

## Cross-session capability

SQLite returned the number of sessions for each city filter using `GROUP BY` over the stored values (12,500 per filter in this dataset). A simple `shelve` API has no SQL query language; answering this requires iterating values and grouping them in Python. A key/value store remains a sensible choice when access is genuinely by key and that cross-record query is not needed.

All samples, medians, ranges, backend and environment are in `results/kv-benchmark.csv` and `.json`. Run `python Module06b/kv_compare.py` to reproduce the five 50,000-session runs.
