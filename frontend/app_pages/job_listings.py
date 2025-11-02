import streamlit as st
import os
import pandas as pd
from backend.utils.file_reader import read_resume
from backend.ai.gemini_ranker import score_resume

def render_job_listings():
    st.title("AI Resume Ranking")
    st.caption("Type a new job requirement or pick one you already posted. Click **Rank Candidates** to see AI-matched results.")

    ROOT = os.path.dirname(os.path.dirname(__file__))
    CSV_PATH = os.path.join(ROOT, "data.csv")
    DB_PATH = os.path.join(ROOT, "../hrbuddy.db")

    # Copy your helper functions and main ranking loop here
    # (everything you already had under the Job Listings section)
