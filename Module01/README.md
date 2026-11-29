# Module 01 — Introduction & Local-First Foundations

## 🎯 Learning Goals

By the end of Module 01, I learned how the database course works, how to build my GitHub portfolio, how to set up the database toolchain, how SQLite works as a local embedded database, how to load and query real data, and why database results should always be verified.

---

## 🎓 Learning Goal 1 — Understand the course and portfolio approach

The course uses a problem-based and portfolio-based approach. Instead of only following lectures, I worked through practical tasks, tested commands, investigated problems, and documented my results.

The portfolio provides evidence of my work through SQL queries, Python scripts, database files, results, screenshots, and reflections.

### Evidence

- [Module01 Reflection](./telemetry-reflection.md)
- [Shell and terminal notes](./shell-power.md)
- [SQL notes](./sql-island.md)
- [Toolbox notes](./toolbox.md)

### Course Reference

- [Course Module 01 — Introduction & Local-First Foundations](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/01-introduction-and-local-first-foundations.md)
- [Course Module Index](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/00-index.md)

---

## 🐙 Learning Goal 2 — Set up my GitHub portfolio

I created my own GitHub repository from the course template and cloned it to my computer.

I learned how to work with Git and GitHub through VS Code and the terminal.

I also learned why `.gitignore` is important. Database files such as `.db` files should normally not be committed to the repository because they are generated data and can become large.

### Evidence

