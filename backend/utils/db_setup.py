import sqlite3
import os

# 📁 Safe path for database
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../db/hrbuddy.db"))
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# 🔗 Connect
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

print("🔍 Checking HRBuddy database structure...")

# 🧱 Jobs table
cur.execute("""
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL
)
""")

# 🧱 Candidates table (with reasoning + score)
cur.execute("""
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    filename TEXT,
    filepath TEXT,
    resume_text TEXT,
    score REAL DEFAULT 0,
    reasoning TEXT,
    FOREIGN KEY (job_id) REFERENCES jobs(id)
)
""")

# 🧱 Users table (for login system)
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT CHECK(role IN ('Candidate', 'HR', 'Employee')) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# ✅ Auto-upgrade check (if older DB missing new columns)
def add_column_if_not_exists(table, column, column_type):
    cur.execute(f"PRAGMA table_info({table})")
    columns = [info[1] for info in cur.fetchall()]
    if column not in columns:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {column_type}")
        print(f"🆕 Added missing column '{column}' to '{table}' table.")
    else:
        print(f"✔️ Column '{column}' already exists in '{table}'.")

# 🧩 Apply safe schema upgrades
add_column_if_not_exists("candidates", "score", "REAL DEFAULT 0")
add_column_if_not_exists("candidates", "reasoning", "TEXT")

# 💾 Commit and close
conn.commit()
conn.close()

print("✅ Database and all tables created/updated successfully!")
