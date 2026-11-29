import csv
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from experiments.probe_experiment import CAPACITY, run_experiment


class ProbeExperimentTests(unittest.TestCase):
    def test_generates_comparable_csv_and_svg(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            results = run_experiment(output_dir)

            self.assertEqual(len(results), 7)
            self.assertTrue(all(row["capacity"] == CAPACITY for row in results))
            with (output_dir / "results.csv").open(
                newline="", encoding="utf-8"
            ) as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(len(rows), len(results))
            self.assertIn("measured_successful_probes", rows[0])
            self.assertIn("theoretical_unsuccessful_probes", rows[0])
            svg = (output_dir / "results.svg").read_text(encoding="utf-8")
            self.assertTrue(svg.startswith('<svg xmlns="http://www.w3.org/2000/svg"'))
            self.assertIn("Separate chaining probe counts", svg)
            self.assertEqual(
                ElementTree.fromstring(svg).tag,
                "{http://www.w3.org/2000/svg}svg",
            )


if __name__ == "__main__":
    unittest.main()
