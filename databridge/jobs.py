from .importer import ImportResult


class JobRegistry:
    def __init__(self):
        self._completed = set()

    def is_completed(self, job_id):
        return job_id in self._completed

    def mark_completed(self, job_id):
        self._completed.add(job_id)


class JobRunner:
    def __init__(self, registry, importer):
        self.registry = registry
        self.importer = importer

    def run(self, job_id, source, lines):
        if self.registry.is_completed(job_id):
            return ImportResult("SKIPPED", 0)

        result = self.importer.load(source, lines)
        # A partial/failed run is deliberately not finalized: the operator may
        # correct input and retry the same job_id. Successfully stored rows are
        # safe on retry because ReadingStore is idempotent by natural key.
        if result.status == "SUCCESS":
            self.registry.mark_completed(job_id)
        return result
