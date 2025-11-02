import streamlit as st
from app_pages.layout_utils import handle_logout
from app_pages.chatbot import render_chatbot
from app_pages.dashboard import render_dashboard

ACCENT = "#7B68EE"

def render_hr_home():
    # --- Sidebar CSS styling ---
    st.markdown(f"""
        <style>
        [data-testid="stSidebar"] {{
            background-color: #f8f7ff;
        }}

        .sidebar-logo {{
            display: block;
            margin: 15px auto 10px auto;
            width: 120px;
            border-radius: 20px;
        }}

        .sidebar-title {{
            text-align: center;
            color: #5a4bcc;
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 10px;
        }}

        /* Default filled button style */
        [data-testid='stSidebar'] button[kind='secondary'] {{
            background-color: {ACCENT};
            color: white;
            font-weight: 600;
            font-size: 15px;
            border-radius: 12px;
            border: none;
            padding: 12px 20px;
            margin: 6px 0;
            width: 100%;
            transition: all 0.2s ease-in-out;
        }}

        /* Hover effect */
        [data-testid='stSidebar'] button[kind='secondary']:hover {{
            background-color: #6b57e1;
            box-shadow: 0 0 10px rgba(123,104,238,0.5);
        }}

        /* Active (selected) button */
        [data-testid='stSidebar'] button[kind='secondary'].active {{
            background-color: #5a4bcc;
            box-shadow: 0 0 10px rgba(90,75,204,0.6);
        }}
        </style>
    """, unsafe_allow_html=True)

    # --- Sidebar header ---
    st.sidebar.markdown('<img src="accl.png" class="sidebar-logo">', unsafe_allow_html=True)
    st.sidebar.markdown("<div class='sidebar-title'>HRBuddy</div>", unsafe_allow_html=True)
    st.sidebar.markdown("---")

    user_name = st.session_state.get("user_name", "Guest")
    st.sidebar.markdown(f"<p style='text-align:center;'>👋 Welcome, <b>{user_name}</b></p>", unsafe_allow_html=True)
    st.sidebar.markdown("---")

    # --- Sidebar navigation ---
    pages = ["Dashboard", "Chatbot", "Settings", "Logout"]
    icons = ["📊", "💬", "⚙️", "🚪"]

    if "hr_page" not in st.session_state:
        st.session_state["hr_page"] = "Dashboard"

    # Render sidebar buttons
    for i, page in enumerate(pages):
        clicked = st.sidebar.button(f"{icons[i]} {page}", key=f"nav_{page}")
        if clicked:
            st.session_state["hr_page"] = page

        # Apply active class dynamically
        active = st.session_state["hr_page"] == page
        if active:
            st.markdown(
                f"""
                <style>
                [data-testid='stSidebar'] button[key='nav_{page}'] {{
                    background-color: #5a4bcc !important;
                    box-shadow: 0 0 10px rgba(90,75,204,0.5);
                }}
                </style>
                """,
                unsafe_allow_html=True
            )

    # --- Render selected page ---
    choice = st.session_state["hr_page"]

    if choice == "Dashboard":
        render_dashboard()
    elif choice == "Chatbot":
        render_chatbot(role="HR")
    elif choice == "Settings":
        st.title("⚙️ HR Settings")
        st.write("Manage recruitment preferences and HR configurations.")
    elif choice == "Logout":
        handle_logout()

# Auto-run
render_hr_home()
