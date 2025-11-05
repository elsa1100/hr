import streamlit as st
import sqlite3
import os
import re
import hashlib
from PyPDF2 import PdfReader
from docx import Document

st.set_page_config(page_title="Candidate Profile | HRBuddy", layout="wide")

# ---------- Styling ----------
st.markdown("""
    <style>
        [data-testid="stSidebar"], [data-testid="stSidebarNav"], [data-testid="collapsedControl"] {
            display: none;
        }
        body {
            background: #F7F7FA;
            font-family: 'Poppins', sans-serif;
        }
        .header {
            text-align: center;
            margin-top: 30px;
            color: #4B0082;
            font-weight: 800;
            font-size: 36px;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown("<div class='header'>Candidate Profile</div>", unsafe_allow_html=True)

# ---------- DB ----------
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../hrbuddy.db"))
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# ---------- Helpers ----------
def extract_text(file):
    text = ""
    if file.name.lower().endswith(".pdf"):
        reader = PdfReader(file)
        for p in reader.pages:
            text += p.extract_text() or ""
    elif file.name.lower().endswith(".docx"):
        doc = Document(file)
        for p in doc.paragraphs:
            text += p.text + " "
    return text

def parse_resume(text):
    out = {}
    email = re.search(r'[\w\.-]+@[\w\.-]+', text)
    out["email"] = email.group(0) if email else ""
    edu = re.search(r"(Bachelor|Master|PhD|Diploma|High School)", text, re.I)
    out["education"] = edu.group(0) if edu else ""
    exp = re.search(r"(\d+)\s*(years?|yrs?)", text, re.I)
    out["experience"] = exp.group(0) if exp else ""
    return out

# ---------- Upload ----------
uploaded = st.file_uploader("📎 Upload Your Resume (PDF or DOCX)", type=["pdf", "docx"])
data = {}
if uploaded:
    text = extract_text(uploaded)
    data = parse_resume(text)
    st.success("✅ Resume parsed successfully!")

# ---------- Form ----------
with st.form("profile_form"):
    email = st.text_input("Email", data.get("email", ""))
    password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm Password", type="password")
    name = st.text_input("Full Name")
    headline = st.text_input("Headline / Title")
    experience = st.text_input("Experience", data.get("experience", ""))
    location = st.text_input("Location")
    education = st.text_input("Education", data.get("education", ""))
    skills = st.text_area("Skills (comma-separated)")
    certifications = st.text_area("Certifications (comma-separated)")
    industry = st.text_area("Industry / Bio")

    submit = st.form_submit_button("💾 Save Profile")

if submit:
    # ✅ Validation
    if not all([email, password, name]):
        st.warning("⚠️ Please fill in required fields (Email, Password, Name).")
    elif password != confirm_password:
        st.warning("⚠️ Passwords do not match.")
    elif not re.match(r"[^@]+@[^@]+\.[^@]+", email or ""):
        st.warning("⚠️ Please enter a valid email address.")
    else:
        # Save resume
        resume_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/uploads"))
        os.makedirs(resume_dir, exist_ok=True)
        resume_path = ""
        if uploaded:
            safe_name = re.sub(r'[^a-zA-Z0-9_.-]', '_', uploaded.name)
            resume_path = os.path.join(resume_dir, safe_name)
            with open(resume_path, "wb") as f:
                f.write(uploaded.getbuffer())

        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        # ---------- Save to DB ----------
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            skills TEXT,
            experience TEXT,
            education TEXT,
            headline TEXT,
            location TEXT,
            level TEXT,
            certifications TEXT,
            industry TEXT,
            resume_path TEXT,
            score REAL
        )
        """)

        cur.execute("SELECT id FROM candidates WHERE email=?", (email,))
        if cur.fetchone():
            cur.execute("""
                UPDATE candidates
                SET name=?, password=?, headline=?, experience=?, location=?, education=?,
                    skills=?, certifications=?, industry=?, resume_path=?
                WHERE email=?
            """, (name, hashed_password, headline, experience, location, education,
                  skills, certifications, industry, resume_path, email))
            st.info("📝 Profile updated successfully!")
        else:
            cur.execute("""
                INSERT INTO candidates (name, email, password, headline, experience, location,
                                        education, skills, certifications, industry, resume_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (name, email, hashed_password, headline, experience, location,
                  education, skills, certifications, industry, resume_path))
            st.success("✅ Profile created successfully!")

        conn.commit()
        conn.close()

        # ---------- Save Session ----------
        st.session_state["user_email"] = email
        st.session_state["user_name"] = name
        st.session_state["logged_in"] = True

        st.balloons()
        st.switch_page("pages/candidate_dashboard.py")
