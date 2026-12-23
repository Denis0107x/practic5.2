from dataclasses import dataclass


@dataclass(frozen=True)
class RowError:
    line_number: int
    reason: str


@dataclass(frozen=True)
class ImportResult:
    status: str
    imported: int
    errors: tuple = ()


class ImportService:
    def __init__(self, decoder, store):
        self.decoder = decoder
        self.store = store

    def load(self, source, lines):
        imported = 0
        accepted = 0
        errors = []

        for line_number, line in enumerate(lines, start=1):
            try:
                reading = self.decoder.decode(source, line)
                inserted = self.store.save(reading)
                accepted += 1
                if inserted:
                    imported += 1
            except ValueError as exc:
                errors.append(RowError(line_number, str(exc)))

        if not errors:
            status = "SUCCESS"
        elif accepted:
            status = "PARTIAL"
        else:
            status = "FAILED"
        return ImportResult(status, imported, tuple(errors))
