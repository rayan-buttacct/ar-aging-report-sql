"""
load_db.py
Loads the CSVs in data/raw/ into a SQLite database file: db/ridgeline_gl.db
Open that file in DB Browser for SQLite. The answer key is deliberately NOT loaded.

Uses only Python's standard library.
Run from the je-testing folder:  python scripts/load_db.py
"""

import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB_PATH = ROOT / "db" / "ridgeline_gl.db"

# SQLite has no date or exact-decimal type:
#   dates are TEXT in YYYY-MM-DD form (they still sort and compare correctly)
#   money is REAL, so round totals to 2 decimals before comparing them
TABLES = {
    "chart_of_accounts": "account_id INTEGER, account_name TEXT, account_type TEXT, normal_balance TEXT",
    "users": "user_id TEXT, full_name TEXT, department TEXT, role TEXT, approval_limit REAL, "
             "hire_date TEXT, termination_date TEXT",
    "role_account_access": "role TEXT, account_id INTEGER",
    "holidays": "holiday_date TEXT, holiday_name TEXT",
    "trial_balance": "account_id INTEGER, opening_balance REAL, ending_balance REAL",
    "gl_lines": "je_id INTEGER, line_no INTEGER, posting_date TEXT, entry_timestamp TEXT, "
                "account_id INTEGER, debit REAL, credit REAL, description TEXT, source TEXT, "
                "entered_by TEXT, approved_by TEXT",
}

DB_PATH.parent.mkdir(exist_ok=True)
DB_PATH.unlink(missing_ok=True)  # start fresh each time
con = sqlite3.connect(DB_PATH)

for table, columns in TABLES.items():
    con.execute(f"CREATE TABLE {table} ({columns})")
    with open(RAW / f"{table}.csv", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [[value if value != "" else None for value in row] for row in reader]  # blank -> NULL
    marks = ", ".join("?" for _ in header)
    con.executemany(f"INSERT INTO {table} ({', '.join(header)}) VALUES ({marks})", rows)
    print(f"{table:<22} {len(rows):>7,} rows")

con.commit()
con.close()
print(f"\nDatabase saved to {DB_PATH.relative_to(ROOT)}")
