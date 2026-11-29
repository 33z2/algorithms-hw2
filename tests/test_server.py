import http.client
import threading
import unittest
from http.server import HTTPServer
from urllib.parse import urlencode

from src.server import create_handler
from src.shortener import URLShortener


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(
            ("127.0.0.1", 0), create_handler(URLShortener())
        )
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.port = self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port)
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        result = response.status, response.getheader("Location"), response.read()
        connection.close()
        return result

    def test_home_and_table_pages(self):
        status, _, body = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b'action="/shorten"', body)

        self.request(
            "POST",
            "/shorten",
            urlencode({"url": "https://example.com/a"}),
            {"Content-Type": "application/x-www-form-urlencoded"},
        )
        status, _, body = self.request("GET", "/table")
        self.assertEqual(status, 200)
        self.assertIn(b"Horner values", body)
        self.assertIn(b"https://example.com/a", body)
        self.assertIn(b"Linear probing hash table", body)
        self.assertIn(b"Probe path", body)

    def test_shortening_redirects_and_unknown_code_is_404(self):
        status, _, body = self.request(
            "POST",
            "/shorten",
            urlencode({"url": "https://example.com/target"}),
            {"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(status, 200)
        self.assertIn(b'href="/0"', body)

        status, location, _ = self.request("GET", "/0")
        self.assertEqual(status, 302)
        self.assertEqual(location, "https://example.com/target")
        status, _, _ = self.request("GET", "/unknown")
        self.assertEqual(status, 404)

    def test_invalid_submission_and_unknown_route(self):
        status, _, _ = self.request(
            "POST",
            "/shorten",
            urlencode({"url": "ftp://example.com"}),
            {"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(status, 400)
        status, _, _ = self.request("GET", "/not/a/code")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
