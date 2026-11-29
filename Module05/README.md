# Module 5 — Normalization vs. Denormalization

## 🎯 Learning Goals

This module explores functional dependencies, normalization, denormalization, database anomalies, and the performance trade-offs between normalized and reporting-oriented database designs.

---

### Learning Goal 1: Identify functional dependencies and candidate keys

I analyzed the flat maintenance-job relation and identified the functional dependencies between jobs, machines, sites, technicians, and parts.

The candidate key for the flat job-part relation is **`(job_id, part_no)`** because one job can contain multiple parts.

#### Evidence

- [Normalization notes](./normalization-notes.md)
- [Functional dependencies and candidate key](./normalization-notes.md#round-1-functionl-dependencies)
- [Database setup](./setup.sql)

---

### Learning Goal 2: Explain normalization and database anomalies

I decomposed the original flat relation into a normalized design using **Third Normal Form (3NF)**.

The normalized design separates:

- Job information
- Machine information
- Part information
- Job-part relationships

This reduces repeated data and helps prevent update, insert, and delete anomalies.

#### Evidence

- [Normalization notes](./normalization-notes.md)
- [3NF dependency analysis](./normalization-notes.md#disappearing-arrows-in-3nf)
- [Anomaly exercises](./normalization-notes.md#task-2-break-it)

---

### Learning Goal 3: Build and validate the normalized and reporting schemas

I created the database using a reproducible SQL setup and compared the normalized design with a denormalized reporting design.

The benchmark checks that both approaches produce equivalent query results before comparing their performance.

#### Evidence

- [Setup SQL](./setup.sql)
- [Benchmark script](./benchmark.py)
- [Benchmark results](./benchmark-results.md)
- [Normalization notes](./normalization-notes.md#task-3-built-it)

---

### Learning Goal 4: Measure performance, storage, and write amplification

I measured the performance of the normalized and reporting queries instead of assuming that denormalization would automatically be faster.

The verified benchmark produced the following median results:

| Query | Normalized 3NF | Reporting table |
|---|---:|---:|
| Dashboard query | 126.6697 ms | 149.1518 ms |

In this workload, the normalized query was actually faster than the reporting query.

I also compared storage and update costs. The reporting design requires duplicated information and can require many more rows to be updated when shared information changes.

#### Evidence

- [Benchmark results](./benchmark-results.md)
- [Benchmark script](./benchmark.py)
- [Round 4 — Performance benchmark](./normalization-notes.md#round-4-race-it-performance-benchmark-results)
- [Round 5 — Storage and write amplification](./normalization-notes.md#round-5-price-it-storage--write-amplification-results)

---

### Learning Goal 5: Make an architecture recommendation based on evidence

Based on the measured results, I concluded that the operational data should remain normalized.

A reporting copy can still be useful when a real dashboard workload requires it, but the additional storage, refresh process, and write amplification should be considered.

#### Evidence

- [Architecture decision](./normalization-notes.md#round-6-decide-and-defend--architecture-recommendation)
- [Recommendation](./recommendation.md)
- [Benchmark results](./benchmark-results.md)

---

# 📊 Benchmark Results

The benchmark compared the normalized 3NF query with the denormalized reporting query.

| Measurement | Normalized 3NF | Reporting |
|---|---:|---:|
| Median query time | **126.6697 ms** | **149.1518 ms** |
| Data design | Normalized | Denormalized |
| Main advantage | Less duplicated data | Simpler reporting query |
| Main trade-off | More joins | More duplicated data |

### Result

For this specific dataset and workload, the normalized design performed better in the verified benchmark.

This result shows why database design decisions should be based on **measured workload evidence** instead of assuming that denormalization is always faster.

---

# 🔍 Database Design

## Original flat relation

The original dataset stores information about maintenance jobs, machines, technicians, sites, and parts in one relation.

This creates repeated values when the same machine, site, or part appears in multiple job-part rows.

The functional dependency analysis helped identify which attributes belong to which entity.

### Candidate key

The candidate key for the flat relation is:

```text
(job_id, part_no)
```

This is required because a single maintenance job can contain multiple parts.

---

## Normalized 3NF design

The normalized design separates the data into appropriate relations:

| Table | Purpose |
|---|---|
| `job` | Stores maintenance-job information |
| `machine` | Stores machine information such as site |
| `part` | Stores part information and price |
| `job_part` | Connects jobs with the parts used |

This reduces duplication and helps prevent update, insert, and delete anomalies.

### Evidence

- [Normalization analysis](./normalization-notes.md)
- [Setup SQL](./setup.sql)
- [Normalization benchmark](./benchmark-results.md)

---

# ⚠️ Database Anomalies

The flat design can create three important types of anomalies.

### Update anomaly

If a machine's site is repeated across many rows, changing the site requires updating multiple rows.

If one row is missed, the database can contain conflicting information.

### Insert anomaly

A new machine or part may be difficult to insert without also creating an unnecessary maintenance-job row.

### Delete anomaly

Deleting the last job-part row for a particular machine or part could accidentally remove information that should still exist.

### Evidence

- [Task 2 — Break it](./normalization-notes.md#task-2-break-it)
- [Normalization notes](./normalization-notes.md)

---

# 🧪 Reproducible Benchmark

The benchmark script compares the normalized and reporting designs using the same workload.

The script validates the query results before measuring execution time.

### Run the benchmark

From the repository root:

```powershell
uv run python Module05/benchmark.py
```

### Files

- [Benchmark script](./benchmark.py)
- [Benchmark results](./benchmark-results.md)
- [Database setup](./setup.sql)

---

# 📦 Storage and Write Amplification

Normalization reduces repeated data, while denormalization can make some reporting queries simpler.

However, a denormalized reporting table may require many rows to be updated when a shared fact changes.

In my experiment, changing a site value in the reporting design affected many report rows, while the normalized design stores the machine-site relationship once.

This demonstrates the trade-off between:

**query convenience** ↔ **data duplication and update cost**

### Evidence

- [Round 5 — Storage and write amplification](./normalization-notes.md#round-5-price-it-storage--write-amplification-results)
- [Benchmark results](./benchmark-results.md)

---

# 🏗️ Architecture Recommendation

My recommendation is to keep the operational data in a **normalized design**.

A separate reporting copy can be introduced when there is a real performance requirement for dashboard or analytical queries.

The reporting copy should only be used when its benefits justify:

- additional storage
- data duplication
- refresh complexity
- write amplification
- possible data freshness delays

For workloads that require immediate consistency, querying the normalized tables remains the safer option.

### Recommendation

[Read the full recommendation](./recommendation.md)

---

# 📚 Module Files and Evidence

| File | Purpose |
|---|---|
| [README.md](./README.md) | Module overview and evidence |
| [normalization-notes.md](./normalization-notes.md) | Functional dependencies, normalization, anomalies, benchmark discussion, and architecture decision |
| [setup.sql](./setup.sql) | Reproducible database setup |
| [benchmark.py](./benchmark.py) | Performance benchmark |
| [benchmark-results.md](./benchmark-results.md) | Verified benchmark results |
| [recommendation.md](./recommendation.md) | Architecture recommendation |
| [curiosities.md](./curiosities.md) | Additional observations and exploration |
| [normalize.db](./normalize.db) | Local SQLite database used for the module |

---

# 📝 Reflection 5

[Read Reflection 5](../Reflections/ref05.md)

My reflection describes what I learned about normalization, database anomalies, performance measurement, and making an architecture decision based on evidence.

---

# 💡 What I Learned

Module 5 helped me understand that database design is not only about making a query work.

I learned how to:

- identify functional dependencies
- find candidate keys
- normalize a relation into 3NF
- identify update, insert, and delete anomalies
- build normalized and reporting schemas
- compare query performance using real measurements
- compare storage and write costs
- make an architecture decision based on evidence

The most important lesson from this module is:

> **Do not assume that denormalization is faster. Measure the actual workload and consider the cost of duplicated data.**

---

# 🎯 Final Take-away

Normalization provides a strong structure for maintaining consistent operational data, while denormalization can be useful for specific reporting workloads.

My experiments showed that the normalized design performed better for the tested workload, so I would keep the operational database normalized and introduce a reporting copy only when there is a clear requirement for it.

This module taught me to make database architecture decisions using **evidence, measurements, and workload requirements**, rather than assumptions.