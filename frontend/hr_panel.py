import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import sqlite3
import webbrowser
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


from backend.utils.file_reader import read_resume
from frontend.candidate_panel import score_resume

# -------------------------------------------------------
# DATABASE CONNECTION
# -------------------------------------------------------
DB_PATH = "hrbuddy.db"

def fetch_candidates():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email, resume_path FROM candidates")
    candidates = cursor.fetchall()
    conn.close()
    return candidates


# -------------------------------------------------------
# MAIN WINDOW
# -------------------------------------------------------
def open_hr_window():
    window = tk.Tk()
    window.title("HRBuddy – AI Resume Ranking")
    window.geometry("950x700")
    window.configure(bg="#F9FAFB")

    style = ttk.Style()
    style.theme_use("clam")

    # Accent colors
    ACCENT_COLOR = "#7B68EE"
    FONT_MAIN = ("Segoe UI", 11)
    FONT_TITLE = ("Segoe UI", 16, "bold")

    # ---------------------- HEADER ----------------------
    header = tk.Label(
        window,
        text="AI Resume Ranking",
        font=FONT_TITLE,
        fg=ACCENT_COLOR,
        bg="#F9FAFB",
    )
    header.pack(pady=20)

    # ---------------------- INPUT FRAME ----------------------
    input_frame = ttk.Frame(window)
    input_frame.pack(pady=10)

    ttk.Label(input_frame, text="Job Title:", font=FONT_MAIN).grid(
        row=0, column=0, sticky="w", pady=5
    )
    job_title_entry = ttk.Entry(input_frame, width=60)
    job_title_entry.grid(row=0, column=1, padx=10, pady=5)

    ttk.Label(input_frame, text="Job Description:", font=FONT_MAIN).grid(
        row=1, column=0, sticky="nw", pady=5
    )
    job_desc_text = scrolledtext.ScrolledText(
        input_frame, width=60, height=8, wrap=tk.WORD, font=("Segoe UI", 10)
    )
    job_desc_text.grid(row=1, column=1, padx=10, pady=5)

    # ---------------------- RANK BUTTON ----------------------
    def rank_candidates():
        job_title = job_title_entry.get().strip()
        job_description = job_desc_text.get("1.0", tk.END).strip()

        if not job_title or not job_description:
            messagebox.showwarning("Missing Info", "Please enter both job title and description.")
            return

        candidates = fetch_candidates()
        if not candidates:
            messagebox.showinfo("No Candidates", "No candidates found in database.")
            return

        ranked = []
        for cid, name, email, resume_path in candidates:
            try:
                resume_text = read_resume(resume_path)
                score, matched_skills = score_resume(resume_text, job_description)
                ranked.append((name, email, score, matched_skills, resume_path))
            except Exception as e:
                print(f"Error scoring {name}: {e}")

        ranked.sort(key=lambda x: x[2], reverse=True)
        display_results(ranked)

    ttk.Button(
        window,
        text="Rank Candidates",
        command=rank_candidates,
        style="Accent.TButton",
    ).pack(pady=15)

    # ---------------------- RESULTS FRAME ----------------------
    result_frame = ttk.Frame(window)
    result_frame.pack(fill="both", expand=True, padx=30, pady=10)

    canvas = tk.Canvas(result_frame, bg="#F9FAFB", highlightthickness=0)
    scrollbar = ttk.Scrollbar(result_frame, orient="vertical", command=canvas.yview)
    scrollable_frame = ttk.Frame(canvas)

    scrollable_frame.bind(
        "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # ---------------------- DISPLAY RESULTS ----------------------
    def display_results(ranked_list):
        for widget in scrollable_frame.winfo_children():
            widget.destroy()

        if not ranked_list:
            tk.Label(
                scrollable_frame,
                text="No candidates matched this job description.",
                bg="#F9FAFB",
                font=FONT_MAIN,
                fg="gray",
            ).pack(pady=10)
            return

        for name, email, score, skills, resume_path in ranked_list:
            card = tk.Frame(scrollable_frame, bg="white", bd=1, relief="solid")
            card.pack(fill="x", pady=8, padx=5)

            # Candidate name
            tk.Label(card, text=name, font=("Segoe UI", 12, "bold"), bg="white").pack(
                anchor="w", padx=15, pady=3
            )

            # Email
            tk.Label(card, text=email, font=("Segoe UI", 10), fg="gray", bg="white").pack(
                anchor="w", padx=15
            )

            # Match score
            tk.Label(card, text=f"Match Score: {score:.0f}%", bg="white", font=FONT_MAIN).pack(
                anchor="w", padx=15, pady=(5, 0)
            )
            score_bar = ttk.Progressbar(card, length=400, value=score)
            score_bar.pack(anchor="w", padx=15, pady=5)

            # Skills
            skills_text = ", ".join(skills) if isinstance(skills, list) else str(skills)
            tk.Label(
                card,
                text=f"Matched Skills: {skills_text}",
                bg="white",
                font=("Segoe UI", 10),
                fg="#555",
                wraplength=700,
                justify="left",
            ).pack(anchor="w", padx=15, pady=5)

            # View Resume
            def open_resume(path=resume_path):
                try:
                    webbrowser.open(path)
                except:
                    messagebox.showerror("Error", f"Could not open {path}")

            ttk.Button(card, text="View Resume", command=open_resume).pack(
                anchor="e", padx=15, pady=5
            )

    # Tkinter Styles
    style.configure("Accent.TButton", background=ACCENT_COLOR, foreground="white", font=FONT_MAIN)
    style.map("Accent.TButton", background=[("active", "#6A5ACD")])

    window.mainloop()


# -------------------------------------------------------
# ENTRY POINT
# -------------------------------------------------------
if __name__ == "__main__":
    open_hr_window()
