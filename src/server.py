"""HTTP interface for the in-memory URL shortener."""

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
from html import escape
from urllib.parse import parse_qs, urlsplit

from src.shortener import URLShortener

MAX_BODY_SIZE = 64 * 1024
MAX_URL_LENGTH = 4096


def create_handler(shortener: URLShortener):
    class ShortenerHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            path = urlsplit(self.path).path
            if path == "/":
                self._send_html(200, self._home_page())
                return
            if path == "/table":
                self._send_html(200, self._table_page())
                return
            if path.count("/") == 1 and path.startswith("/"):
                code = path[1:]
                try:
                    url = shortener.expand(code)
                except ValueError:
                    self._send_html(404, "<h1>Short URL not found</h1>")
                    return
                self.send_response(302)
                self.send_header("Location", url)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self._send_html(404, "<h1>Not found</h1>")

        def do_POST(self) -> None:
            if urlsplit(self.path).path != "/shorten":
                self._send_html(404, "<h1>Not found</h1>")
                return

            try:
                body_size = int(self.headers.get("Content-Length", ""))
            except ValueError:
                self._send_html(400, "<h1>Invalid request body</h1>")
                return
            if body_size < 0:
                self._send_html(400, "<h1>Invalid request body</h1>")
                return
            if body_size > MAX_BODY_SIZE:
                self._send_html(413, "<h1>Request body too large</h1>")
                return

            try:
                form = parse_qs(
                    self.rfile.read(body_size).decode("utf-8"),
                    keep_blank_values=True,
                    max_num_fields=20,
                )
            except (UnicodeDecodeError, ValueError):
                self._send_html(400, "<h1>Invalid form data</h1>")
                return
            urls = form.get("url", [])
            if len(urls) != 1 or len(urls[0]) > MAX_URL_LENGTH:
                self._send_html(400, "<h1>Provide one URL of at most 4096 characters</h1>")
                return

            try:
                code = shortener.shorten(urls[0])
            except ValueError:
                self._send_html(400, "<h1>Enter a valid HTTP(S) URL</h1>")
                return
            self._send_html(
                200,
                "<h1>Short URL created</h1>"
                f'<p><a href="/{escape(code)}">/{escape(code)}</a></p>'
                '<p><a href="/">Shorten another URL</a></p>',
            )

        def _home_page(self) -> str:
            return (
                "<h1>URL shortener</h1>"
                '<form method="post" action="/shorten">'
                '<label>URL <input name="url" type="url" required></label>'
                '<button type="submit">Shorten</button></form>'
                '<p><a href="/table">View hash table</a></p>'
            )

        def _table_page(self) -> str:
            table = shortener.url_table
            chain_rows = []
            for index, bucket in enumerate(table.buckets):
                entries = []
                for url, code in bucket:
                    value, steps = table.hash_trace(url)
                    trail = " -> ".join(str(step) for step in steps)
                    entries.append(
                        "<li>"
                        f"<code>{escape(url)}</code> -&gt; "
                        f"<code>{escape(code)}</code>; "
                        f"Horner values: {escape(trail)}; "
                        f"hash {value} mod {table.capacity} = "
                        f"{table.bucket_index(url)}"
                        "</li>"
                    )
                chain_rows.append(
                    f"<tr><th>{index}</th><td><ul>{''.join(entries)}</ul></td></tr>"
                )
            linear_table = shortener.linear_url_table
            linear_rows = []
            for index, entry in enumerate(linear_table.slots):
                if entry is None:
                    value = "<code>empty</code>"
                else:
                    url, code = entry
                    hash_value, steps = table.hash_trace(url)
                    trail = " -> ".join(str(step) for step in steps)
                    probe_path = " -> ".join(
                        str(slot) for slot in linear_table.probe_trace(url)
                    )
                    value = (
                        f"<code>{escape(url)}</code> -&gt; "
                        f"<code>{escape(code)}</code>; "
                        f"Horner values: {escape(trail)}; "
                        f"hash {hash_value} mod {linear_table.capacity} = "
                        f"{linear_table.bucket_index(url)}; "
                        f"Probe path: {escape(probe_path)}"
                    )
                linear_rows.append(f"<tr><th>{index}</th><td>{value}</td></tr>")
            return (
                "<h1>Separate-chaining hash table</h1>"
                f"<p>Items: {table.size}; buckets: {table.capacity}; "
                f"load factor: {table.load_factor:.3f}</p>"
                "<table><thead><tr><th>Bucket</th><th>Entries / calculation</th>"
                "</tr></thead><tbody>"
                f"{''.join(chain_rows)}</tbody></table>"
                "<h1>Linear probing hash table</h1>"
                f"<p>Items: {linear_table.size}; slots: {linear_table.capacity}; "
                f"load factor: {linear_table.load_factor:.3f}</p>"
                "<table><thead><tr><th>Slot</th><th>Entry / calculation</th>"
                "</tr></thead><tbody>"
                f"{''.join(linear_rows)}</tbody></table>"
                "<p><a href='/'>Home</a></p>"
            )

        def _send_html(self, status: int, body: str) -> None:
            content = (
                "<!doctype html><html lang='en'><meta charset='utf-8'>"
                f"<title>URL shortener</title><body>{body}</body></html>"
            ).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

    return ShortenerHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the URL shortener web server")
    parser.add_argument("--port", type=int, default=8000)
    arguments = parser.parse_args()
    if not 1 <= arguments.port <= 65535:
        parser.error("port must be between 1 and 65535")

    server = HTTPServer(("0.0.0.0", arguments.port), create_handler(URLShortener()))
    print(f"Serving URL shortener on port {arguments.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
