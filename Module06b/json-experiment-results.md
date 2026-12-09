# Module 6b JSON Experiment Results

## Dataset and validation

`json_bench.py` created a SQLite `STRICT` `device` table with `CHECK(json_valid(meta))` and inserted the three course devices. `json_extract` returned Siemens, Fanuc, and Arburg; `meta ->> '$.firmware'` returned 4.2, 3.9, and 8.1; `json_each` expanded the `cnc-01` metadata into `calibrated`, `firmware`, and `vendor` rows. A malformed JSON value was rejected by the check constraint.

The two vendor predicates use the same `$.vendor` path and the same value (`Fanuc`). Both returned `cnc-02`.

## Actual query plans (SQLite 3.53.1)

- `json_extract(meta, '$.vendor') = ?`: `SEARCH device USING INDEX ix_device_vendor (<expr>=?)`, then a temporary B-tree for the explicit name ordering.
- `meta ->> '$.vendor' = ?`: `SCAN device`, then a temporary B-tree for ordering.

The expression index matches the `json_extract` expression. The `->>` shorthand is semantically equivalent for this scalar path and value but is a different expression tree, so this SQLite version did not match it to the index. The plan was observed with the configured SQLite version rather than assumed. The three-row test table is intentionally small; the result demonstrates expression matching, not a performance claim.

Raw output and plans are in `results/json-results.json` and `results/json-query-plans.txt`. Re-run with `python Module06b/json_bench.py`.
