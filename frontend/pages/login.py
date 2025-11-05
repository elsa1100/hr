import streamlit as st
import os, sqlite3, hashlib, time

# ---------- Page Config ----------
st.set_page_config(
    page_title="HRBuddy Login",
    page_icon="🔑",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------- CSS Styling ----------
st.markdown("""
    <style>
        [data-testid="stSidebar"], [data-testid="stSidebarNav"], [data-testid="collapsedControl"] {
            display: none;
        }
        body {
            background: linear-gradient(135deg, #1E1E2E 0%, #2B2B3A 100%);
            color: white;
            font-family: 'Poppins', sans-serif;
        }
        .title {
            text-align: center;
            font-size: 46px;
            font-weight: 800;
            color: #E4E3FF;
            margin-top: 30px;
        }
        .subtitle {
            text-align: center;
            font-size: 16px;
            color: #C6C5E8;
            margin-bottom: 50px;
        }
        .login-card {
            background: rgba(255,255,255,0.05);
            padding: 40px 50px;
            border-radius: 18px;
            box-shadow: 0 0 25px rgba(123,104,238,0.2);
            width: 430px;
            margin: auto;
            margin-top: 10vh;
            transition: all 0.3s ease-in-out;
        }
        .login-card:hover {
            box-shadow: 0 0 35px rgba(123,104,238,0.5);
        }
        .stTextInput > div > div > input {
            border-radius: 8px !important;
        }
        .footer {
            text-align: center;
            color: #9A9ABC;
            margin-top: 40px;
            font-size: 13px;
        }
        .back-btn, .signup-btn {
            display: flex;
            justify-content: center;
            margin-top: 20px;
        }
        .back-btn button, .signup-btn button {
            background-color: transparent;
            border: 2px solid white;
            color: white;
            border-radius: 50px;
            padding: 10px 35px;
            font-size: 16px;
            transition: 0.3s;
        }
        .back-btn button:hover, .signup-btn button:hover {
            background-color: white;
            color: black;
        }
    </style>
""", unsafe_allow_html=True)


# ---------- Database ----------
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/db/hrbuddy.db"))

def verify_user(email, password):
    """Check login credentials from database."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    cur.execute("SELECT name, role FROM users WHERE email=? AND password=?", (email, hashed_pw))
    result = cur.fetchone()
    conn.close()
    return result


# ---------- Session Setup ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_role" not in st.session_state:
    st.session_state.user_role = None
if "user_name" not in st.session_state:
    st.session_state.user_name = None


# ---------- Header ----------
st.markdown('<div class="title">💼 HRBuddy Login</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Welcome back! Please log in to continue.</div>', unsafe_allow_html=True)

# ---------- Login Card ----------
st.markdown('<div class="login-card">', unsafe_allow_html=True)
email = st.text_input("Email Address", placeholder="Enter your email")
password = st.text_input("Password", type="password", placeholder="Enter your password")

login_clicked = st.button("Login", use_container_width=True)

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

            # ✅ Role-based navigation
            role = (role or "").strip().lower()
            if role == "hr":
                st.switch_page("pages/hr_home.py")
            elif role == "employee":
                st.switch_page("pages/employee_home.py")
            elif role == "candidate":
                st.switch_page("pages/candidate_home.py")
            else:
                st.error("⚠️ Unknown role. Please contact your system admin.")
        else:
            st.error("❌ Invalid credentials. It looks like you don’t have an account yet.")
            with st.spinner("Redirecting you to the Sign Up page..."):
                time.sleep(2)
                st.switch_page("pages/signup.py")

st.markdown('</div>', unsafe_allow_html=True)


# ---------- Optional: Manual Sign Up Button ----------
st.markdown('<div class="signup-btn">', unsafe_allow_html=True)
if st.button("Don’t have an account? Sign Up"):
    st.switch_page("pages/signup.py")
st.markdown('</div>', unsafe_allow_html=True)

# ---------- Back to Home ----------
st.markdown('<div class="back-btn">', unsafe_allow_html=True)
if st.button("← Back to Home"):
    st.switch_page("streamlit_app.py")
st.markdown('</div>', unsafe_allow_html=True)

# ---------- Footer ----------
st.markdown('<div class="footer">v3.3 • Powered by Gemini AI • © 2025 HRBuddy</div>', unsafe_allow_html=True)
