"""
load_db.py
Loads the CSVs in data/raw/ into a DuckDB database file: db/je.duckdb
The answer key is deliberately NOT loaded.

Run from the je-testing folder:  python scripts/load_db.py
"""

from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB_PATH = ROOT / "db" / "je.duckdb"

# Explicit column types, so dates are dates and money is exact decimal (never float)
TABLES = {
    "chart_of_accounts": {"account_id": "INTEGER", "account_name": "VARCHAR",
                          "account_type": "VARCHAR", "normal_balance": "VARCHAR"},
    "users": {"user_id": "VARCHAR", "full_name": "VARCHAR", "department": "VARCHAR",
              "role": "VARCHAR", "approval_limit": "DECIMAL(14,2)",
              "hire_date": "DATE", "termination_date": "DATE"},
    "role_account_access": {"role": "VARCHAR", "account_id": "INTEGER"},
    "holidays": {"holiday_date": "DATE", "holiday_name": "VARCHAR"},
    "trial_balance": {"account_id": "INTEGER", "opening_balance": "DECIMAL(14,2)",
                      "ending_balance": "DECIMAL(14,2)"},
    "gl_lines": {"je_id": "INTEGER", "line_no": "INTEGER", "posting_date": "DATE",
                 "entry_timestamp": "TIMESTAMP", "account_id": "INTEGER",
                 "debit": "DECIMAL(14,2)", "credit": "DECIMAL(14,2)", "description": "VARCHAR",
                 "source": "VARCHAR", "entered_by": "VARCHAR", "approved_by": "VARCHAR"},
}

DB_PATH.parent.mkdir(exist_ok=True)
con = duckdb.connect(str(DB_PATH))

for table, columns in TABLES.items():
    csv_file = (RAW / f"{table}.csv").as_posix()
    con.execute(f"""
        CREATE OR REPLACE TABLE {table} AS
        SELECT * FROM read_csv('{csv_file}', header = true, columns = {columns})
    """)
    rows = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table:<22} {rows:>7,} rows")

con.close()
print(f"\nDatabase saved to {DB_PATH.relative_to(ROOT)}")
