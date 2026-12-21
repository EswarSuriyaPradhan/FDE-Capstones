import csv
import json


class CSVCleaner:
    def __init__(self, csv_file, json_file, log_file):
        self.csv_file = csv_file
        self.json_file = json_file
        self.log_file = log_file
        self.errors = []

    def log(self, line, message):
        self.errors.append(f"Row {line}: {message}")

    def is_number(self, value):
        try:
            float(value)
            return True
        except ValueError:
            return False

    def clean(self):
        with open(self.csv_file, newline="") as f:
            rows = list(csv.reader(f))

        headers = rows[0]
        data = []
        seen = set()

        # a column is "numeric" if its first filled value is a number
        numeric = {}
        for i, h in enumerate(headers):
            first = next((r[i] for r in rows[1:] if len(r) > i and r[i].strip()), "")
            numeric[i] = self.is_number(first)

        for line, row in enumerate(rows[1:], start=2):
            if not any(c.strip() for c in row):
                self.log(line, "empty row")
            elif len(row) != len(headers):
                self.log(line, "wrong number of columns")
            elif tuple(row) in seen:
                self.log(line, "duplicate row")
            elif any(numeric[i] and v.strip() and not self.is_number(v) for i, v in enumerate(row)):
                self.log(line, "data type mismatch")
            else:
                seen.add(tuple(row))
                data.append(dict(zip(headers, row)))

        # empty columns
        for h in headers:
            if all(not d[h].strip() for d in data):
                self.errors.append(f"Column '{h}': empty column")

        with open(self.json_file, "w") as f:
            json.dump(data, f, indent=2)
        with open(self.log_file, "w") as f:
            f.write("\n".join(self.errors))

        print(f"{len(data)} rows saved, {len(self.errors)} errors logged")


CSVCleaner("input.csv", "output.json", "errors.log").clean()
