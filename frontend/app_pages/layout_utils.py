# frontend/app_pages/layout_utils.py
import streamlit as st

ACCENT = "#7B68EE"

def set_sidebar(role: str, user_name: str, pages: list, state_key: str):
    """
    Creates a consistent sidebar UI.
    - role: current user role (HR, Candidate, Employee)
    - user_name: logged-in user's name
    - pages: list of menu items
    - state_key: unique key for this role's active page
    """
    with st.sidebar:
        st.markdown(f"""
            <h2 style="color:{ACCENT};text-align:center;">HRBuddy</h2>
            <p style="color:#C6C5E8;text-align:center;">
                Welcome, {user_name or "User"} 👋<br>
                <b>{role} Portal</b>
            </p>
            <hr>
        """, unsafe_allow_html=True)

        if state_key not in st.session_state:
            st.session_state[state_key] = pages[0]

        choice = st.radio("Navigate", pages, index=pages.index(st.session_state[state_key]))
        st.session_state[state_key] = choice
        return choice


def handle_logout():
    """Reset login session safely."""
    st.session_state.logged_in = False
    st.session_state.user_role = None
    st.session_state.user_name = None
    st.success("✅ You have been logged out.")
    try:
        st.rerun()
    except AttributeError:
        st.experimental_rerun()