- [Main Portfolio README](../README.md)
- [`.gitignore`](../.gitignore)
- [GitHub](https://github.com/)

My Module01 folder contains the scripts, SQL files, notes, and results that document my work.

---

## 🛠️ Learning Goal 3 — Set up the reproducible toolchain with `uv`

I set up the database development environment using `uv`.

The toolchain included Python, SQLite, DuckDB, Datasette, and related tools.

I used `uv` to run Python scripts and database tools without depending on a manually configured Python installation.

### Evidence

- [uv-check.py](./uv-check.py)
- [uv-check-output.txt](./uv-check-output.txt)
- [`pyproject.toml`](../pyproject.toml)
- [`uv.lock`](../uv.lock)
- [Toolbox notes](./toolbox.md)

### Useful References

- [uv Documentation](https://docs.astral.sh/uv/)
- [uv Python Projects](https://docs.astral.sh/uv/concepts/projects/)
- [SQLite Documentation](https://sqlite.org/docs.html)
- [SQLite Command-Line Shell](https://sqlite.org/cli.html)

The SQLite documentation provides information about the SQLite database engine and its command-line interface.

---

## 🗄️ Learning Goal 4 — Understand embedded databases and client/server databases

I learned the difference between an embedded database and a client/server database.

SQLite is an embedded database. The database is stored as a local file and the application can access it directly without running a separate database server.

For this module, I worked with a local SQLite database and measured the size and number of rows rather than only relying on theory.

### Evidence

- [SQLite telemetry database](./telemetry.db)
- [Telemetry results](./telemetry-results.txt)
- [Shell and PowerShell notes](./shell-power.md)
- [SQL island notes](./sql-island.md)

My telemetry database contains **172,800 readings** from three machines.

The local SQLite database allowed me to work with the data without starting a separate database server.

### Useful References

- [SQLite Documentation](https://sqlite.org/docs.html)
- [SQLite — About](https://sqlite.org/about.html)
- [SQLite Quick Start](https://sqlite.org/quickstart.html)

---

# 📊 Learning Goal 5 — Load real data into SQLite and query it from Python

I generated telemetry data for three machines:

- `cnc-01`
- `cnc-02`
- `cnc-03`

I created a CSV dataset, loaded it into SQLite, and queried the database using SQL and Python.

This helped me understand the complete workflow:

**Python → CSV → SQLite → SQL query → result**

### Evidence

- [generate_telemetry.py](./generate_telemetry.py)
- [telemetry.csv](./telemetry.csv)
- [telemetry.db](./telemetry.db)
- [load_telemetry.py](./load_telemetry.py)
- [query_telemetry.py](./query_telemetry.py)
- [queries.sql](./queries.sql)
- [telemetry-results.txt](./telemetry-results.txt)
- [result.json](./result.json)

### Database Result

The final telemetry database contains:

**172,800 readings**

The data represents telemetry readings from three machines.

### SQL Evidence

The SQL queries used to explore the telemetry database are documented in:

- [queries.sql](./queries.sql)

### Python Evidence

The Python scripts used for generation, loading, and querying are:

- [generate_telemetry.py](./generate_telemetry.py)
- [load_telemetry.py](./load_telemetry.py)
- [query_telemetry.py](./query_telemetry.py)

---

# 🌐 Datasette — Explore the SQLite Database

I also used Datasette to explore the SQLite database through a web interface.

Datasette allowed me to view tables, rows, and query results through a browser instead of using only the SQLite command line.

### Evidence

- [datasette.md](./datasette.md)
- [Datasette query results CSV](./datasette-query-results.csv)
- [Datasette query results JSON](./datasette-query-results.json)
- [Datasette filtered view](./datasette-filtered-view.png)
- [Datasette CNC-01 dataset](./datasette-cnc-01.csv)

### Useful References

- [Datasette Documentation](https://docs.datasette.io/)
- [Datasette Getting Started](https://docs.datasette.io/en/stable/getting_started.html)
- [Datasette Installation](https://docs.datasette.io/en/stable/installation.html)

---

# 🔍 Learning Goal 6 — Verify Before Trusting an LLM-Generated Query

One of the most important lessons from Module 01 was:

> **Verify before you trust.**

I used an LLM-generated SQL query and did not simply assume that the answer was correct.

Instead, I:

1. Ran the SQL query.
2. Checked the result.
3. Compared the result with the actual database.
4. Documented the verification process.

This helped me understand that an LLM can generate a query that looks correct but still needs to be tested against real data.

### Evidence

- [task7_verification.py](./task7_verification.py)
- [task7-ai-verification.md](./task7-ai-verification.md)
- [queries.sql](./queries.sql)
- [telemetry-results.txt](./telemetry-results.txt)

### My Verified Result

The telemetry query produced the following average values:

| Machine | Average value |
|---|---:|
| `cnc-03` | 60.4340 |
| `cnc-01` | 60.3685 |
| `cnc-02` | 60.3572 |

The result was checked against the actual database instead of being accepted only because the SQL query looked reasonable.

---

# 🧪 Task Evidence

## Task 1 — Portfolio Setup

I created my personal database portfolio and organized my work into module folders.

### Evidence

- [Portfolio README](../README.md)
- [Module01 folder](./)
- [`.gitignore`](../.gitignore)

---

## Task 2 — GitHub and Version Control

I learned how to clone the course template, work with Git, and keep my project organized.

### Evidence

- [Project files](../)
- [`.gitignore`](../.gitignore)
- [Portfolio README](../README.md)

---

## Task 3 — Reproducible Environment

I verified my Python and database toolchain using `uv`.

### Evidence

- [uv-check.py](./uv-check.py)
- [uv-check-output.txt](./uv-check-output.txt)
- [`pyproject.toml`](../pyproject.toml)
- [`uv.lock`](../uv.lock)

### References

- [uv Documentation](https://docs.astral.sh/uv/)
- [uv Projects](https://docs.astral.sh/uv/concepts/projects/)

---

## Task 4 — SQLite Shell

I used the SQLite command-line shell to create and inspect databases and run SQL queries.

### Evidence

- [shell-power.md](./shell-power.md)
- [sql-island.md](./sql-island.md)
- [tour.db](./tour.db)
- [tour.sql](./tour.sql)

### References

- [SQLite Command-Line Shell](https://sqlite.org/cli.html)
- [SQLite Quick Start](https://sqlite.org/quickstart.html)

---

## Task 5 — Generate Telemetry

I created a Python script to generate telemetry data for three machines.

### Evidence

- [generate_telemetry.py](./generate_telemetry.py)
- [telemetry.csv](./telemetry.csv)

---

## Task 6 — Load Telemetry into SQLite

I loaded the generated telemetry CSV into SQLite and created the `readings` table.

### Evidence

- [load_telemetry.py](./load_telemetry.py)
- [telemetry.db](./telemetry.db)
- [queries.sql](./queries.sql)

---

## Task 7 — Query Telemetry with Python

I used Python to query the SQLite database and save the results.

### Evidence

- [query_telemetry.py](./query_telemetry.py)
- [telemetry-results.txt](./telemetry-results.txt)
- [result.json](./result.json)

---

## Task 8 — Explore with Datasette

I used Datasette to explore the SQLite database through a browser.

### Evidence

- [datasette.md](./datasette.md)
- [Datasette filtered view](./datasette-filtered-view.png)
- [Datasette query results CSV](./datasette-query-results.csv)
- [Datasette query results JSON](./datasette-query-results.json)
- [Datasette CNC-01 data](./datasette-cnc-01.csv)

### References

- [Datasette Documentation](https://docs.datasette.io/)
- [Datasette Getting Started](https://docs.datasette.io/en/stable/getting_started.html)
- [Datasette Installation](https://docs.datasette.io/en/stable/installation.html)

---

# 📚 Articles and References

These are the main articles and documentation that helped me understand the concepts used in Module 01.

## SQLite

- [SQLite Documentation](https://sqlite.org/docs.html) — official SQLite documentation.
- [SQLite Command-Line Shell](https://sqlite.org/cli.html) — documentation for the `sqlite3` command-line interface.
- [SQLite Quick Start](https://sqlite.org/quickstart.html) — beginner introduction to SQLite.
- [About SQLite](https://sqlite.org/about.html) — overview of SQLite.

## Python and uv

- [uv Documentation](https://docs.astral.sh/uv/) — documentation for the Python package and project manager.
- [uv Projects](https://docs.astral.sh/uv/concepts/projects/) — documentation for Python project environments and dependencies.

## Datasette

- [Datasette Documentation](https://docs.datasette.io/) — official Datasette documentation.
- [Datasette Getting Started](https://docs.datasette.io/en/stable/getting_started.html) — introduction to exploring SQLite databases.
- [Datasette Installation](https://docs.datasette.io/en/stable/installation.html) — installation information.

## Git and GitHub

- [Git Documentation](https://git-scm.com/doc) — official Git documentation.
- [GitHub Documentation](https://docs.github.com/) — GitHub documentation for repositories and collaboration.

## Database Concepts

- [Entity–Relationship Model](https://en.wikipedia.org/wiki/Entity%E2%80%93relationship_model) — background reference for database modelling.
- [Relational Database](https://en.wikipedia.org/wiki/Relational_database) — general background reference for relational databases.

---

# 🤝 Interaction with Others

Working with my group was helpful during Module 01.

My friend **Sebastian helped me clone the template from the professor's GitHub repository** at the beginning. This was useful because I was still learning how GitHub and repositories worked.

I also discussed problems with my group during the practical tasks. Comparing ideas and discussing problems helped me understand the database concepts and solve technical issues.

---

# 🛠️ Problems and Troubleshooting

During Module 01, I had several technical problems, especially with the terminal, SQLite, file paths, Python, and Datasette.

Some commands did not work as expected, so I had to test different approaches and check the actual output.

### Evidence

- [Shell and PowerShell notes](./shell-power.md)
- [SQL island notes](./sql-island.md)
- [Toolbox notes](./toolbox.md)

These problems were useful because they helped me become more confident with the command line and database tools.

---

# 📝 Reflection

My biggest take-away from Module 01 is:

> **“Do not just trust that it works — verify it.”**

I learned that database work is not only about writing SQL. I also need to check the actual data, test the query, understand the tools, and document the evidence.

### Full Reflection

[Read my Module01 Reflection](./Reflections/ref01.md)

---

# 📁 Main Portfolio Files

| File | Purpose |
|---|---|
| [`generate_telemetry.py`](./generate_telemetry.py) | Generates telemetry data |
| [`load_telemetry.py`](./load_telemetry.py) | Loads telemetry into SQLite |
| [`query_telemetry.py`](./query_telemetry.py) | Queries the database using Python |
| [`queries.sql`](./queries.sql) | SQL queries used in Module01 |
| [`task7_verification.py`](./task7_verification.py) | Verifies the LLM-generated query |
| [`task7-ai-verification.md`](./task7-ai-verification.md) | Documents LLM query verification |
| [`telemetry.csv`](./telemetry.csv) | Generated telemetry data |
| [`telemetry.db`](./telemetry.db) | SQLite telemetry database |
| [`telemetry-results.txt`](./telemetry-results.txt) | Query results |
| [`result.json`](./result.json) | Query result in JSON format |
| [`datasette.md`](./datasette.md) | Datasette documentation/evidence |
| [`toolbox.md`](./toolbox.md) | Toolchain notes |
| [`shell-power.md`](./shell-power.md) | PowerShell/shell notes |
| [`sql-island.md`](./sql-island.md) | SQL practice notes |
| [`telemetry-reflection.md`](./telemetry-reflection.md) | Module reflection |

---

# ✅ Final Take-away

Module 01 gave me a practical foundation for the database course.

I learned how to:

- Work with GitHub and a portfolio repository.
- Use `uv` to manage my development environment.
- Work with SQLite from the command line.
- Generate and load real telemetry data.
- Query SQLite using SQL and Python.
- Explore database data using Datasette.
- Document my work with evidence.
- Test an LLM-generated SQL query instead of blindly trusting it.

The most important lesson I learned is:

**“Verify before you trust.”**