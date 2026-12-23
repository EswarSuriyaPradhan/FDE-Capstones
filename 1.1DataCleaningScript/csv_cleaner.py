import csv
import json
import math
import sys
from datetime import datetime

DATE_FORMAT = "%Y-%m-%d"


class CSVCleaner:
    def __init__(self, csv_file, json_file, log_file, required=("id", "name")):
        self.csv_file = csv_file
        self.json_file = json_file
        self.log_file = log_file
        self.required = required
        self.errors = []

    def log(self, line, message):
        self.errors.append(f"Row {line}: {message}")

    @staticmethod
    def is_number(value):
        try:
            return math.isfinite(float(value))  # rejects "nan" / "inf"
        except ValueError:
            return False

    @staticmethod
    def is_date(value):
        try:
            datetime.strptime(value, DATE_FORMAT)
            return True
        except ValueError:
            return False

    @staticmethod
    def to_number(value):
        number = float(value)
        return int(number) if number.is_integer() and "." not in value else number

    def read_rows(self):
        """Return [(line_number, row)] or None if the file can't be used."""
        try:
            with open(self.csv_file, newline="", encoding="utf-8-sig") as f:
                reader = csv.reader(f)
                rows = []
                for row in reader:
                    rows.append((reader.line_num, [c.strip() for c in row]))
        except FileNotFoundError:
            self.errors.append(f"File: '{self.csv_file}' not found")
        except (OSError, UnicodeDecodeError, csv.Error) as e:
            self.errors.append(f"File: could not read '{self.csv_file}' ({e})")
        else:
            if not rows or not any(rows[0][1]):
                self.errors.append("File: empty or missing header row")
            else:
                return rows
        return None

    def infer_types(self, headers, body):
        """A column is a number/date column if its first filled value is one."""
        types = {}
        for i in range(len(headers)):
            first = next((r[i] for _, r in body if len(r) > i and r[i]), "")
            if self.is_date(first):
                types[i] = "date"
            elif self.is_number(first):
                types[i] = "number"
            else:
                types[i] = "text"
        return types

    def check_row(self, row, headers, keep, types, seen):
        """Return a reason string if the row is invalid, else None."""
        if not any(row):
            return "empty row"
        if len(row) != len(headers):
            return "wrong number of columns"
        for i in keep:
            if headers[i] in self.required and not row[i]:
                return f"missing required field '{headers[i]}'"
        if tuple(row) in seen:
            return "duplicate row"
        for i in keep:
            if not row[i]:
                continue
            if types[i] == "number" and not self.is_number(row[i]):
                return f"invalid number in '{headers[i]}'"
            if types[i] == "date" and not self.is_date(row[i]):
                return f"invalid date in '{headers[i]}'"
        return None

    def clean(self):
        data = []
        rows = self.read_rows()

        if rows:
            headers = rows[0][1]
            body = rows[1:]
            # drop columns with no header name (e.g. from a trailing comma)
            keep = [i for i, h in enumerate(headers) if h]
            types = self.infer_types(headers, body)
            seen = set()

            for line, row in body:
                reason = self.check_row(row, headers, keep, types, seen)
                if reason:
                    self.log(line, reason)
                    continue
                seen.add(tuple(row))
                data.append({
                    headers[i]: self.to_number(row[i])
                    if types[i] == "number" and row[i] else row[i]
                    for i in keep
                })

            for i in keep:
                if data and all(d[headers[i]] in ("", None) for d in data):
                    self.errors.append(f"Column '{headers[i]}': empty column")

        # always write valid JSON, even if nothing survived
        with open(self.json_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        with open(self.log_file, "w", encoding="utf-8") as f:
            f.write("\n".join(self.errors))

        print(f"{len(data)} rows saved, {len(self.errors)} errors logged")
        return data


def main():
    csv_file = sys.argv[1] if len(sys.argv) > 1 else "input.csv"
    CSVCleaner(csv_file, "output.json", "errors.log").clean()


if __name__ == "__main__":
    main()
