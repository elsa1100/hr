import sqlite3
import os

# ==========================================================
# 📁 Database Path
# ==========================================================
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "hrbuddy.db"))
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# ==========================================================
# 🔗 Connect
# ==========================================================
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

print("🔍 Checking HRBuddy database structure...")

# ==========================================================
# 🗂️ JOBS TABLE
# ==========================================================
cur.execute("""
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL
)
""")

# ==========================================================
# 👥 CANDIDATES TABLE
# ==========================================================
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
    resume_text TEXT,
    reasoning TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(id)
)
""")

# ==========================================================
# 👤 USERS TABLE
# ==========================================================
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT CHECK(role IN ('HR', 'Employee', 'Candidate')) NOT NULL,
    department TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# ==========================================================
# 🧩 AUTO-UPGRADE CHECKER (safe schema evolution)
# ==========================================================
def add_column_if_missing(table, column, column_type):
    cur.execute(f"PRAGMA table_info({table})")
    existing_cols = [info[1] for info in cur.fetchall()]
    if column not in existing_cols:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {column_type}")
        print(f"🆕 Added column '{column}' to '{table}' table.")
    else:
        print(f"✔️ '{column}' already exists in '{table}'.")

# --- Candidates upgrades ---
add_column_if_missing("candidates", "resume_text", "TEXT")
add_column_if_missing("candidates", "reasoning", "TEXT")
add_column_if_missing("candidates", "created_at", "DATETIME DEFAULT CURRENT_TIMESTAMP")

# --- Users upgrades ---
add_column_if_missing("users", "department", "TEXT")
add_column_if_missing("users", "created_at", "DATETIME DEFAULT CURRENT_TIMESTAMP")

conn.commit()
conn.close()

print(f"✅ HRBuddy database verified and ready at: {DB_PATH}")
