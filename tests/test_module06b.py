"""Integration tests for Module 6b JSON and key-value experiments."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Module06b"))

import json_bench
import kv_compare


class Module06bIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="test-module06b-")
        self.work = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_json_validation_queries_index_and_plans(self):
        result = json_bench.run_json(self.work / "polyglot.db", self.work / "results")
        self.assertEqual(result["device_count"], 3)
        self.assertTrue(result["equivalent_results"])
        self.assertIn("CHECK constraint failed", result["invalid_json_rejected"])
        self.assertTrue(result["plans"]["json_extract"])
        self.assertTrue(result["plans"]["arrow_shorthand_same_path"])
        self.assertTrue((self.work / "results" / "json-query-plans.txt").exists())

    def test_key_value_data_integrity_and_outputs(self):
        saved = kv_compare.RESULTS
        kv_compare.RESULTS = self.work / "results"
        try:
            result = kv_compare.run_benchmark(runs=1, n=1_000)
        finally:
            kv_compare.RESULTS = saved
        self.assertTrue(result["equivalent_values_validated"])
        self.assertEqual(result["sessions_per_run"], 1_000)
        self.assertGreater(result["runs"][0]["sqlite_bytes"], 0)
        self.assertGreater(result["runs"][0]["shelve_bytes"], 0)
        self.assertTrue((self.work / "results" / "kv-benchmark.csv").exists())
        self.assertTrue((self.work / "results" / "kv-benchmark.json").exists())


if __name__ == "__main__":
    unittest.main()
