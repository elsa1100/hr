import os
import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
from pages.sidebar_utils import render_hr_sidebar

ACCENT = "#7B68EE"

# ==========================================================
# 📁 Database Path (match your setup script exactly!)
# ==========================================================
DB_PATH = r"C:\Users\eellh\OneDrive\Desktop\hr\backend\db\hrbuddy.db"

# ==========================================================
# 🏠 HR HOME PAGE – Real Data Dashboard
# ==========================================================
st.set_page_config(
    page_title="HRBuddy – Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)


def render_hr_home():
    # ✅ Sidebar navigation
    render_hr_sidebar(active_page="Dashboard")

    st.title("📊 HR Dashboard")
    st.caption("Real-time overview of your HRBuddy operations and insights")
    st.markdown("<br>", unsafe_allow_html=True)

    # ======================================================
    # 🗂 Load Data
    # ======================================================
    if not os.path.exists(DB_PATH):
        st.error(f"❌ Database not found at: {DB_PATH}")
        return

   
    # Read tables
    conn = sqlite3.connect(DB_PATH)

    # Safe reading: skip missing tables gracefully
    def read_table(name):
        try:
            return pd.read_sql_query(f"SELECT * FROM {name}", conn)
        except Exception:
            st.warning(f"⚠️ Table '{name}' not found in database.")
            return pd.DataFrame()

    jobs_df = read_table("jobs")
    candidates_df = read_table("candidates")
    users_df = read_table("users")

    conn.close()

    # ======================================================
    # 📈 Summary Metrics
    # ======================================================
    total_jobs = len(jobs_df)
    total_candidates = len(candidates_df)
    total_users = len(users_df)
    avg_score = candidates_df["score"].mean() if not candidates_df.empty else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("👥 Total Candidates", total_candidates)
    col2.metric("💼 Total Jobs", total_jobs)
    col3.metric("⭐ Avg Candidate Score", f"{avg_score:.1f}")
    col4.metric("👤 Total Users", total_users)

    st.markdown("<br>", unsafe_allow_html=True)

    # ======================================================
    # 📊 Candidates per Job
    # ======================================================
    if not candidates_df.empty:
        conn = sqlite3.connect(DB_PATH)
        merged = pd.read_sql_query("""
            SELECT j.title AS job_title, COUNT(c.id) AS num_candidates
            FROM jobs j
            LEFT JOIN candidates c ON j.id = c.job_id
            GROUP BY j.title
        """, conn)
        conn.close()

        st.subheader("📈 Candidates per Job")
        fig1 = px.bar(
            merged,
            x="job_title",
            y="num_candidates",
            color="num_candidates",
            color_continuous_scale="Purples",
            title="Number of Candidates per Job"
        )
        fig1.update_layout(xaxis_tickangle=-30, plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("No candidates found yet. Add candidates to see job stats.")

    # ======================================================
    # 🎯 Candidate Score Distribution
    # ======================================================
    if not candidates_df.empty and "score" in candidates_df.columns and candidates_df["score"].notnull().any():
        st.subheader("🎯 Candidate Score Distribution")
        fig2 = px.histogram(
            candidates_df,
            x="score",
            nbins=15,
            color_discrete_sequence=["#7B68EE"],
            title="AI Scoring Distribution"
        )
        fig2.update_layout(plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2, use_container_width=True)

    # ======================================================
    # 🧩 User Role Distribution
    # ======================================================
    if not users_df.empty and "role" in users_df.columns:
        st.subheader("🧩 User Role Distribution")
        role_counts = users_df["role"].value_counts().reset_index()
        role_counts.columns = ["Role", "Count"]

        fig3 = px.pie(
            role_counts,
            values="Count",
            names="Role",
            color_discrete_sequence=px.colors.sequential.Purples,
            title="User Roles in System"
        )
        st.plotly_chart(fig3, use_container_width=True)

    # ======================================================
    # 🕓 Recent Candidates
    # ======================================================
    if not candidates_df.empty:
        st.subheader("🕓 Recently Added Candidates")
        recent = candidates_df.sort_values("id", ascending=False).head(5)
        st.dataframe(
            recent[["name", "email", "score", "reasoning"]],
            use_container_width=True,
            hide_index=True
        )


# ✅ Auto-run
render_hr_home()
