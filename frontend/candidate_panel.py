import tkinter as tk
from tkinter import filedialog, messagebox
import sqlite3
import os

from backend.utils.file_reader import read_resume
from backend.ai.gemini_ranker import score_resume  # Gemini AI scoring function

# 🔹 مسار قاعدة البيانات الآمن
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend/db/hrbuddy.db"))

selected_files = []


def open_candidate_window():
    window = tk.Toplevel()
    window.title("Candidate Panel")
    window.geometry("650x650")

    tk.Label(window, text="Apply for a Job", font=("Arial", 16)).pack(pady=10)

    # ---------------------------
    # Job Selection
    # ---------------------------
    job_var = tk.StringVar()
    job_menu = tk.OptionMenu(window, job_var, "")
    job_menu.pack(pady=5)

    def load_jobs():
        """Loads available jobs from the database into the dropdown."""
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT id, title FROM jobs")
        jobs = cur.fetchall()
        conn.close()

        menu = job_menu["menu"]
        menu.delete(0, "end")
        for job in jobs:
            menu.add_command(label=f"{job[0]}: {job[1]}", command=tk._setit(job_var, f"{job[0]}: {job[1]}"))
        if jobs:
            job_var.set(f"{jobs[0][0]}: {jobs[0][1]}")
        else:
            job_var.set("No jobs available")

    load_jobs()

    # ---------------------------
    # Candidate Information
    # ---------------------------
    tk.Label(window, text="Your Name:").pack(pady=5)
    name_entry = tk.Entry(window, width=50)
    name_entry.pack(pady=5)

    tk.Label(window, text="Your Email:").pack(pady=5)
    email_entry = tk.Entry(window, width=50)
    email_entry.pack(pady=5)

    # ---------------------------
    # Upload Resume
    # ---------------------------
    def upload_resume():
        global selected_files
        files = filedialog.askopenfilenames(filetypes=[("Documents", "*.pdf *.docx")])
        if files:
            selected_files = files
            messagebox.showinfo("Uploaded", f"{len(files)} file(s) selected successfully!")

    tk.Button(window, text="Upload Resume(s)", command=upload_resume, width=20).pack(pady=10)

    # ---------------------------
    # Output Box
    # ---------------------------
    output_text = tk.Text(window, width=75, height=15)
    output_text.pack(pady=10)

    # ---------------------------
    # Submit Application
    # ---------------------------
    def submit_application():
        """Reads resumes, scores them, and saves applications into the database."""
        name = name_entry.get().strip()
        email = email_entry.get().strip()
        job_selected = job_var.get()

        if not name or not email:
            messagebox.showwarning("Missing Info", "Please enter your name and email.")
            return
        if not job_selected or job_selected.startswith("No jobs"):
            messagebox.showwarning("No Job", "Please select a valid job.")
            return
        if not selected_files:
            messagebox.showwarning("No Resume", "Please upload at least one resume file.")
            return

        job_id = int(job_selected.split(":")[0])

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()

        # Get job description
        cur.execute("SELECT description FROM jobs WHERE id=?", (job_id,))
        job_desc_row = cur.fetchone()
        if not job_desc_row:
            messagebox.showerror("Error", "Job not found.")
            conn.close()
            return
        job_desc = job_desc_row[0]

        results = []

        for file in selected_files:
            try:
                resume_text = read_resume(file)
                score = score_resume(resume_text, job_desc)  # Gemini AI scoring
                filename = os.path.basename(file)

                # Save candidate into DB
                cur.execute("""
                    INSERT INTO candidates (job_id, name, email, filename, filepath, score, resume_text)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (job_id, name, email, filename, file, score, resume_text))

                results.append((filename, score))
                print(f"✅ Saved {filename} for job {job_id} (Score={score:.2f})")

            except Exception as e:
                print(f"❌ Error processing {file}: {e}")
                messagebox.showerror("Error", f"Failed to process {file}: {e}")

        conn.commit()
        conn.close()

        # Sort by highest score
        results.sort(key=lambda x: x[1], reverse=True)

        # Display results
        output_text.delete("1.0", tk.END)
        for fname, score in results:
            output_text.insert(tk.END, f"{fname}: {score:.2f}\n")

        messagebox.showinfo("Success", f"Application submitted successfully for {len(results)} file(s)!")

    tk.Button(window, text="Submit Application", command=submit_application, width=20).pack(pady=10)

    print("📄 Candidate panel loaded successfully.")


# ---------------------------
# End of File
# ---------------------------
