# frontend/main.py
import tkinter as tk
from tkinter import messagebox
import sqlite3
import os
import sys

# Add project root to system path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from frontend.hr_panel import open_hr_window
from frontend.candidate_panel import open_candidate_window

# -------------------------------
# Database setup (run first!)
# -------------------------------
DB_PATH = "../db/hrbuddy.db"  # adjust path because main.py is in frontend
os.makedirs("../db", exist_ok=True)  # ensure folder exists

# If the database file exists but is corrupted, remove it
if os.path.exists(DB_PATH):
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
        conn.close()
    except sqlite3.DatabaseError:
        conn.close()
        os.remove(DB_PATH)  # delete corrupted db
        print("Corrupted database removed. A new one will be created.")

# Create a fresh database connection
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# Create jobs table if it doesn't exist
cur.execute("""
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL
)
""")

# Create candidates table if it doesn't exist
cur.execute("""
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    filepath TEXT NOT NULL,
    FOREIGN KEY (job_id) REFERENCES jobs(id)
)
""")

conn.commit()
conn.close()
print("Database and tables ready!")

# -------------------------------
# GUI setup
# -------------------------------
root = tk.Tk()
root.title("HRBuddy – Home")
root.geometry("400x200")

tk.Label(root, text="Welcome to HRBuddy!", font=("Arial", 16)).pack(pady=20)
tk.Button(root, text="I'm HR", width=20, command=open_hr_window).pack(pady=5)
tk.Button(root, text="I'm Candidate", width=20, command=open_candidate_window).pack(pady=5)

root.mainloop()
