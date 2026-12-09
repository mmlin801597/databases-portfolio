# Module 07 — Final Project: Data Ingestion

## My role

I worked as **Person 2, the Ingestion Engineer** on the MachineX final project. My part covered downloading the source data and loading it into the project database. The data comes from Microsoft's Predictive Maintenance Modeling Guide dataset, mirrored in a public GitHub repository. It contains hourly telemetry and records of machine errors, maintenance, and failures for 100 machines in 2015. In MachineX, the machines represent RICE & SHINE production equipment, as described in the project's data contract.

## What I implemented

### Checksum-verified downloads

`data/download.py` downloads the five source CSV files into `data/raw/`. It calculates each file's SHA-256 digest and checks it against the recorded expected checksum. This helps the team work from byte-identical source files. The downloader skips files that are already present and correct, so locally obtained copies can be reused.

Run it from the project root:

```bash
uv run python data/download.py
```

### Validated, repeatable ingestion

`ingest.py` builds or updates `machinex.db` from the five CSV files. It prepares a new database from `schema.sql` and `seed.sql`, downloads source data when needed, and loads the machine, telemetry, error, failure, and maintenance records. Rows are checked against `docs/data-contract.md`; invalid rows are recorded in the quarantine table with a reason while valid rows continue to load. After loading, the script applies the query indexes from `indexes.sql` and reports row counts and throughput.

Inserts use `ON CONFLICT DO NOTHING` on each table's natural key. This makes reruns safe: existing rows are not duplicated. The project task record reports that the real data load had zero quarantined rows and that a second run inserted zero rows.

Examples from the project root:

```bash
uv run python ingest.py
uv run python ingest.py --rebuild
uv run python ingest.py --raw tests/fixtures/dirty --db demo.db --rebuild
```

The final example uses dirty fixture data to demonstrate validation and quarantine behavior.

## Evidence

### `data/download.py`: SHA-256 verification

The screenshot shows the source URL, expected checksums, and chunked SHA-256 calculation used by the downloader.

![Downloader implementation with SHA-256 checksums](./pictures/download-checksums.png)

### `ingest.py`: schema and contract validation setup

The screenshot shows ingestion configuration, expected CSV headers, and the validation rules used to identify malformed rows.

![Ingestion implementation and validation setup](./pictures/ingest-validation.png)

### Project task record

The task board records the download and ingestion deliverables, including the reported zero-quarantine real-data run and zero-row second run.

![Project task board entries for download and ingestion](./pictures/project-task-board.png)

## Related project materials

- [Project reflection](../Reflections/ref07.md)
- [Final project repository](https://github.com/Emannual20/Databases-Final-Project-Repository) — includes the project data contract and implementation files.
