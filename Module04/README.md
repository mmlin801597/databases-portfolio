# Module 4 — Data Integrity, Constraints & Edge Triggers

## 🎯 Learning Goals

This module focuses on database integrity, constraints, generated columns, triggers, UPSERT, and access control. I learned how database rules can prevent invalid data and how the database can automatically react to changes.

### Learning Goal 1: Enforce data integrity with constraints

I created and tested database constraints including `NOT NULL`, `UNIQUE`, `CHECK`, `PRIMARY KEY`, `FOREIGN KEY`, and `STRICT` typing.

I tested invalid values and verified that the database rejected them instead of accepting incorrect data.

- [Task 1: Constraint checks](./task1-evidence.md) — Tested CHECK, STRICT typing, foreign-key enforcement, and UNIQUE constraints.
- [Task 1 verification](./verify_constraints.py) — Python verification of the database constraints.
- [Schema setup](./setup.sql) — Defines the constrained tables.

#### Evidence

![Task 1 — Constraint evidence](./task1-evidence.png)

---

### Learning Goal 2: Use generated columns

The `reading` table contains a generated `energy_j` column. The database calculates this value from the reading value and the measurement interval.

This showed me how a database can calculate derived values automatically instead of requiring the application to calculate and store them separately.

- [Task 1 evidence](./task1-evidence.md)
- [Schema setup](./setup.sql)

#### Evidence

The generated value is included in the Task 1 evidence above.

---

### Learning Goal 3: Use triggers for alarms and auditing

I created triggers to automatically react to changes in the database.

The vibration trigger creates an alarm when the vibration value is above the defined threshold. I also created an audit trigger that records changes to readings.

I then benchmarked the ingestion process with and without triggers.

| Configuration | Median time |
|---|---:|
| Without trigger | 19.97 ms |
| With trigger | 38.56 ms |
| Additional time | 18.59 ms |
| Relative increase | about 93% |

The benchmark showed that triggers are useful for automatic database actions, but they also introduce additional processing time.

- [Task 3 evidence](./task3-evidence.md)
- [Trigger definitions](./triggers.sql)
- [Trigger benchmark](./benchmark_triggers.py)

#### Evidence

![Task 3 — Trigger evidence](./task3-triggers.png)

---

### Learning Goal 4: Use UPSERT for safe edge ingestion

I used Python to load readings from a CSV file into SQLite.

The ingestion script uses:

`ON CONFLICT(sensor_id, ts) DO UPDATE`

This means that if the same reading is received again, the existing row is updated instead of creating a duplicate.

This makes the ingestion process **idempotent** and safe to repeat.

- [Task 2 evidence](./task2-evidence.md)
- [Python ingestion script](./ingest.py)
- [Input readings CSV](./readings.csv)
- [Schema setup](./setup.sql)

#### Evidence

![Task 2 — UPSERT evidence](./task2-evidence.png)

---

### Learning Goal 5: Apply access control in an embedded database

SQLite does not provide server-side users and `GRANT` statements in the same way as a client/server database.

For this task, I tested a read-only database connection.

A SELECT query worked successfully, while an attempt to modify the database failed with:

`attempt to write a readonly database`

This demonstrated how access can be restricted for a local SQLite application.

- [Task 4 evidence](./task4-evidence.md)
- [Access check](./access_check.py)

---

# 🧪 Task 1 — Constraint Testing

I tested different types of constraints against the `edge.db` database.

The tests included:

- CHECK constraint
- STRICT typing
- FOREIGN KEY constraint
- UNIQUE constraint
- Generated column

The database rejected invalid values and accepted valid data.

### Task Evidence

[Open Task 1 evidence](./task1-evidence.md)

![Task 1 screenshot](./task1-evidence.png)

---

# 🔄 Task 2 — Idempotent Edge Ingestion with UPSERT

I loaded sensor readings from `readings.csv` using the Python ingestion script.

The important part of the SQL uses `ON CONFLICT` to prevent duplicate readings.

I ran the ingestion process again to verify that the same readings were not inserted as duplicates.

### Task Evidence

[Open Task 2 evidence](./task2-evidence.md)

![Task 2 screenshot](./task2-evidence.png)

### Main files

- [ingest.py](./ingest.py)
- [readings.csv](./readings.csv)
- [setup.sql](./setup.sql)

---

# 🚨 Task 3 — Triggers, Alarms and Audit

I created triggers for two purposes:

1. Creating an alarm when vibration becomes too high.
2. Recording changes in an audit table.

I also measured the performance difference between inserting data with and without triggers.

The benchmark showed that the trigger version took longer, which demonstrates that automatic database logic has a performance cost.

### Task Evidence

[Open Task 3 evidence](./task3-evidence.md)

![Task 3 trigger screenshot](./task3-triggers.png)

### Main files

- [triggers.sql](./triggers.sql)
- [benchmark_triggers.py](./benchmark_triggers.py)
- [Task 3 evidence](./task3-evidence.md)

---

# 🔐 Task 4 — Access Control

For Task 4, I tested read-only access using SQLite.

The read-only connection was able to perform SELECT operations but could not modify the database.

The write attempt returned:

`attempt to write a readonly database`

This helped me understand the difference between access control in an embedded database and the role-based access control normally available in a server database.

### Task Evidence

[Open Task 4 evidence](./task4-evidence.md)

### Main file

- [access_check.py](./access_check.py)

---

# 👻 Task 5 — BEFORE Trigger Experiment

I changed the alarm trigger from `AFTER INSERT` to `BEFORE INSERT` and tested it with a vibration value of **3.5 mm/s**.

The trigger successfully created an alarm with the reason:

`vibration over 2.0 mm/s`

After the experiment, I restored the original trigger.

### Task Evidence

[Open Task 5 evidence](./task5-evidence.md)

![Task 5 screenshot](./task5-evidence.png)

### SQL used

[Open Task 5 SQL](./task5.sql)

---

# 📸 Evidence Screenshots

All screenshot evidence for Module04 is stored in this folder.

| Task | Evidence |
|---|---|
| Task 1 | [task1-evidence.png](./task1-evidence.png) |
| Task 2 | [task2-evidence.png](./task2-evidence.png) |
| Task 3 | [task3-triggers.png](./task3-triggers.png) |
| Task 4 | Evidence is documented in [task4-evidence.md](./task4-evidence.md) |
| Task 5 | [task5-evidence.png](./task5-evidence.png) |

---

# 📝 Reflection 4

[Read my complete Module04 reflection](../Reflections/ref04.md)

---

# 💡 Personal Take-away

Module 4 taught me that a database should not only store data. It should also protect the data and enforce important rules.

I learned how constraints can prevent invalid data, how generated columns can calculate values, how triggers can automate actions, and how UPSERT can make edge ingestion safe to repeat.

The trigger benchmark also showed me that automatic database logic has a performance cost. Therefore, I should consider the workload before adding triggers.

The most important lesson from this module is:

**A good database should protect the data, enforce important rules, and make repeated operations safe.**