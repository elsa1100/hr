# frontend/streamlit_app.py
# HRBuddy – Role-Based Access Portal 💼✨

import os
import streamlit as st
import importlib.util
import sqlite3
import hashlib

# ---------- Page Config ----------
st.set_page_config(
    page_title="HRBuddy – Smart Career Portal",
    page_icon="💼",
    layout="wide",
)

ACCENT = "#7B68EE"
DARK_BG = "#1E1E2E"

# ---------- CSS Styling ----------
st.markdown(f"""
    <style>
        body {{
            background: linear-gradient(135deg, #1E1E2E 0%, #2B2B3A 100%);
            color: white;
            font-family: 'Poppins', sans-serif;
        }}
        .title {{
            text-align: center;
            font-size: 42px;
            font-weight: 800;
            color: #E4E3FF;
            margin-top: 30px;
            letter-spacing: 1px;
        }}
        .subtitle {{
            text-align: center;
            font-size: 16px;
            color: #C6C5E8;
            margin-bottom: 50px;
        }}
        .login-card {{
            background: rgba(255,255,255,0.05);
            padding: 40px 50px;
            border-radius: 18px;
            box-shadow: 0 0 25px rgba(123,104,238,0.2);
            width: 430px;
            margin: auto;
            transition: all 0.3s ease-in-out;
        }}
        .login-card:hover {{
            box-shadow: 0 0 35px rgba(123,104,238,0.5);
        }}
        input, select {{
            border-radius: 8px !important;
        }}
        .footer {{
            text-align: center;
            color: #9A9ABC;
            margin-top: 40px;
            font-size: 13px;
        }}
    </style>
""", unsafe_allow_html=True)

# ---------- DB CONFIG ----------
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend/db/hrbuddy.db"))

def verify_user(email, password):
    """Check login credentials from database."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    cur.execute("SELECT name, role FROM users WHERE email=? AND password=?", (email, hashed_pw))
    result = cur.fetchone()
    conn.close()
    return result

# ---------- Helper: Load Page ----------
def load_page(file_name):
    """Dynamically load a Python file from app_pages folder."""
    page_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "app_pages", file_name))
    if os.path.exists(page_path):
        spec = importlib.util.spec_from_file_location("module", page_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    else:
        st.error(f"⚠️ Page {file_name} not found!")

# ---------- Session Setup ----------
if "show_signup" not in st.session_state:
    st.session_state.show_signup = False
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_role" not in st.session_state:
    st.session_state.user_role = None
if "user_name" not in st.session_state:
    st.session_state.user_name = None

# ---------- Router ----------
if st.session_state.show_signup:
    load_page("signup.py")
    st.stop()

if st.session_state.logged_in:
    # ✅ Redirect user based on role (case-insensitive)
    role = (st.session_state.user_role or "").lower()
    if role == "hr":
        load_page("hr_home.py")
    elif role == "employee":
        load_page("employee_home.py")
    elif role == "candidate":
        load_page("candidate_home.py")
    else:
        st.error("⚠️ Unknown role detected. Please contact admin.")
    st.stop()

# ---------- Header ----------
st.markdown('<div class="title">💼 HRBuddy</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Smart Career & HR Automation Portal</div>', unsafe_allow_html=True)

# ---------- Login Card ----------
st.markdown('<div class="login-card">', unsafe_allow_html=True)

email = st.text_input("Email Address", placeholder="Enter your email")
password = st.text_input("Password", type="password", placeholder="Enter your password")

login_clicked = st.button("Login", use_container_width=True)

# ---------- Validate Login ----------
if login_clicked:
    if not email or not password:
        st.warning("⚠️ Please enter both email and password.")
    else:
        result = verify_user(email, password)
        if result:
            name, role = result
            st.session_state.logged_in = True
            st.session_state.user_name = name
            st.session_state.user_role = role
            st.success(f"✅ Welcome back, {name}! Redirecting to your {role} dashboard...")
            st.balloons()
            st.rerun()  # modern rerun (safe for v1.32+)
        else:
            st.error("❌ Invalid credentials. Please try again or sign up.")

# ---------- Create Account Option ----------
if st.button("📝 Create a new account"):
    st.session_state.show_signup = True
    st.rerun()

# ---------- Footer ----------
st.markdown('<div class="footer">v3.0 • Powered by Gemini AI • © 2025 HRBuddy</div>', unsafe_allow_html=True)
