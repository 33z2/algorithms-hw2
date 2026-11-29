"""In-memory URL shortening backed by the project's hash table."""

from urllib.parse import urlsplit

from src.base62 import decode, encode
from src.hash_table import HashTable, LinearProbingHashTable


class URLShortener:
    def __init__(self):
        self._codes_by_url = HashTable()
        self._urls_by_code = HashTable()
        self._linear_codes_by_url = LinearProbingHashTable()
        self._next_id = 0

    @property
    def url_table(self) -> HashTable:
        return self._codes_by_url

    @property
    def linear_url_table(self) -> LinearProbingHashTable:
        return self._linear_codes_by_url

    def shorten(self, url: str) -> str:
        if not isinstance(url, str):
            raise TypeError("url must be a string")
        if not self._is_valid_url(url):
            raise ValueError("url must be an absolute HTTP(S) URL")

        existing_code = self._codes_by_url.get(url)
        if existing_code is not None:
            return existing_code

        code = encode(self._next_id)
        self._next_id += 1
        self._codes_by_url.set(url, code)
        self._urls_by_code.set(code, url)
        self._linear_codes_by_url.set(url, code)
        return code

    def expand(self, code: str) -> str:
        if not isinstance(code, str):
            raise TypeError("code must be a string")
        decode(code)
        url = self._urls_by_code.get(code)
        if url is None:
            raise ValueError("unknown short code")
        return url

    def items(self):
        """Yield URL and code pairs in hash-table iteration order."""
        yield from self._codes_by_url.items()

    @staticmethod
    def _is_valid_url(url: str) -> bool:
        try:
            parsed = urlsplit(url)
            port = parsed.port
        except ValueError:
            return False
        return (
            parsed.scheme.lower() in ("http", "https")
            and bool(parsed.hostname)
            and (port is None or 0 <= port <= 65535)
        )
