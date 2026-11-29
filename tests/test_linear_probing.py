import unittest

from src.hash_table import LinearProbingHashTable


class LinearProbingHashTableTests(unittest.TestCase):
    def test_collisions_are_found_and_trace_shows_probes(self):
        table = LinearProbingHashTable(capacity=4)
        table.set("a", "first")
        table.set("e", "second")
        self.assertEqual(table.bucket_index("a"), 1)
        self.assertEqual(table.get("a"), "first")
        self.assertEqual(table.get("e"), "second")
        self.assertEqual(table.probe_trace("i"), (1, 2, 3))

    def test_overwrite_and_resize_preserve_entries(self):
        table = LinearProbingHashTable(capacity=4)
        table.set("a", "first")
        table.set("a", "updated")
        self.assertEqual(table.size, 1)
        for number in range(5):
            table.set(f"key-{number}", str(number))
        self.assertGreater(table.capacity, 4)
        self.assertEqual(table.get("a"), "updated")
        for number in range(5):
            self.assertEqual(table.get(f"key-{number}"), str(number))

    def test_empty_lookup_and_invalid_inputs(self):
        table = LinearProbingHashTable()
        self.assertIsNone(table.get("missing"))
        self.assertFalse(table.contains("missing"))
        with self.assertRaises(TypeError):
            table.set(1, "value")
        with self.assertRaises(ValueError):
            LinearProbingHashTable(capacity=0)


if __name__ == "__main__":
    unittest.main()
