from dataclasses import dataclass


@dataclass(frozen=True)
class Reading:
    source: str
    external_id: str
    value: int


class ReadingStore:
    def __init__(self):
        # The natural key is (source, external_id), not the whole CSV row.
        self._rows = {}

    def save(self, reading):
        key = (reading.source, reading.external_id)
        existing = self._rows.get(key)
        if existing is not None:
            if existing.value == reading.value:
                return False  # idempotent duplicate
            raise ValueError(
                f"conflict: {reading.external_id!r} already has value {existing.value}"
            )
        self._rows[key] = reading
        return True

    def all(self):
        return list(self._rows.values())
