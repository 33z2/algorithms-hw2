import unittest

from src.hash_table import HashTable


class HashTableTests(unittest.TestCase):
    def test_empty_lookup_and_insert(self):
        table = HashTable()
        self.assertIsNone(table.get("missing"))
        self.assertFalse(table.contains("missing"))
        table.set("key", "value")
        self.assertEqual(table.get("key"), "value")
        self.assertTrue(table.contains("key"))

    def test_collision_and_overwrite(self):
        table = HashTable(capacity=8)
        table.set("a", "first")
        table.set("i", "second")
        self.assertEqual(table.get("a"), "first")
        self.assertEqual(table.get("i"), "second")
        table.set("a", "updated")
        self.assertEqual(table.get("a"), "updated")
        self.assertEqual(table.size, 2)

    def test_resize_preserves_entries(self):
        table = HashTable(capacity=4)
        for number in range(4):
            table.set(f"key-{number}", str(number))
        self.assertGreater(table.capacity, 4)
        for number in range(4):
            self.assertEqual(table.get(f"key-{number}"), str(number))

    def test_items_contains_all_entries(self):
        table = HashTable()
        table.set("one", "1")
        table.set("two", "2")
        self.assertCountEqual(list(table.items()), [("one", "1"), ("two", "2")])

    def test_invalid_key_and_value(self):
        table = HashTable()
        with self.assertRaises(TypeError):
            table.set(1, "value")
        with self.assertRaises(TypeError):
            table.set("key", 1)
        with self.assertRaises(ValueError):
            HashTable(capacity=0)


if __name__ == "__main__":
    unittest.main()
