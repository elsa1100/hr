# frontend/pages/layout_utils.py
import streamlit as st

ACCENT = "#7B68EE"

# ==========================================================
# 🎨 GLOBAL SIDEBAR DESIGN
# ==========================================================
def set_sidebar(role: str, user_name: str, pages: list, state_key: str):
    """
    Creates a consistent sidebar UI for all pages.
    - role: current user role (HR, Candidate, Employee)
    - user_name: logged-in user's name
    - pages: list of menu items
    - state_key: session key for active page tracking
    """

    # --- Hide Streamlit's default multi-page nav (prevent duplicates)
    st.markdown("""
        <style>
            section[data-testid="stSidebarNav"], div[data-testid="stSidebarNav"] {
                display: none !important;
            }
        </style>
    """, unsafe_allow_html=True)

    # --- Custom Sidebar Styling ---
    st.markdown(f"""
        <style>
        [data-testid="stSidebar"] {{
            background-color: white !important;
            border-right: 1px solid #e5e5e5;
            padding-top: 25px;
        }}

        /* HRBuddy Header */
        .sidebar-header {{
            text-align: center;
            margin-bottom: 25px;
        }}
        .sidebar-title {{
            color: black !important;
            font-weight: 800;
            font-size: 20px;
            margin-bottom: 4px;
        }}
        .sidebar-sub {{
            color: #555 !important;
            font-size: 13px;
        }}

        /* Sidebar Buttons */
        div[data-testid="stSidebar"] button {{
            all: unset;
            
            width: 90% !important;
            text-align: center;
            background-color: Red !important;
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
            background-color: #f3f2fc !important;
            border-color: {ACCENT} !important;
            color: {ACCENT} !important;
        }}
        div[data-testid="stSidebar"] button.active {{
            background-color: #f4f3fe !important;
            border-color: {ACCENT} !important;
            color: {ACCENT} !important;
            font-weight: 700 !important;
        }}

        /* Logged-in box */
        .logged {{
            background-color: #fafafa !important;
            border-radius: 10px !important;
            padding: 12px !important;
            text-align: center !important;
            font-size: 13px !important;
            color: #333 !important;
            margin-top: 15px !important;
        }}

        /* Footer */
        .sidebar-footer {{
            text-align: center !important;
            color: #777 !important;
            font-size: 12px !important;
            margin-top: 40px !important;
        }}
        </style>
    """, unsafe_allow_html=True)

    # --- Sidebar Layout ---
    with st.sidebar:
        st.markdown("""
            <div class="sidebar-header">
                <img src="accl.png" width="100" style="border-radius:12px;margin-bottom:6px;" class="sidebar-logo-lay">
                <div class="sidebar-title">HRBuddy</div>
                <div class="sidebar-sub">Smart HR Assistant</div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # --- Navigation Buttons ---
        if state_key not in st.session_state:
            st.session_state[state_key] = pages[0]

        for page in pages:
            is_active = st.session_state[state_key] == page
            if st.button(page, key=f"nav_{page}"):
                st.session_state[state_key] = page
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

        st.markdown("---")

        # --- User Info + Logout ---
        st.markdown(f"""
            <div class='logged'>
                Logged in as <br><b>{user_name or "User"}</b><br>
                <span style="font-size:12px;color:#666;">{role} Portal</span>
            </div>
        """, unsafe_allow_html=True)

        if st.button("Logout", key="logout", use_container_width=True):
            handle_logout()

        st.markdown("<div class='sidebar-footer'>© 2025 HRBuddy</div>", unsafe_allow_html=True)

    return st.session_state[state_key]


# ==========================================================
# 🚪 LOGOUT HANDLER
# ==========================================================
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
