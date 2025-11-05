import os
import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
from backend.ai.gemini_ranker import score_resume  # 🧠 AI model

# ==========================================================
# 🗂 Database Path
# ==========================================================
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../backend/db/hrbuddy.db"))


# ==========================================================
# 📊 HRBuddy – Full Interactive Dashboard
# ==========================================================
def render_dashboard():
    """Render full HRBuddy dashboard with database-driven analytics."""
    st.title("📊 HRBuddy Analytics Dashboard")
    st.caption("Real-time insights from the HRBuddy system database.")

    # --- Verify DB existence ---
    if not os.path.exists(DB_PATH):
        st.error(f"❌ Database not found at: {DB_PATH}")
        return

    # --- Load all data ---
    conn = sqlite3.connect(DB_PATH)
    jobs_df = pd.read_sql_query("SELECT * FROM jobs", conn)
    candidates_df = pd.read_sql_query("SELECT * FROM candidates", conn)
    users_df = pd.read_sql_query("SELECT * FROM users", conn)
    conn.close()

    # ==========================================================
    # 📈 METRICS OVERVIEW
    # ==========================================================
    total_jobs = len(jobs_df)
    total_candidates = len(candidates_df)
    total_users = len(users_df)
    avg_score = candidates_df["score"].mean() if not candidates_df.empty else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🧾 Total Jobs", total_jobs)
    col2.metric("👥 Total Candidates", total_candidates)
    col3.metric("⭐ Avg. AI Score", f"{avg_score:.1f}")
    col4.metric("👤 Total Users", total_users)

    st.markdown("---")

    # ==========================================================
    # 📊 JOBS & CANDIDATES ANALYTICS
    # ==========================================================
    if not candidates_df.empty:
        conn = sqlite3.connect(DB_PATH)
        merged_df = pd.read_sql_query("""
            SELECT c.id AS candidate_id, c.name, c.email, c.score, c.reasoning,
                   j.title AS job_title, j.description
            FROM candidates c
            LEFT JOIN jobs j ON c.job_id = j.id
        """, conn)
        conn.close()

        st.subheader("📈 Candidates per Job (Interactive)")
        job_counts = merged_df.groupby("job_title")["candidate_id"].count().reset_index()
        job_counts.columns = ["Job Title", "Number of Candidates"]

        fig_bar = px.bar(
            job_counts,
            x="Job Title",
            y="Number of Candidates",
            color="Number of Candidates",
            color_continuous_scale="Purples",
            title="Number of Candidates per Job",
            hover_data=["Number of Candidates"],
        )
        fig_bar.update_layout(xaxis_tickangle=-30, plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_bar, use_container_width=True)

        # --- Score Distribution ---
        if "score" in candidates_df.columns and candidates_df["score"].notnull().any():
            st.subheader("🎯 AI Score Distribution")
            fig_hist = px.histogram(
                candidates_df,
                x="score",
                nbins=15,
                color_discrete_sequence=["#7B68EE"],
                title="Distribution of Candidate Scores"
            )
            fig_hist.update_layout(plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_hist, use_container_width=True)

        # --- Candidate Table Filter ---
        st.subheader("🔍 Candidate Browser")
        selected_job = st.selectbox("Filter by Job Title:", ["All"] + job_counts["Job Title"].tolist())
        if selected_job != "All":
            filtered_df = merged_df[merged_df["job_title"] == selected_job]
        else:
            filtered_df = merged_df

        st.dataframe(filtered_df[["name", "email", "job_title", "score", "reasoning"]],
                     use_container_width=True, hide_index=True)

    else:
        st.info("No candidates found yet. Add candidates to see insights.")

    st.markdown("---")

    # ==========================================================
    # 🧠 AI RANKING SECTION
    # ==========================================================
    st.header("🏆 AI Resume Ranking")

    if jobs_df.empty:
        st.warning("⚠️ No jobs available yet.")
        return

    job_titles = jobs_df["title"].tolist()
    selected_job = st.selectbox("Select a job to rank candidates:", job_titles)

    conn = sqlite3.connect(DB_PATH)
    job_id = conn.execute("SELECT id FROM jobs WHERE title=?", (selected_job,)).fetchone()[0]
    cands = pd.read_sql_query(
        "SELECT id, name, email, resume_text, score, reasoning FROM candidates WHERE job_id = ?",
        conn,
        params=(job_id,),
    )
    conn.close()

    if cands.empty:
        st.info("No candidates applied for this job yet.")
        return

    st.dataframe(cands[["name", "email", "score", "reasoning"]], use_container_width=True, hide_index=True)

    if st.button("🚀 Rank All Candidates"):
        with st.spinner("Analyzing resumes with Gemini AI..."):
            conn = sqlite3.connect(DB_PATH)
            desc = jobs_df.loc[jobs_df["id"] == job_id, "description"].iloc[0]

            for _, row in cands.iterrows():
                st.write(f"🔍 Ranking {row['name']}...")
                resume_text = (row["resume_text"] or "").strip()
                if len(resume_text) < 30:
                    st.warning(f"⚠️ Resume for {row['name']} seems empty or invalid.")
                    continue

                try:
                    score, reasoning = score_resume(resume_text, desc)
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

    # ==========================================================
    # 🏅 TOP 5 CANDIDATES
    # ==========================================================
    st.markdown("---")
    st.subheader("🏅 Top 5 Candidates")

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
        fig_top5 = px.bar(
            top5,
            x="name",
            y="score",
            color="score",
            color_continuous_scale="Blues",
            title="Top 5 Candidate Scores"
        )
        st.plotly_chart(fig_top5, use_container_width=True)
    else:
        st.info("🏁 Ranking not done yet. Click 'Rank All Candidates' above to start.")
