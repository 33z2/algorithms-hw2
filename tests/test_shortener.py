import unittest

from src.shortener import URLShortener


class URLShortenerTests(unittest.TestCase):
    def test_shorten_and_expand(self):
        shortener = URLShortener()
        url = "https://example.com/a?b=c"
        code = shortener.shorten(url)
        self.assertEqual(shortener.expand(code), url)

    def test_same_url_reuses_code(self):
        shortener = URLShortener()
        self.assertEqual(
            shortener.shorten("https://example.com"),
            shortener.shorten("https://example.com"),
        )

    def test_rejects_invalid_urls(self):
        shortener = URLShortener()
        for url in ("", "ftp://example.com", "https:///missing-host", "not a url"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                shortener.shorten(url)
        with self.assertRaises(TypeError):
            shortener.shorten(12)

    def test_rejects_unknown_or_invalid_codes(self):
        shortener = URLShortener()
        for code in ("0", "?", ""):
            with self.subTest(code=code), self.assertRaises(ValueError):
                shortener.expand(code)
        with self.assertRaises(TypeError):
            shortener.expand(1)


if __name__ == "__main__":
    unittest.main()
