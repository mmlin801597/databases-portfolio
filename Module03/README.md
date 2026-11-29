# Module 03 — LLM-Assisted SQL & Query Profiling

## 🎯 Learning Goals

This module focuses on complex SQL queries, query-plan analysis, indexing, benchmarking, LLM-assisted SQL, and SQL injection prevention.

### Learning Goal 1 — Build complex DQL queries

I learned how to build complex SQL queries using joins, filtering, grouping, aggregation, subqueries, and window functions.

I also compared different SQL approaches that can produce similar results.

### Evidence

- [Task 1 — LLM Query and Plan](./task1-plan.md)
- [Task 4 — Relational Algebra](./task4-relational-algebra.md)
- [Task 5 — Window Function and Subquery](./task5-window-subquery.md)
- [SQL Notes](./sql-notes.md)

---

### Learning Goal 2 — Read EXPLAIN QUERY PLAN

I learned how to use `EXPLAIN QUERY PLAN` to understand how SQLite executes SQL queries.

I compared `SCAN` and `SEARCH`, checked index usage, and examined primary-key lookups and temporary B-trees.

### Evidence

- [Plan Safari](./plan-safari.md)
- [Task 1 — Plan Output](./task1-plan-output.txt)
- [Profile Notes](./profile-notes.md)
- [Profile Results](./profile-results.txt)

---

### Learning Goal 3 — Benchmark indexes and query performance

I tested how indexes affected query performance instead of assuming that an index would always make a query faster.

The experiments showed that an index can improve a selective query, while another index may have little effect or make a broader query slower.

### Evidence

- [Benchmark Script](./bench.py)
- [Benchmark Results](./benchmark-results.md)
- [Plan Safari](./plan-safari.md)
- [Profile Results](./profile-results.txt)

---

### Learning Goal 4 — Generate and verify SQL with an LLM

I used an LLM to generate a SQL query and then checked the query result and execution plan.

I compared my prediction with the actual SQLite output and used benchmarking to verify the performance instead of automatically trusting the generated query.

### Evidence

- [Task 1 — Plan Verification](./task1-plan.md)
- [Task 1 — Actual Plan Output](./task1-plan-output.txt)
- [Profile Verification](./profile_verify.py)
- [SQL Notes](./sql-notes.md)

---

### Learning Goal 5 — Prevent SQL injection

I learned why directly concatenating user input into SQL can create a SQL injection vulnerability.

I tested the payload:

`' OR '1'='1`

and compared the vulnerable query with the safe version using bound parameters.

### Evidence

- [Injection Notes](./injection-notes.md)
- [Injection Demonstration](./injection_demo.py)
- [SQL Notes](./sql-notes.md)

---

## Reflection 3

My complete Module 03 reflection is available here:

[Reflection 3](../Reflections/ref03.md)

---

## 🔍 Verification

The work in this module was tested using actual SQLite queries and measured execution times.

I did not rely only on expected results. I checked the SQL output, execution plans, benchmark results, and security behaviour.

The main lesson from this module is:

**Do not trust a SQL query just because it gives an answer. Check the result, the execution plan, the performance, and the security.**