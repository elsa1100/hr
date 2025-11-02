import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import pandas as pd
import google.generativeai as genai
import os
import io
import csv

# 🔑 Configure Gemini API
genai.configure(api_key="AIzaSyA-KFwfw6xY6_mOOFbXt5e7LWy6jGdH-Z4")
try:
    model = genai.GenerativeModel("models/gemini-2.5-flash")
except Exception:
    model = genai.GenerativeModel("models/gemini-2.5-pro")

# 🌟 Rank Candidates Function
def rank_candidates():
    job_title = title_entry.get().strip()
    job_desc = desc_text.get("1.0", tk.END).strip()

    if not job_title or not job_desc:
        messagebox.showwarning("Input Error", "Please enter a job title and description.")
        return

    if not hasattr(window, "csv_path") or not window.csv_path:
        messagebox.showwarning("Missing File", "Please upload a CSV file with candidates.")
        return

    # Load candidates
    df = pd.read_csv(window.csv_path)
    if df.empty:
        messagebox.showerror("CSV Error", "The uploaded CSV is empty or invalid.")
        return

    prompt = f"""
    You are an HR AI assistant. Rank candidates for this job:
    Title: {job_title}
    Description: {job_desc}

    Candidates (CSV):
    {df.to_csv(index=False)}

    Return output in CSV format with these columns: name,score,reasoning.
    """

    try:
        result = model.generate_content(prompt)
        text_output = result.text.strip()

        # Parse Gemini CSV output
        reader = csv.DictReader(io.StringIO(text_output))
        rows = list(reader)

        if not rows:
            messagebox.showwarning("Output Error", "No valid data returned by Gemini.")
            return

        # Clear old table
        for i in table.get_children():
            table.delete(i)

        # Insert new rows into table
        for row in rows:
            name = row.get("name", "").strip()
            score = int(row.get("score", "0").strip())
            reasoning = row.get("reasoning", "").strip()

            color = ""
            if score >= 85:
                color = "#C8E6C9"  # light green
            elif score >= 50:
                color = "#FFF9C4"  # light yellow
            else:
                color = "#FFCDD2"  # light red

            table.insert("", "end", values=(name, score, reasoning), tags=("colored",))
            table.tag_configure("colored", background=color)

    except Exception as e:
        messagebox.showerror("Error", str(e))

# 📂 Upload CSV
def upload_csv():
    file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
    if file_path:
        window.csv_path = file_path
        csv_label.config(text=f"✅ File selected: {os.path.basename(file_path)}")

# 🪟 GUI Setup
window = tk.Tk()
window.title("HRBuddy (Gemini 2.5 Edition)")
window.geometry("950x700")

tk.Label(window, text="Job Title:").pack(pady=5)
title_entry = tk.Entry(window, width=90)
title_entry.pack(pady=5)

tk.Label(window, text="Job Description:").pack(pady=5)
desc_text = scrolledtext.ScrolledText(window, width=90, height=10)
desc_text.pack(pady=5)

tk.Button(window, text="Upload Candidates CSV", command=upload_csv, bg="#BBDEFB").pack(pady=5)
csv_label = tk.Label(window, text="No file selected")
csv_label.pack()

tk.Button(window, text="Rank Candidates", command=rank_candidates, bg="#C8E6C9").pack(pady=10)

# 📊 Table for Results
columns = ("Name", "Score", "Reasoning")
table = ttk.Treeview(window, columns=columns, show="headings", height=15)
for col in columns:
    table.heading(col, text=col)
    table.column(col, width=250 if col != "Reasoning" else 500)

table.pack(pady=10, fill="both", expand=True)

window.mainloop()
