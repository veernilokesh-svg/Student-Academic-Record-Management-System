"""CSV persistence helpers. Only Python's standard library is used."""

import csv
from pathlib import Path


class FileStorage:
    FILE_FIELDS = {
        "students": ("student_id", "name", "course", "year", "contact"),
        "subjects": ("subject_id", "subject_name", "maximum_marks"),
        "marks": ("student_id", "subject_id", "marks"),
        "attendance": ("student_id", "date", "status"),
    }

    def __init__(self, data_directory):
        self.data_directory = Path(data_directory)
        self.data_directory.mkdir(parents=True, exist_ok=True)
        for name in self.FILE_FIELDS:
            path = self._path(name)
            if not path.exists():
                self._write(name, [])

    def _path(self, name):
        return self.data_directory / f"{name}.csv"

    def load(self, name):
        fields = self.FILE_FIELDS[name]
        path = self._path(name)
        try:
            with path.open("r", newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                if reader.fieldnames != list(fields):
                    raise ValueError(
                        f"{path} has an invalid header; expected "
                        f"{', '.join(fields)}."
                    )
                rows = []
                for line_number, row in enumerate(reader, start=2):
                    if None in row or any(row.get(field) is None for field in fields):
                        raise ValueError(
                            f"{path} has an invalid row at line {line_number}."
                        )
                    rows.append(row)
                return rows
        except OSError as error:
            raise OSError(f"Could not read {path}: {error}") from error

    def save(self, name, rows):
        self._write(name, rows)

    def _write(self, name, rows):
        path = self._path(name)
        fields = self.FILE_FIELDS[name]
        try:
            with path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
        except OSError as error:
            raise OSError(f"Could not save {path}: {error}") from error
