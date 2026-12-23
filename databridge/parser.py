from .records import Reading


class CsvDecoder:
    def decode(self, source, line):
        if not isinstance(line, str):
            raise ValueError("row must be text")
        parts = line.split(",")
        if len(parts) != 2:
            raise ValueError("expected exactly two comma-separated fields")

        external_id = parts[0].strip()
        if not external_id:
            raise ValueError("external identifier is empty")

        raw_value = parts[1].strip()
        try:
            value = int(raw_value)
        except ValueError as exc:
            raise ValueError("value must be an integer") from exc
        if value < 0:
            raise ValueError("value must be non-negative")

        return Reading(source, external_id, value)
