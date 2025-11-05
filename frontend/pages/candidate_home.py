# frontend/app_pages/candidate_home.py
import os
import sqlite3
import streamlit as st
from backend.utils.file_reader import read_resume  # ✅ correct helper
from app_pages.chatbot import render_chatbot  # chatbot file you already have

# ---------- Database ----------
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/db/hrbuddy.db"))


# ---------- Sidebar ----------
def set_sidebar(role, name):
    st.sidebar.markdown(f"### 👤 {name}")
    st.sidebar.markdown(f"**Role:** {role}")
    st.sidebar.markdown("---")

    pages = ["🏢 Job Listings", "📋 My Applications", "📤 Apply for Job", "💬 Chatbot", "⚙️ Settings", "🚪 Logout"]
    choice = st.sidebar.radio("Navigation", pages, label_visibility="collapsed")
    return choice


# ---------- Logout ----------
def handle_logout():
    st.session_state.logged_in = False
    st.session_state.user_role = None
    st.session_state.user_name = None
    st.success("✅ You have been logged out.")
    st.rerun()


# ---------- Apply for a Job ----------
def apply_for_job():
    st.title("💼 Apply for a Job")
    st.caption("Upload your resume and apply directly to open positions.")

    conn = sqlite3.connect(DB_PATH)
    jobs = [row[0] for row in conn.execute("SELECT title FROM jobs").fetchall()]
    conn.close()

    if not jobs:
        st.warning("⚠️ No job postings available right now.")
        return

    job_title = st.selectbox("Select a Job", jobs)
    name = st.text_input("Full Name", st.session_state.get("user_name", ""))
    email = st.text_input("Email", st.session_state.get("user_email", ""))

    uploaded = st.file_uploader("Upload Resume (PDF, DOCX, PNG, JPG)", type=["pdf", "docx", "png", "jpg", "jpeg"])

    if st.button("Submit Application", use_container_width=True):
        if not (uploaded and name and email and job_title):
            st.warning("⚠️ Please fill in all fields.")
            return

        # 📁 Save uploaded file
        folder = os.path.abspath(os.path.join("backend", "uploads"))
        os.makedirs(folder, exist_ok=True)
        file_path = os.path.join(folder, uploaded.name)

        with open(file_path, "wb") as f:
            f.write(uploaded.getbuffer())

        # 🧠 Extract text
        resume_text = read_resume(file_path)

        # 💾 Store in DB
        conn = sqlite3.connect(DB_PATH)
        job_id = conn.execute("SELECT id FROM jobs WHERE title=?", (job_title,)).fetchone()[0]
        conn.execute("""
            INSERT INTO candidates (job_id, name, email, filename, filepath, resume_text)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (job_id, name, email, uploaded.name, file_path, resume_text))
        conn.commit()
        conn.close()

        st.success("✅ Application submitted successfully!")
        st.balloons()


# ---------- Candidate Home ----------
def render_candidate_home():
    st.markdown("<h2 style='color:#E4E3FF;'>🎯 Candidate Dashboard</h2>", unsafe_allow_html=True)
    choice = set_sidebar("Candidate", st.session_state.get("user_name", "User"))

    if "Job Listings" in choice:
        st.title("🏢 Available Jobs")
        st.write("Explore and apply for jobs below.")
        apply_for_job()

    elif "My Applications" in choice:
        st.title("📋 My Applications")
        conn = sqlite3.connect(DB_PATH)
        df = conn.execute("SELECT name, email, score FROM candidates").fetchall()
        conn.close()
        if df:
            st.dataframe(df, width='stretch')
        else:
            st.info("No applications yet.")

    elif "Apply" in choice:
        apply_for_job()

    elif "Chatbot" in choice:
        render_chatbot(role="Candidate")

    elif "Settings" in choice:
        st.title("⚙️ Profile Settings")
        st.write("Manage your information and notifications.")

    elif "Logout" in choice:
        handle_logout()


# ---------- Auto-Render ----------
render_candidate_home()
