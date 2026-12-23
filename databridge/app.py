from pathlib import Path

from .records import ReadingStore
from .parser import CsvDecoder
from .importer import ImportService
from .jobs import JobRegistry, JobRunner
from .analytics import Analytics


class Application:
    def __init__(self, store=None):
        self.store = store if store is not None else ReadingStore()
        self.importer = ImportService(CsvDecoder(), self.store)
        self.runner = JobRunner(JobRegistry(), self.importer)
        self.analytics = Analytics(self.store)


if __name__ == "__main__":
    app = Application()
    lines = Path("data/shift.csv").read_text(encoding="utf-8").splitlines()
    result = app.runner.run("J17", "station-a", lines)
    print(result)
    for error in result.errors:
        print(f"line {error.line_number}: {error.reason}")
    print(app.analytics.summary("station-a"))
