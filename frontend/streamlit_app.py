import streamlit as st

# ---------- Page Config ----------
st.set_page_config(
    page_title="HRBuddy – Reinventing Careers",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed"  # collapses it at start
)

# ---------- CSS Styling ----------
st.markdown("""
    <style>
        /* 🔒 Hide the sidebar and its toggle button */
        [data-testid="stSidebar"], [data-testid="stSidebarNav"], [data-testid="collapsedControl"] {
            display: none;
        }

        /* 🌌 Background image with dark overlay */
        body {
            background: 
                linear-gradient(rgba(0, 0, 0, 0.7), rgba(0, 0, 0, 0.9)),
                url('https://images.unsplash.com/photo-1499346030926-9a72daac6c63?auto=format&fit=crop&w=1920&q=80');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: white;
            font-family: 'Poppins', sans-serif;
        }

        .hero {
            text-align: center;
            margin-top: 12vh;
        }

        .hero-title {
            font-size: 72px;
            font-weight: 900;
            color: white;
            letter-spacing: 2px;
            line-height: 1.1;
            text-transform: uppercase;
        }

        .highlight {
            color: #A78BFA;  /* Lilac accent */
        }

        .subtitle {
            font-size: 18px;
            color: #C8C8D8;
            margin-top: 15px;
            margin-bottom: 40px;
        }

        .btn-container {
            display: flex;
            justify-content: center;
            gap: 20px;
        }

        .btn-purple {
            background-color: #7B68EE;
            color: white !important;
            font-size: 18px;
            padding: 14px 45px;
            border-radius: 50px;
            border: none;
            transition: 0.3s;
        }

        .btn-purple:hover {
            background-color: #9F8FFF;
            transform: scale(1.03);
        }

        .btn-outline {
            background-color: transparent;
            border: 2px solid white;
            color: white !important;
            font-size: 18px;
            padding: 14px 45px;
            border-radius: 50px;
            transition: 0.3s;
        }

        .btn-outline:hover {
            background-color: white;
            color: black !important;
            transform: scale(1.03);
        }

        .footer {
            text-align: center;
            color: #9A9ABC;
            margin-top: 12vh;
            font-size: 13px;
        }
    </style>
""", unsafe_allow_html=True)

# ---------- Hero Section ----------
st.markdown("""
    <div class="hero">
        <div class="hero-title">
            TOGETHER WE<br><span class="highlight">REINVENTED</span>
        </div>
        <div class="subtitle">
            Join a team transforming the future through innovation,<br>
            technology, and human ingenuity.
        </div>
        <div class="btn-container">
            <a href="https://example.com/careers" target="_blank">
                <button class="btn-purple">Explore Careers</button>
            </a>
            <a href="?page=login">
                <button class="btn-outline">Login</button>
            </a>
        </div>
    </div>
    <div class="footer">
        © 2025 HRBuddy • Powered by Gemini AI
    </div>
""", unsafe_allow_html=True)

# ---------- Query Router ----------
query_params = st.query_params
if query_params.get("page") == "login":
    st.switch_page("pages/login.py")
