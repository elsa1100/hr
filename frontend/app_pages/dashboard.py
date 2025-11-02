import os
import sqlite3
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from backend.ai.gemini_ranker import score_resume  # 🧠 AI model

# ---------- Database Path ----------
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/db/hrbuddy.db"))

# ---------- MAIN FUNCTION ----------
def render_dashboard():
    """Render HRBuddy Analytics Dashboard with Resume Ranking."""
    st.title("📊 HRBuddy Dashboard")
    st.caption("Real-time insights from HRBuddy’s database.")

    # --- Check DB existence ---
    if not os.path.exists(DB_PATH):
        st.error("Database not found at: " + DB_PATH)
        return

    # --- Load data ---
    conn = sqlite3.connect(DB_PATH)
    jobs_df = pd.read_sql_query("SELECT * FROM jobs", conn)
    candidates_df = pd.read_sql_query("SELECT * FROM candidates", conn)
    conn.close()

    if jobs_df.empty:
        st.warning("No jobs in the system yet.")
        return

    # --- Metrics ---
    total_jobs = len(jobs_df)
    total_candidates = len(candidates_df)
    avg_score = candidates_df["score"].mean() if not candidates_df.empty else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("🧾 Total Jobs", total_jobs)
    col2.metric("👥 Total Candidates", total_candidates)
    col3.metric("⭐ Average Score", f"{avg_score:.1f}")

    st.markdown("---")

    # --- Candidates per Job Chart ---
    if not candidates_df.empty:
        merged = candidates_df.merge(
            jobs_df, left_on="job_id", right_on="id", how="left", suffixes=("_cand", "_job")
        )
        job_counts = merged.groupby("title")["id_cand"].count().sort_values(ascending=False)

        st.subheader("📈 Candidates per Job")
        fig, ax = plt.subplots()
        job_counts.plot(kind="bar", ax=ax, color="#7B68EE")
        ax.set_xlabel("Job Title")
        ax.set_ylabel("Number of Candidates")
        ax.set_title("Candidates per Job")
        st.pyplot(fig, width='stretch')

    # ================================
    # 🧠 AI Resume Ranking Section
    # ================================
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

    st.dataframe(
        cands[["name", "email", "score", "reasoning"]],
        width='stretch',
        hide_index=True
    )

    st.markdown("")

    # --- Rank Button ---
    if st.button("🚀 Rank All Candidates"):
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
                    st.write(f"✅ {row['name']} scored {score}/100")
                    conn.execute(
                        "UPDATE candidates SET score=?, reasoning=? WHERE id=?",
                        (score, reasoning, row["id"]),
                    )
                except Exception as e:
                    st.warning(f"❌ Failed to rank {row['name']}: {e}")

            conn.commit()
            conn.close()

        st.success("✅ All candidates have been ranked successfully!")
        st.balloons()
        st.rerun()

    # --- Top Candidates ---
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
        st.dataframe(top5, width='stretch', hide_index=True)
    else:
        st.info("Ranking not done yet.")
