import unittest

from src.base62 import decode, encode


class Base62Tests(unittest.TestCase):
    def test_round_trip(self):
        for number in (0, 1, 61, 62, 3843, 2**64):
            with self.subTest(number=number):
                self.assertEqual(decode(encode(number)), number)

    def test_zero_is_encoded_as_zero(self):
        self.assertEqual(encode(0), "0")

    def test_invalid_inputs(self):
        for number in (-1,):
            with self.subTest(number=number), self.assertRaises(ValueError):
                encode(number)
        with self.assertRaises(TypeError):
            encode(True)
        for code in ("", "a?", "한"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                decode(code)
        with self.assertRaises(TypeError):
            decode(1)


if __name__ == "__main__":
    unittest.main()
