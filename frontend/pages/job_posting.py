import os
import sqlite3
import streamlit as st
from pages.layout_utils import handle_logout
from pages.chatbot import render_chatbot
from pages.job_listing import render_job_listing

ACCENT = "#7B68EE"
# Hide Streamlit’s default sidebar nav to prevent duplicates
st.markdown("""
    <style>
        section[data-testid="stSidebarNav"], div[data-testid="stSidebarNav"] {
            display: none !important;
        }
    </style>
""", unsafe_allow_html=True)

# ==========================================================
# 💼 HRBuddy – Post Job Page (with HR Sidebar)
# ==========================================================

st.set_page_config(
    page_title="HRBuddy – Post Job",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Database Path ----------
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/db/hrbuddy.db"))


# ---------- Database Helpers ----------
def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def ensure_tables():
    conn = connect_db()
    cur = conn.cursor()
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

def insert_job(title, description):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO jobs (title, description) VALUES (?, ?)", (title, description))
    conn.commit()
    conn.close()

def fetch_jobs():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM jobs ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows

# ✅ Create tables if missing
ensure_tables()


# ==========================================================
# 🎨 SIDEBAR (same as HR HOME)
# ==========================================================
st.markdown(f"""
    <style>
        [data-testid="stSidebar"] {{
            background-color: white !important;
            border-right: 1px solid #eee;
            padding-top: 20px;
        }}
        .sidebar-header {{
            text-align: center;
            margin-bottom: 25px;
        }}
        .sidebar-logo {{
            width: 100px;
            border-radius: 12px;
            margin-bottom: 8px;
        }}
        .sidebar-title {{
            color: black !important;
            font-weight: 800;
            font-size: 20px;
            margin-bottom: 3px;
        }}
        .sidebar-sub {{
            color: #555 !important;
            font-size: 13px;
            margin-bottom: 10px;
        }}
        div[data-testid="stSidebar"] button {{
            all: unset;
            width: 90% !important;
            text-align: center;
            background-color: white !important;
            color: black !important;
            font-size: 15px !important;
            font-weight: 500 !important;
            border: 1px solid #ddd !important;
            border-radius: 10px !important;
            margin: 6px auto !important;
            padding: 10px 0 !important;
            cursor: pointer;
            transition: all 0.25s ease-in-out !important;
        }}
        div[data-testid="stSidebar"] button:hover {{
            background-color: #f4f3fe !important;
            border-color: {ACCENT} !important;
            color: {ACCENT} !important;
        }}
        div[data-testid="stSidebar"] button.active {{
            background-color: #f4f3fe !important;
            border-color: {ACCENT} !important;
            color: {ACCENT} !important;
            font-weight: 700 !important;
        }}
        .logged {{
            background-color: #fafafa !important;
            border-radius: 10px !important;
            padding: 12px !important;
            text-align: center !important;
            font-size: 13px !important;
            color: #333 !important;
            margin-top: 15px !important;
        }}
        .sidebar-footer {{
            text-align: center !important;
            color: #777 !important;
            font-size: 12px !important;
            margin-top: 40px !important;
        }}
    </style>
""", unsafe_allow_html=True)

# ---------- Sidebar Header ----------
logo_path = os.path.join(os.path.dirname(__file__), "accl.png")

with st.sidebar:
    if os.path.exists(logo_path):
        st.image(logo_path, width=100)
    else:
        st.warning("⚠️ Logo not found in this folder")

    st.markdown("""
        <div class="sidebar-header">
            <div class="sidebar-title">HRBuddy</div>
            <div class="sidebar-sub">Smart HR Assistant</div>
        </div>
    """, unsafe_allow_html=True)

st.sidebar.markdown("---")

# ---------- Sidebar Navigation ----------
pages = [
    "Dashboard",
    "Post Job",
    "Job Listings",
    "Candidates",
    "HR Chatbot",
    "Employee"
]

if "hr_page" not in st.session_state:
    st.session_state["hr_page"] = "Post Job"

for page in pages:
    is_active = st.session_state["hr_page"] == page
    if st.sidebar.button(page, key=f"nav_{page}", use_container_width=True):
        st.session_state["hr_page"] = page
        if page == "Dashboard":
            st.switch_page("pages/hr_home.py")
        elif page == "Job Listings":
            st.switch_page("pages/job_listing.py")
        elif page == "HR Chatbot":
            st.switch_page("pages/chatbot.py")
        elif page == "Post Job":
            st.rerun()

    if is_active:
        st.markdown(f"""
            <style>
                div[data-testid="stSidebar"] button[key="nav_{page}"] {{
                    background-color: #f4f3fe !important;
                    border-color: {ACCENT} !important;
                    color: {ACCENT} !important;
                    font-weight: 700 !important;
                }}
            </style>
        """, unsafe_allow_html=True)

# ---------- Sidebar Footer ----------

user_name = st.session_state.get("user_name", "HR Admin")
st.sidebar.markdown(f"""
    <div class='logged'>
        Logged in as <br><b>{user_name}</b>
    </div>
""", unsafe_allow_html=True)

if st.sidebar.button("Logout", key="logout", use_container_width=True):
    handle_logout()

st.sidebar.markdown("<div class='sidebar-footer'>© 2025 HRBuddy</div>", unsafe_allow_html=True)


# ==========================================================
# 🧾 JOB POSTING UI
# ==========================================================
st.title("📝 Post a New Job")
st.caption("Fill out the form below to create a new job opening.")

with st.form("job_form", clear_on_submit=True):
    title = st.text_input("Job Title", placeholder="e.g. Data Scientist")
    description = st.text_area("Job Description", height=160, placeholder="Write the main responsibilities and requirements here...")
    submitted = st.form_submit_button("Post Job")

    if submitted:
        if not title or not description:
            st.warning("⚠️ Please fill in both title and description.")
        else:
            insert_job(title, description)
            st.success(f"✅ Job '{title}' has been posted successfully!")

st.markdown("---")
st.subheader("📋 Current Job Listings")

jobs = fetch_jobs()
if not jobs:
    st.info("No job postings yet. Add your first job above 👆")
else:
    for job in jobs:
        st.markdown(f"""
            <div style='background:#f9f9ff;padding:15px;border-radius:10px;margin-bottom:10px;
            border:1px solid #eae9f7'>
                <b style='color:{ACCENT}'>{job['title']}</b><br>
                <span style='color:#444'>{job['description']}</span>
            </div>
        """, unsafe_allow_html=True)
