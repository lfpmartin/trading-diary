"""
One-time migration: adds new columns to import_logs table.

Run once with:
    cd backend
    python migrate_add_import_log_fields.py
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "trading_diary.db")

COLUMNS = [
    ("uploaded_by",   "TEXT"),
    ("account_id",    "TEXT"),
    ("trade_date",    "DATETIME"),
    ("note_number",   "TEXT"),
    ("broker_name",   "TEXT"),
    ("final_balance", "REAL"),
    ("balance_dc",    "TEXT"),
]

def run():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at: {DB_PATH}")
        print("Start the backend once first so SQLAlchemy creates the tables, then re-run this script.")
        return

    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    cur.execute("PRAGMA table_info(import_logs)")
    existing = {row[1] for row in cur.fetchall()}

    for col_name, col_type in COLUMNS:
        if col_name not in existing:
            cur.execute(f"ALTER TABLE import_logs ADD COLUMN {col_name} {col_type}")
            print(f"  [+] Added column: {col_name} ({col_type})")
        else:
            print(f"  [ ] Already exists: {col_name}")

    conn.commit()
    conn.close()
    print("\nMigration complete.")

if __name__ == "__main__":
    run()
