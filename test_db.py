import sqlite3
import os

DB_PATH = "c:/Users/Felipe/Documents/GitHub/trading-diary/backend/trading_diary.db"
print(f"Connecting to {DB_PATH}...")
try:
    conn = sqlite3.connect(DB_PATH, timeout=5)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    print("Tables:", cur.fetchall())
    conn.close()
    print("Success!")
except Exception as e:
    print(f"Error: {e}")
