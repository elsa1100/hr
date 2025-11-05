import streamlit as st
import time

# ==========================================================
# 🚪 HRBuddy – Logout Page (Minimal & Instant Redirect)
# ==========================================================

st.set_page_config(page_title="HRBuddy – Logout", layout="centered")

def render_logout():
    # --- Minimal message ---
    st.markdown(
        """
        <h3 style='text-align:center; color:#7B68EE; font-family:Poppins;'>
            Logging out...
        </h3>
        """,
        unsafe_allow_html=True
    )

    # --- Clear all session data ---
    for key in list(st.session_state.keys()):
        del st.session_state[key]

    # --- Short wait then redirect ---
    time.sleep(1)
    try:
        st.switch_page("pages/login.py")      # if you run app from /frontend folder
    except Exception:
        st.switch_page("frontend/pages/login.py")  # if you run app from project root

# Auto-run
render_logout()
