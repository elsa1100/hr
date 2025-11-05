import os
import sqlite3
import pandas as pd
import streamlit as st
from backend.ai.gemini_ranker import score_resume  # 🧠 AI model
from pages.sidebar_utils import render_hr_sidebar  # ✅ Shared Sidebar

ACCENT = "#7B68EE"

# ==========================================================
# 💼 HRBuddy – Job Listings & Candidate Ranking Page
# ==========================================================

st.set_page_config(
    page_title="HRBuddy – Job Listings",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Database Path ----------
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/db/hrbuddy.db"))


# ==========================================================
# 🧩 Ensure Database Columns Exist (Prevents Ranking Errors)
# ==========================================================
def ensure_candidate_columns():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(candidates)")
    existing = [row[1] for row in cur.fetchall()]
    if "resume_text" not in existing:
        cur.execute("ALTER TABLE candidates ADD COLUMN resume_text TEXT")
    if "reasoning" not in existing:
        cur.execute("ALTER TABLE candidates ADD COLUMN reasoning TEXT")
    conn.commit()
    conn.close()


# ==========================================================
# 📊 MAIN JOB LISTING CONTENT
# ==========================================================
def render_job_listing():
    # ✅ Shared Sidebar (consistent with HR Home & Post Job)
    render_hr_sidebar(active_page="Job Listings")

    # ---------- Page Header ----------
    st.markdown(
        f"""
        <h1 style='color:{ACCENT}; font-weight:800; margin-bottom:0;'>💼 Job Listings & Ranking</h1>
        <p style='color:#555; margin-top:4px;'>Manage your open positions and evaluate candidates using Gemini AI.</p>
        <hr style="margin-top:15px; margin-bottom:25px; opacity:0.3;">
        """,
        unsafe_allow_html=True,
    )

    if not os.path.exists(DB_PATH):
        st.error(f"❌ Database not found at: {DB_PATH}")
        return

    # ✅ Auto-upgrade schema
    ensure_candidate_columns()

    # ---------- Load Jobs ----------
    conn = sqlite3.connect(DB_PATH)
    jobs_df = pd.read_sql_query("SELECT * FROM jobs", conn)
    conn.close()

    if jobs_df.empty:
        st.warning("⚠️ No job postings found. Go to **Post Job** to create one.")
        return

    # ---------- Job Selector ----------
    job_titles = jobs_df["title"].tolist()
    selected_job = st.selectbox("Select a job to view candidates:", job_titles)

    conn = sqlite3.connect(DB_PATH)
    job_id = conn.execute("SELECT id FROM jobs WHERE title=?", (selected_job,)).fetchone()[0]

    cands = pd.read_sql_query(
        "SELECT id, name, email, resume_text, score, reasoning FROM candidates WHERE job_id = ?",
        conn,
        params=(job_id,),
    )
    conn.close()

    st.subheader(f"👥 Candidates for **{selected_job}**")

    # ---------- Candidates Table ----------
    if cands.empty:
        st.info("No candidates have applied for this job yet.")
        return

    st.dataframe(
        cands[["name", "email", "score", "reasoning"]],
        use_container_width=True,
        hide_index=True,
    )

    # ---------- AI Resume Ranking ----------
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚀 Rank All Candidates", type="primary"):
        with st.spinner("Analyzing resumes with Gemini AI..."):
            conn = sqlite3.connect(DB_PATH)
            desc = jobs_df.loc[jobs_df["id"] == job_id, "description"].iloc[0]

            for _, row in cands.iterrows():
                st.write(f"🔍 Ranking {row['name']}...")
                text = row["resume_text"] or ""
                if len(text.strip()) < 30:
                    st.warning(f"⚠️ Resume for {row['name']} is empty or unreadable.")
                    continue

                try:
                    score, reasoning = score_resume(text, desc)
                    st.success(f"✅ {row['name']} scored {score}/100")
                    conn.execute(
                        "UPDATE candidates SET score=?, reasoning=? WHERE id=?",
                        (score, reasoning, row["id"]),
                    )
                except Exception as e:
                    st.error(f"❌ Failed to rank {row['name']}: {e}")

            conn.commit()
            conn.close()

        st.success("✅ All candidates ranked successfully!")
        st.balloons()
        st.rerun()

    # ---------- Top Candidates ----------
    st.markdown("---")
    st.subheader("🏅 Top 5 Candidates (After Ranking)")

    conn = sqlite3.connect(DB_PATH)
    top5 = pd.read_sql_query(
        """
        SELECT name, email, score, reasoning
        FROM candidates
        WHERE job_id = ?
        ORDER BY score DESC
        LIMIT 5
        """,
        conn,
        params=(job_id,),
    )
    conn.close()

    if not top5.empty:
        st.dataframe(top5, use_container_width=True, hide_index=True)
    else:
        st.info("⚠️ No ranking data available yet.")


# ✅ Auto-run
render_job_listing()
