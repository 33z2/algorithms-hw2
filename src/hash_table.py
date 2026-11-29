"""String-keyed hash tables used by the URL shortener."""


class HashTable:
    """A hash table with separate chaining and automatic resizing."""

    def __init__(self, capacity: int = 8):
        if type(capacity) is not int:
            raise TypeError("capacity must be an integer")
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.buckets: list[list[tuple[str, str]]] = [
            [] for _ in range(capacity)
        ]
        self.size = 0

    @property
    def capacity(self) -> int:
        return len(self.buckets)

    @property
    def load_factor(self) -> float:
        return self.size / self.capacity

    @staticmethod
    def hash_trace(key: str) -> tuple[int, tuple[int, ...]]:
        """Return the base-31 Horner hash and intermediate values."""
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        value = 0
        steps = []
        for character in key:
            value = value * 31 + ord(character)
            steps.append(value)
        return value, tuple(steps)

    def bucket_index(self, key: str) -> int:
        value, _ = self.hash_trace(key)
        return value % self.capacity

    def set(self, key: str, value: str) -> None:
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        if not isinstance(value, str):
            raise TypeError("value must be a string")
        index = self.bucket_index(key)
        bucket = self.buckets[index]
        for position, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[position] = (key, value)
                return

        bucket.append((key, value))
        self.size += 1
        if self.load_factor > 0.75:
            self._resize()

    def get(self, key: str) -> str | None:
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        for existing_key, value in self.buckets[self.bucket_index(key)]:
            if existing_key == key:
                return value
        return None

    def contains(self, key: str) -> bool:
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        for existing_key, _ in self.buckets[self.bucket_index(key)]:
            if existing_key == key:
                return True
        return False

    def items(self):
        for bucket in self.buckets:
            for entry in bucket:
                yield entry

    def _resize(self) -> None:
        old_items = list(self.items())
        self.buckets = [[] for _ in range(self.capacity * 2)]
        self.size = 0
        for key, value in old_items:
            self.set(key, value)


class LinearProbingHashTable:
    """A hash table using linear probing and automatic resizing."""

    def __init__(self, capacity: int = 8):
        if type(capacity) is not int:
            raise TypeError("capacity must be an integer")
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.slots: list[tuple[str, str] | None] = [None] * capacity
        self.size = 0

    @property
    def capacity(self) -> int:
        return len(self.slots)

    @property
    def load_factor(self) -> float:
        return self.size / self.capacity

    def bucket_index(self, key: str) -> int:
        value, _ = HashTable.hash_trace(key)
        return value % self.capacity

    def probe_trace(self, key: str) -> tuple[int, ...]:
        """Return slot indices visited until the key is found or an empty slot."""
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        start = self.bucket_index(key)
        visited = []
        for offset in range(self.capacity):
            index = (start + offset) % self.capacity
            visited.append(index)
            entry = self.slots[index]
            if entry is None or entry[0] == key:
                break
        return tuple(visited)

    def set(self, key: str, value: str) -> None:
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        if not isinstance(value, str):
            raise TypeError("value must be a string")

        existing_index = self._find_index(key)
        if existing_index is not None:
            self.slots[existing_index] = (key, value)
            return

        if (self.size + 1) / self.capacity > 0.7:
            self._resize()
        start = self.bucket_index(key)
        for offset in range(self.capacity):
            index = (start + offset) % self.capacity
            if self.slots[index] is None:
                self.slots[index] = (key, value)
                self.size += 1
                return
        raise RuntimeError("linear probing table has no empty slot")

    def get(self, key: str) -> str | None:
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        index = self._find_index(key)
        return None if index is None else self.slots[index][1]

    def contains(self, key: str) -> bool:
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        return self._find_index(key) is not None

    def items(self):
        for entry in self.slots:
            if entry is not None:
                yield entry

    def _find_index(self, key: str) -> int | None:
        start = self.bucket_index(key)
        for offset in range(self.capacity):
            index = (start + offset) % self.capacity
            entry = self.slots[index]
            if entry is None:
                return None
            if entry[0] == key:
                return index
        return None

    def _resize(self) -> None:
        old_items = list(self.items())
        self.slots = [None] * (self.capacity * 2)
        self.size = 0
        for key, value in old_items:
            self.set(key, value)
