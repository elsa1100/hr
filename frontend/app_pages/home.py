import streamlit as st
import importlib.util
import os

ACCENT = "#7B68EE"

# ---------- Helper: Dynamic Page Loader ----------
def load_subpage(filename: str, func_name: str = None):
    """Load a subpage (Dashboard, Chatbot, etc.) dynamically and call its render() function if available."""
    page_path = os.path.abspath(os.path.join(os.path.dirname(__file__), filename))
    if os.path.exists(page_path):
        spec = importlib.util.spec_from_file_location("subpage", page_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        # ✅ Call the function (like render_chatbot) if it exists
        if func_name and hasattr(module, func_name):
            getattr(module, func_name)()
        else:
            # fallback: just run any top-level Streamlit calls inside the module
            if hasattr(module, "__all__"):
                pass
    else:
        st.warning(f"⚠️ Page '{filename}' not found!")

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(f"""
        <h2 style="color:{ACCENT};text-align:center;">HRBuddy</h2>
        <p style="color:#C6C5E8;text-align:center;">
            Welcome, {st.session_state.get('user_name', 'User')} 👋
        </p>
        <hr>
    """, unsafe_allow_html=True)

    pages = {
        "Dashboard": ("dashboard.py", "render_dashboard"),
        "Chatbot": ("chatbot.py", "render_chatbot"),
        "Employee Portal": ("employee_portal.py", "render_employee_portal"),
        "Settings": ("settings.py", "render_settings"),
        "Logout": (None, None),
    }

    if "active_home_page" not in st.session_state:
        st.session_state.active_home_page = "Dashboard"

    for label in pages.keys():
        is_active = st.session_state.active_home_page == label
        style = (
            f"background-color:{ACCENT};color:white;font-weight:600;"
            "border:none;border-radius:8px;margin-bottom:5px;padding:8px;width:100%;"
            if is_active
            else "background-color:rgba(255,255,255,0.07);color:#E4E3FF;"
                 "border:none;border-radius:8px;margin-bottom:5px;padding:8px;width:100%;"
        )
        if st.button(label, key=label, use_container_width=True):
            st.session_state.active_home_page = label
            try:
                st.rerun()
            except AttributeError:
                st.experimental_rerun()

# ---------- Router ----------
page, func = pages[st.session_state.active_home_page]

if page == None:  # Logout
    st.session_state.logged_in = False
    st.session_state.user_role = None
    st.session_state.user_name = None
    st.success("✅ You have been logged out.")
    try:
        st.rerun()
    except AttributeError:
        st.experimental_rerun()
else:
    st.title(f"💼 {st.session_state.active_home_page}")
    load_subpage(page, func)
