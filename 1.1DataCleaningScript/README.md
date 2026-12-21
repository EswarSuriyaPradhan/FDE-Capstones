# CSV-to-JSON Cleaner

A simple Python program that reads a CSV file, removes invalid rows, saves the clean data as JSON and logs every problem it finds.

## Files

| File | Purpose |
|---|---|
| `csv_cleaner.py` | The script (one class, `CSVCleaner`) |
| `input.csv` | The CSV file to clean |
| `output.json` | The cleaned data (created by the script) |
| `errors.log` | One line per problem found (created by the script) |

## How to run

1. Put your CSV file in this folder and name it `input.csv`.
2. Run:
   ```
   python csv_cleaner.py
   ```
3. Check `output.json` for the clean data and `errors.log` for the problems.

No extra libraries are needed, only Python 3. The CSV can have any number of columns; the first row is used as the headers.

## What gets logged

- Empty rows
- Rows with the wrong number of columns
- Duplicate rows
- Data type mismatches (for example text in a numeric column)
- Empty columns

Invalid rows are removed from the output and written to `errors.log` with their row number, for example:

```
Row 3: data type mismatch
Row 6: empty row
Column 'notes': empty column
```

## How it works

1. Reads the CSV and takes the first row as headers.
2. Decides which columns are numeric (based on the first filled value).
3. Checks each row. Valid rows are kept and invalid rows are logged.
4. Writes the valid rows to `output.json` and the errors to `errors.log`.
