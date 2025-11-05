import os
import streamlit as st

ACCENT = "#7B68EE"

def render_hr_sidebar(active_page: str):
    """Shared sidebar for all HR pages with correct navigation paths."""

    # ---------- Hide default Streamlit nav ----------
    st.markdown("""
        <style>
            section[data-testid="stSidebarNav"], div[data-testid="stSidebarNav"] {
                display: none !important;
            }
        </style>
    """, unsafe_allow_html=True)

    # ---------- Sidebar Styling ----------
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

    # ---------- Navigation ----------
    pages = [
        ("Dashboard", "pages/hr_home.py"),
        ("Post Job", "pages/job_posting.py"),
        ("Job Listings", "pages/job_listing.py"),
        ("HR Chatbot", "pages/chatbot.py"),
        
    ]

    if "hr_page" not in st.session_state:
        st.session_state["hr_page"] = active_page

    for name, path in pages:
        is_active = (name == active_page)
        if st.sidebar.button(name, key=f"nav_{name}", use_container_width=True):
            st.session_state["hr_page"] = name
            if name != active_page:
                st.switch_page(path)

        if is_active:
            st.markdown(f"""
                <style>
                    div[data-testid="stSidebar"] button[key="nav_{name}"] {{
                        background-color: #f4f3fe !important;
                        border-color: {ACCENT} !important;
                        color: {ACCENT} !important;
                        font-weight: 700 !important;
                    }}
                </style>
            """, unsafe_allow_html=True)

 
    user_name = st.session_state.get("user_name", "HR Admin")
    st.sidebar.markdown(f"""
        <div class='logged'>
            Logged in as <br><b>{user_name}</b>
        </div>
    """, unsafe_allow_html=True)

    # ---------- Logout Button ----------
    if st.sidebar.button("🚪 Logout", key="logout", use_container_width=True):
        st.switch_page("pages/logout.py")

        

    # ---------- Footer ----------
    st.sidebar.markdown("<div class='sidebar-footer'>© 2025 HRBuddy</div>", unsafe_allow_html=True)
