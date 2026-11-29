import csv
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from experiments.compare_probe_experiment import CAPACITY, measure, run_experiment


class ComparisonExperimentTests(unittest.TestCase):
    def test_strategies_use_same_table_and_key_count(self):
        result = measure(0.5, capacity=101)
        self.assertEqual(result["capacity"], 101)
        self.assertEqual(result["items"], round(0.5 * 101))
        self.assertGreaterEqual(result["linear_successful_probes"], 1)
        self.assertGreaterEqual(result["chaining_successful_probes"], 1)

    def test_generates_comparison_csv_and_svg(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            results = run_experiment(output_dir)
            self.assertEqual(len(results), 8)
            self.assertTrue(all(row["capacity"] == CAPACITY for row in results))
            with (output_dir / "comparison.csv").open(
                newline="", encoding="utf-8"
            ) as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(len(rows), len(results))
            self.assertIn("linear_successful_probes", rows[0])
            svg = (output_dir / "comparison.svg").read_text(encoding="utf-8")
            self.assertEqual(
                ElementTree.fromstring(svg).tag,
                "{http://www.w3.org/2000/svg}svg",
            )
            self.assertIn("Hash table collision strategy comparison", svg)

    def test_rejects_full_table_load(self):
        with self.assertRaises(ValueError):
            measure(1.0, capacity=8)


if __name__ == "__main__":
    unittest.main()
