import os
import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
from pages.sidebar_utils import render_hr_sidebar  # ✅ Using HR sidebar

ACCENT = "#7B68EE"

# ==========================================================
# 📁 Database Path (same as HRBuddy setup)
# ==========================================================
DB_PATH = r"C:\Users\eellh\OneDrive\Desktop\hr\backend\db\hrbuddy.db"

# ==========================================================
# 🏠 EMPLOYEE HOME PAGE – Dashboard View
# ==========================================================
st.set_page_config(
    page_title="HRBuddy – Employee Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

def render_employee_home():
    # ✅ Use HR sidebar (reuse for Employee)
    render_hr_sidebar(active_page="Employee Dashboard")

    st.title("📊 Employee Dashboard")
    st.caption("Overview of your career activities, performance, and learning insights.")
    st.markdown("<br>", unsafe_allow_html=True)

    # ======================================================
    # 🗂 Load Database Data
    # ======================================================
    if not os.path.exists(DB_PATH):
        st.error(f"❌ Database not found at: {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)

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
    avg_score = candidates_df["score"].mean() if not candidates_df.empty else 0
    total_employees = (
        len(users_df[users_df["role"] == "Employee"])
        if "role" in users_df.columns
        else 0
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💼 Total Jobs Available", total_jobs)
    col2.metric("👥 Total Applicants", total_candidates)
    col3.metric("⭐ Avg Candidate Score", f"{avg_score:.1f}")
    col4.metric("🏢 Total Employees", total_employees)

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

        st.subheader("📈 Applications per Job Role")
        fig1 = px.bar(
            merged,
            x="job_title",
            y="num_candidates",
            color="num_candidates",
            color_continuous_scale="Purples",
            title="Number of Applications per Job"
        )
        fig1.update_layout(xaxis_tickangle=-30, plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("No job applications found. Submit an application to get started!")

    # ======================================================
    # 🎯 Candidate Score Distribution
    # ======================================================
    if (
        not candidates_df.empty
        and "score" in candidates_df.columns
        and candidates_df["score"].notnull().any()
    ):
        st.subheader("🎯 Candidate AI Score Distribution")
        fig2 = px.histogram(
            candidates_df,
            x="score",
            nbins=15,
            color_discrete_sequence=["#7B68EE"],
            title="AI Candidate Scoring Insights"
        )
        fig2.update_layout(plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2, use_container_width=True)

    # ======================================================
    # 🧩 Job Popularity (for employees' insights)
    # ======================================================
    if not candidates_df.empty:
        job_popularity = candidates_df["job_id"].value_counts().reset_index()
        job_popularity.columns = ["job_id", "applications"]
        job_popularity = job_popularity.merge(
            jobs_df, left_on="job_id", right_on="id", how="left"
        )

        st.subheader("🏆 Most Popular Job Roles")
        fig3 = px.treemap(
            job_popularity,
            path=["title"],
            values="applications",
            color="applications",
            color_continuous_scale="Purples",
            title="Popularity by Job Role"
        )
        st.plotly_chart(fig3, use_container_width=True)

    # ======================================================
    # 🕓 Recently Added Jobs
    # ======================================================
    if not jobs_df.empty:
        st.subheader("🕓 Recently Added Jobs")
        st.dataframe(
            jobs_df.sort_values("id", ascending=False).head(5),
            use_container_width=True,
            hide_index=True
        )


# ✅ Auto-run
render_employee_home()
