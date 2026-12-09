# Module 02 — Data Contracts & Reading Legacy Schemas

## 🎯 Learning Goals

By the end of Module 02, I learned how to read an undocumented legacy database, reconstruct its ER/EER model, identify integrity problems, understand different types of keys and relationships, and create a code-first data contract.

### Learning Goal 1 — Reconstruct an ER/EER model

I learned how to identify entities, attributes, keys, relationships, and cardinalities from an existing SQL schema.

I also practiced converting written descriptions into ER diagrams and checking relationships using SQL.

### Evidence

- [Task 1 — ER Audit](./er-audit.md)
- [Mermaid ER modelling](./mermaid-lab.md)
- [Legacy Schema](./legacy-schema.sql)
- [Terminal screenshot: parts used per maintenance job](./pictures/er-audit-parts-used.png)
- [Terminal screenshot: legacy database inspection and orphan job](./pictures/legacy-database-inspection.png)

---

### Learning Goal 2 — Identify integrity defects

I used SQL queries to find problems in the legacy database instead of assuming that the schema was correct.

I identified problems including:

- orphan maintenance jobs
- duplicate part numbers
- incorrect data types
- invalid dates
- comma-separated part lists
- missing foreign-key relationships
- missing integrity constraints

### Evidence

- [Task 2 — Defect Queries](./defect-queries.sql)
- [Defect Results](./defect-results.txt)
- [Defect Audit](./defect-audit.md)
- [Legacy Database](./legacy.db)
- [Terminal screenshot: defect query results](./pictures/defect-query-results.png)

---

### Learning Goal 3 — Distinguish entities, attributes, and key types

I learned the difference between an entity, an attribute, and a relationship.

I also learned the difference between natural keys and surrogate keys.

The legacy database helped me understand why a value that looks like a key is not automatically a reliable key. The database should also enforce uniqueness and relationships.

### Evidence

- [ER Audit](./er-audit.md)
- [Mermaid Lab](./mermaid-lab.md)
- [Legacy Schema](./legacy-schema.sql)

---

### Learning Goal 4 — Express a schema as a code-first data contract

I learned how to represent database requirements using Python with Pydantic and SQLAlchemy.

The contract describes expected fields, data types, validation rules, keys, and relationships.

This helped me understand how application code and database constraints can work together.

### Evidence

- [Contract Notes](./contract-notes.md)
- [Python Contract](./contract.py)
- [Contract DDL](./contract-ddl.sql)
- [Terminal screenshot: generated contract DDL](./pictures/contract-ddl-output.png)

---

### Learning Goal 5 — Write the requirements the schema forgot

I learned that an existing database may not contain all of the business rules required by an application.

During the audit, I identified rules that should be explicitly enforced.

Examples include:

- Every maintenance job should refer to an existing machine.
- Part numbers should be unique.
- Prices should use an appropriate numeric data type.
- Dates should contain valid values.
- Parts used by a maintenance job should be represented as relationships instead of comma-separated text.
- Required fields should not be empty.
- Foreign-key relationships should be protected by constraints.

I also explored different ways to model machine inheritance.

### Evidence

- [Defect Audit](./defect-audit.md)
- [Contract Notes](./contract-notes.md)
- [Inheritance Decision](./inheritance-decision.md)
- [Separate-Table Inheritance](./inheritance-separate-tables.sql)
- [Single-Table Inheritance](./inheritance-single-table.sql)

---

# 📝 Reflection 2

My complete reflection for Module 02 is available here:

- [Module 02 Reflection](../Reflections/ref02.md)

---

# 🔧 Task Evidence

## Task 1 — Reconstruct the ER/EER Model

I examined the undocumented legacy schema and identified the main entities, attributes, keys, relationships, and cardinalities.

I then used ER/EER modelling to represent the intended structure of the database.

### Evidence

- [ER Audit](./er-audit.md)
- [Mermaid Lab](./mermaid-lab.md)
- [Legacy Schema](./legacy-schema.sql)
- [Terminal screenshot: parts used per maintenance job](./pictures/er-audit-parts-used.png)
- [Terminal screenshot: legacy database inspection and orphan job](./pictures/legacy-database-inspection.png)

---

## Task 2 — Find Integrity Defects With Queries

I used SQL queries to investigate the actual data in the legacy database.

The queries revealed several defects, including:

- an orphan maintenance job
- a duplicated part number
- prices stored as text
- an invalid installation date
- comma-separated parts

These results showed why database constraints and proper relational modelling are important.

### Evidence

- [Defect Queries](./defect-queries.sql)
- [Defect Results](./defect-results.txt)
- [Defect Audit](./defect-audit.md)
- [Legacy Database](./legacy.db)
- [Terminal screenshot: defect query results](./pictures/defect-query-results.png)

---

## Task 3 — Write the Data Contract in Code

I represented database requirements using Python.

The contract contains validation rules, field definitions, keys, and relationships.

I also created the corresponding database DDL.

This helped me understand the connection between application-level validation and database-level constraints.

### Evidence

- [Python Contract](./contract.py)
- [Contract Notes](./contract-notes.md)
- [Contract DDL](./contract-ddl.sql)
- [Terminal screenshot: generated contract DDL](./pictures/contract-ddl-output.png)

---

## Task 4 — Model Inheritance and Prove It

I explored how machine subtypes can be represented in a relational database.

I compared different approaches, including separate tables and a single table with a type/discriminator.

This helped me understand how conceptual EER inheritance can be translated into a relational database design.

### Evidence

- [Inheritance Decision](./inheritance-decision.md)
- [Separate-Table Inheritance](./inheritance-separate-tables.sql)
- [Single-Table Inheritance](./inheritance-single-table.sql)

---

## Task 5 — Mermaid ER Diagrams

I practiced creating ER diagrams and comparing different modelling examples.

The diagrams helped me understand:

- entities
- attributes
- primary keys
- foreign keys
- relationships
- cardinality
- inheritance

### Evidence

- [Mermaid Lab](./mermaid-lab.md)

