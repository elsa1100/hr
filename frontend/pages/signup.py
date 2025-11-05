import sqlite3
import os
import hashlib
import streamlit as st
import time

# ---------- DB Connection ----------
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/db/hrbuddy.db"))

def create_user(name, email, password, role):
    """Insert a new user into the users table."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (?, ?, ?, ?)
        """, (name, email, password, role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# ---------- PAGE STYLING ----------
st.set_page_config(page_title="Sign Up - HRBuddy", page_icon="💼", layout="centered")

st.markdown("""
    <style>
        .title { text-align:center; font-size:40px; font-weight:800; color:#E4E3FF; margin-bottom:10px; }
        .subtitle { text-align:center; font-size:16px; color:#BEBEF5; margin-bottom:35px; }
        .card {
            background: rgba(255,255,255,0.07);
            backdrop-filter: blur(20px);
            padding: 40px 50px;
            border-radius: 22px;
            box-shadow: 0 0 25px rgba(123,104,238,0.3);
            width: 420px;
            margin: auto;
        }
        input, select, textarea {
            background-color: rgba(255,255,255,0.08) !important;
            color: white !important;
            border-radius: 8px !important;
            border: 1px solid #7B68EE44 !important;
        }
        input:focus, select:focus {
            border-color: #9A86FD !important;
            box-shadow: 0 0 10px #7B68EE66 !important;
        }
        .btn {
            width:100%;
            background: linear-gradient(145deg, #7B68EE, #9A86FD);
            border:none;
            padding:14px;
            color:white;
            font-size:17px;
            border-radius:12px;
            cursor:pointer;
            font-weight:600;
            transition: all 0.3s ease;
        }
        .btn:hover { transform:scale(1.02); background:linear-gradient(145deg,#9A86FD,#7B68EE); }
        .link { color:#BEBEF5; text-align:center; margin-top:20px; }
        .link a { color:#9A86FD; font-weight:600; text-decoration:none; }
        .link a:hover { text-decoration:underline; color:#C7B8FF; }
    </style>
""", unsafe_allow_html=True)

# ---------- UI ----------
st.markdown('<div class="title">Create Your HRBuddy Account</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Join the smart HR experience 💜</div>', unsafe_allow_html=True)
st.markdown('<div class="card">', unsafe_allow_html=True)

name = st.text_input("Full Name")
email = st.text_input("Email")
password = st.text_input("Password", type="password")
role = st.selectbox("I am a:", ["Candidate", "HR", "Employee"])

if st.button("Sign Up", type="primary", use_container_width=True):
    if not name or not email or not password:
        st.warning("⚠️ Please fill all fields.")
    else:
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        success = create_user(name, email, hashed_pw, role)

        if success:
            st.success("✅ Account created successfully! Redirecting to login page...")
            st.balloons()
            time.sleep(1.5)
            try:
                st.switch_page("pages/login.py")  # ✅ navigate to login page
            except Exception:
                st.switch_page("frontend/pages/login.py")
        else:
            st.error("❌ Email already exists. Try logging in instead.")
            time.sleep(1)
            try:
                st.switch_page("pages/login.py")
            except Exception:
                st.switch_page("frontend/pages/login.py")

st.markdown('</div>', unsafe_allow_html=True)

# ---------- Back to Login Button ----------
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if st.button("⬅️ Back to Login", use_container_width=True):
        try:
            st.switch_page("pages/login.py")  # ✅ direct navigation
        except Exception:
            st.switch_page("frontend/pages/login.py")
