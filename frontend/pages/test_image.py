import os
import streamlit as st

st.set_page_config(page_title="Image Test", layout="centered")

st.title("🧪 Image Display Test")

# React logo (works)
st.image("https://upload.wikimedia.org/wikipedia/commons/a/a7/React-icon.svg", width=120)

# Accenture logo (web)
st.image("https://1000logos.net/wp-content/uploads/2021/05/Accenture-logo.png", width=200)

# Local image - FIXED path
LOGO_PATH = os.path.join(os.path.dirname(__file__), "accl.png")

if os.path.exists(LOGO_PATH):
    st.image(LOGO_PATH, width=200)
else:
    st.warning(f"⚠️ Local image not found at: {LOGO_PATH}")
