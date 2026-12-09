# Module 7 Reflection — Final Project Studio

## Project story and stakeholder

Our team project, MachineX, uses predictive-maintenance data to explore the condition and maintenance history of RICE & SHINE production equipment. The source dataset contains hourly telemetry, machine errors, maintenance records, and failures for 100 machines during 2015. The goal is to organize these records in a dependable database so the team can ask useful questions about machine health and maintenance.

## Working as a team

I worked on this part of the project together with **P1 Sanjay** and **P3 Htet Naing**. We discussed the requirements and implementation as a group and worked through the ingestion work together. Although the task board identifies me as Person 2, Ingestion Engineer, that describes my assigned focus; it does not mean I completed the work independently. We shared ideas, reviewed decisions, and helped each other understand how the download and loading steps fit into the full project.

## Our ingestion work

Together, we worked on downloading the five source CSV files and loading them into the project database. The downloader, `data/download.py`, saves the files in `data/raw/` and checks their SHA-256 checksums. This gives the team a way to confirm that everyone is using identical source files, and it skips files that are already present and correct.

We also worked on the `ingest.py` flow, which prepares the database, loads machines, telemetry, errors, failures, and maintenance records, and applies the query indexes after loading. Rows are checked against the data contract. Invalid rows are written to quarantine with a reason so the rest of the valid data can continue to load. Inserts use `ON CONFLICT DO NOTHING` on natural keys, which makes the process safe to run again without adding duplicates.

The commands documented for the project are:

```bash
uv run python data/download.py
uv run python ingest.py
uv run python ingest.py --rebuild
uv run python ingest.py --raw tests/fixtures/dirty --db demo.db --rebuild
```

## What I learned

This work helped me see that ingestion is more than copying CSV rows into tables. The source files need to be identified consistently, their structure and values need to be checked, and problems need to be recorded in a way that does not prevent valid records from loading. We discussed these requirements together and connected them to the schema and data contract.

I also learned why repeatability matters. Natural-key conflict handling lets the team rerun ingestion without creating duplicate records. The checksums address a related collaboration problem: teammates should be able to confirm they are starting from the same source data.

## Evidence and verification

The Module 07 README includes screenshots of the checksum implementation, ingestion validation setup, and project task board. The task record reports that the real data load had zero quarantined rows and a second run inserted zero rows. Those results are recorded as project evidence rather than as work I completed alone.

- [Module 07 README and screenshots](../Module07/README.md)
- [Final project repository](https://github.com/Emannual20/Databases-Final-Project-Repository)

## Team discussion and next steps

Discussing the work with Sanjay and Htet Naing helped us compare how each part of the project depended on the others. One thing I would continue to improve is making the ingestion output and quarantine reasons easy for every teammate to review, so data issues can be understood quickly during development.

For the project discussion, I can explain how checksum verification supports reproducible downloads and how validation, quarantine, and natural-key conflict handling make ingestion safer to repeat. I can also describe how our group discussion helped us reach a shared understanding of these choices.
