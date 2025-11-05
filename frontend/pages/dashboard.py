import os
import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
from backend.ai.gemini_ranker import score_resume  # 🧠 AI model

# ---------- Database Path ----------
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/db/hrbuddy.db"))

# ==========================================================
# 📊 HRBuddy – Interactive Dashboard
# ==========================================================
def render_dashboard():
    """Render HRBuddy Analytics Dashboard (interactive & database-driven)."""
    st.title("📊 HRBuddy Dashboard")
    st.caption("Live insights directly connected to HRBuddy’s database.")

    # --- Check DB existence ---
    if not os.path.exists(DB_PATH):
        st.error("❌ Database not found at: " + DB_PATH)
        return

    # --- Load Data ---
    conn = sqlite3.connect(DB_PATH)
    jobs_df = pd.read_sql_query("SELECT * FROM jobs", conn)
    candidates_df = pd.read_sql_query("SELECT * FROM candidates", conn)
    conn.close()

    if jobs_df.empty:
        st.warning("⚠️ No jobs available in the system yet.")
        return

    # --- Metrics Overview ---
    total_jobs = len(jobs_df)
    total_candidates = len(candidates_df)
    avg_score = candidates_df["score"].mean() if not candidates_df.empty else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("🧾 Total Jobs", total_jobs)
    col2.metric("👥 Total Candidates", total_candidates)
    col3.metric("⭐ Average AI Score", f"{avg_score:.1f}")

    st.markdown("---")

    # =====================================================
    # 📈 Interactive Charts Section
    # =====================================================
    if not candidates_df.empty:
        merged = candidates_df.merge(
            jobs_df, left_on="job_id", right_on="id", how="left", suffixes=("_cand", "_job")
        )

        # --- Candidates per Job (Interactive Bar) ---
        st.subheader("📊 Candidates per Job")
        job_counts = merged.groupby("title")["id_cand"].count().reset_index().sort_values(by="id_cand", ascending=False)
        fig_bar = px.bar(
            job_counts,
            x="title",
            y="id_cand",
            color="id_cand",
            color_continuous_scale="Purples",
            title="Number of Candidates per Job",
            labels={"title": "Job Title", "id_cand": "Number of Candidates"}
        )
        fig_bar.update_layout(xaxis_tickangle=-30, plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_bar, use_container_width=True)

        # --- AI Score Distribution (Interactive Histogram) ---
        st.subheader("🎯 AI Score Distribution")
        if "score" in candidates_df.columns and candidates_df["score"].notnull().any():
            fig_hist = px.histogram(
                candidates_df,
                x="score",
                nbins=20,
                color_discrete_sequence=["#7B68EE"],
                title="Distribution of Candidate Scores"
            )
            fig_hist.update_layout(plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_hist, use_container_width=True)
        else:
            st.info("No AI scores yet. Run the ranking to generate data.")

    # =====================================================
    # 🧠 AI Resume Ranking Section
    # =====================================================
    st.markdown("---")
    st.header("🏆 AI Resume Ranking")

    job_titles = jobs_df["title"].tolist()
    selected_job = st.selectbox("Select a job to rank candidates for:", job_titles)

    conn = sqlite3.connect(DB_PATH)
    job_id = conn.execute("SELECT id FROM jobs WHERE title=?", (selected_job,)).fetchone()[0]
    cands = pd.read_sql_query(
        "SELECT id, name, email, resume_text, score, reasoning FROM candidates WHERE job_id = ?",
        conn,
        params=(job_id,),
    )
    conn.close()

    if cands.empty:
        st.info("No candidates have applied for this job yet.")
        return

    # --- Display Candidates ---
    st.dataframe(cands[["name", "email", "score", "reasoning"]], use_container_width=True, hide_index=True)

    # --- AI Ranking Button ---
    if st.button("🚀 Rank All Candidates"):
        with st.spinner("Analyzing resumes with Gemini AI..."):
            conn = sqlite3.connect(DB_PATH)
            desc = jobs_df.loc[jobs_df["id"] == job_id, "description"].iloc[0]

            for _, row in cands.iterrows():
                st.write(f"🔍 Ranking {row['name']}...")
                text = row["resume_text"] or ""
                if len(text.strip()) < 30:
                    st.warning(f"⚠️ Resume for {row['name']} seems empty or invalid.")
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

        st.success("✅ All candidates have been ranked successfully!")
        st.balloons()
        st.rerun()

    # =====================================================
    # 🏅 Top 5 Candidates
    # =====================================================
    st.markdown("---")
    st.subheader("🏅 Top 5 Candidates (By AI Score)")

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
        # Add interactive leaderboard chart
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
