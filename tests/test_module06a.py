"""Integration tests for the reproducible Module 6a pipeline."""
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Module06a"))

import boundary
import explain
import prepare
import race
import to_parquet


class Module06aIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="test-module06a-")
        cls.work = Path(cls.temp.name)
        cls.source = cls.work / "normalize.db"
        with closing(sqlite3.connect(cls.source)) as conn:
            conn.executescript((ROOT / "Module05" / "setup.sql").read_text(encoding="utf-8"))
            conn.commit()
        cls.history = cls.work / "history.db"
        cls.csv = cls.work / "report_jobpart.csv"
        cls.parquet = cls.work / "report_history.parquet"
        cls.zstd = cls.work / "report_history_zstd.parquet"
        cls.results = cls.work / "results"
        cls.prepared = prepare.build_history(cls.source, cls.history, cls.csv)
        cls.converted = to_parquet.build_parquet(
            cls.csv, cls.history, cls.parquet, cls.zstd, cls.results
        )

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_source_history_csv_and_parquet_counts(self):
        self.assertEqual(self.prepared["source"]["rows"], 200_000)
        self.assertEqual(self.prepared["history_rows"], 2_000_000)
        self.assertEqual(self.prepared["csv_rows"], 200_000)
        self.assertEqual(self.converted["parquet_snappy"]["rows"], 2_000_000)
        self.assertEqual(self.converted["parquet_zstd"]["rows"], 2_000_000)
        self.assertEqual(self.converted["history"]["sum_part_price"], 21_000_000.0)
        self.assertEqual(len(self.converted["sha256_row_fingerprint"]), 64)

    def test_aggregate_benchmark_equivalence(self):
        saved = (race.HISTORY_DB, race.SNAPPY, race.ZSTD, race.RESULTS)
        race.HISTORY_DB, race.SNAPPY, race.ZSTD, race.RESULTS = self.history, self.parquet, self.zstd, self.results
        try:
            result = race.run_race(runs=1)
        finally:
            race.HISTORY_DB, race.SNAPPY, race.ZSTD, race.RESULTS = saved
        self.assertTrue(result["queries"]["dashboard"]["equivalent"])
        self.assertTrue(result["queries"]["monthly"]["equivalent"])
        self.assertTrue((self.results / "sqlite-vs-duckdb.csv").exists())

    def test_explain_output_and_transactional_boundary(self):
        saved = (explain.HISTORY, explain.PARQUET, explain.OUT)
        explain.HISTORY, explain.PARQUET, explain.OUT = self.history, self.parquet, self.results / "explain.txt"
        try:
            text = explain.capture_explain()
        finally:
            explain.HISTORY, explain.PARQUET, explain.OUT = saved
        self.assertIn("EXPLAIN ANALYZE", text)
        self.assertIn("2,000,000 rows", text)
        saved_out = boundary.OUT
        boundary.OUT = self.results / "boundary.csv"
        try:
            measured = boundary.run_boundary(runs=1)
        finally:
            boundary.OUT = saved_out
        self.assertEqual(measured["runs"], 1)
        self.assertTrue((self.results / "boundary.csv").exists())


if __name__ == "__main__":
    unittest.main()
