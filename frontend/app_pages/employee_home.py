import streamlit as st
from app_pages.layout_utils import set_sidebar, handle_logout
from app_pages.chatbot import render_chatbot

def render_employee_home():
    pages = ["Company News", "My Tasks", "Chatbot", "Settings", "Logout"]
    choice = set_sidebar("Employee", st.session_state.get("user_name"), pages, "emp_page")

    if choice == "Company News":
        st.title("📰 Company Announcements")
        st.write("Stay updated with HR news, internal events, and company updates.")
    elif choice == "My Tasks":
        st.title("🗂 My Tasks")
        st.write("Track and manage your assigned work tasks.")
    elif choice == "Chatbot":
        render_chatbot(role="Employee")
    elif choice == "Settings":
        st.title("⚙️ Employee Settings")
        st.write("Update preferences, notifications, or view HR policies.")
    elif choice == "Logout":
        handle_logout()

render_employee_home()
