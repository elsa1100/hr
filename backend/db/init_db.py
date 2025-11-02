import sqlite3
import os

# ✅ Use main HRBuddy database in the root directory
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../hrbuddy.db"))

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# ✅ Create tables if they don't exist
cur.execute("""
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER,
    name TEXT,
    email TEXT,
    skills TEXT,
    experience TEXT,
    education TEXT,
    resume_path TEXT,
    score REAL,
    FOREIGN KEY (job_id) REFERENCES jobs(id)
)
""")

conn.commit()
conn.close()
print(f"✅ Tables created successfully in {DB_PATH}")
