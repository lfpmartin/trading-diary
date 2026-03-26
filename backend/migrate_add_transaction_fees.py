import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "trading_diary.db")

COLUMNS = [
    ("settlement_fee",   "REAL DEFAULT 0"),
    ("registration_fee", "REAL DEFAULT 0"),
    ("emoluments",       "REAL DEFAULT 0"),
    ("operational_fee",  "REAL DEFAULT 0"),
]

def run():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at: {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    
    # Check current columns in 'transactions' table
    cur.execute("PRAGMA table_info(transactions)")
    existing = {row[1] for row in cur.fetchall()}

    for col_name, col_type in COLUMNS:
        if col_name not in existing:
            # Check if this column name is already in the DB from a different attempt
            try:
                cur.execute(f"ALTER TABLE transactions ADD COLUMN {col_name} {col_type}")
                print(f"  [+] Added column to transactions: {col_name}")
            except Exception as e:
                print(f"  [!] Failed to add {col_name}: {e}")
        else:
            print(f"  [ ] Already exists in transitions: {col_name}")

    conn.commit()
    conn.close()
    print("\nMigration complete.")

if __name__ == "__main__":
    run()
