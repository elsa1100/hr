import sqlite3
conn = sqlite3.connect("hrbuddy.db")
cur = conn.cursor()

print("📋 Tables:")
for (name,) in cur.execute("SELECT name FROM sqlite_master WHERE type='table'"):
    print(" -", name)

print("\n📋 Columns in 'candidates':")
for row in cur.execute("PRAGMA table_info(candidates)"):
    print(row)

conn.close()
