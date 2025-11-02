import sqlite3
import pandas as pd

DB_PATH = "hrbuddy.db"
CSV_PATH = "frontend/data.csv"

# Read CSV
df = pd.read_csv(CSV_PATH)

# Connect to database
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# Insert each row
for _, row in df.iterrows():
    cur.execute("""
        INSERT INTO candidates (name, skills, experience, education)
        VALUES (?, ?, ?, ?)
    """, (row['name'], row['skills'], row['experience'], row['education']))

conn.commit()
conn.close()

print("✅ Imported candidates from data.csv successfully!")
