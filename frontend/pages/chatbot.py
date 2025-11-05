import os
import sqlite3
import streamlit as st
from backend.ai.gemini_ranker import chat_with_hrbuddy  # 🧠 Gemini responder
from pages.sidebar_utils import render_hr_sidebar

ACCENT = "#7B68EE"
DB_PATH = r"C:\Users\eellh\OneDrive\Desktop\hr\backend\db\hrbuddy.db"

# ==========================================================
# 🤖 HRBuddy – Smart Chatbot (Database + AI)
# ==========================================================

st.set_page_config(
    page_title="HRBuddy – Chatbot",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Helper: Connect to DB ----------
def fetch_data(query, params=()):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return rows


def handle_hr_query(user_text):
    """Understands HR-related queries and fetches live data from the DB."""
    text = user_text.lower().strip()

    # 🧩 Show all jobs
    if "show" in text and "job" in text:
        jobs = fetch_data("SELECT title, description FROM jobs ORDER BY id DESC")
        if not jobs:
            return "📂 No job postings found yet."
        return "**📋 Current Job Openings:**\n\n" + "\n\n".join(
            [f"• **{j['title']}** — {j['description']}" for j in jobs]
        )

    # 👥 How many candidates
    elif "how many" in text and "candidate" in text:
        count = fetch_data("SELECT COUNT(*) AS total FROM candidates")[0]["total"]
        return f"👥 There are currently **{count} registered candidates** in the system."

    # 🔍 Top candidates or best candidates
    elif "top" in text and "candidate" in text:
        rows = fetch_data(
            "SELECT name, email, score FROM candidates WHERE score IS NOT NULL ORDER BY score DESC LIMIT 5"
        )
        if not rows:
            return "🏅 No ranked candidates yet. Run the ranking first!"
        return (
            "**🏅 Top Candidates:**\n\n"
            + "\n".join(
                [f"{r['name']} ({r['email']}) — Score: {int(r['score'])}/100" for r in rows]
            )
        )

    # 📈 Show candidates by job title
    elif "candidate" in text and "for" in text:
        # Extract job title
        job_words = text.split("for")[-1].strip().title()
        job = fetch_data("SELECT id FROM jobs WHERE title LIKE ?", (f"%{job_words}%",))
        if not job:
            return f"❌ I couldn’t find any job related to '{job_words}'."
        job_id = job[0]["id"]
        cands = fetch_data(
            "SELECT name, email, score FROM candidates WHERE job_id=? ORDER BY score DESC", (job_id,)
        )
        if not cands:
            return f"📂 No candidates have applied for **{job_words}** yet."
        return (
            f"👥 **Candidates for {job_words}:**\n\n"
            + "\n".join(
                [f"{c['name']} ({c['email']}) — Score: {int(c['score']) if c['score'] else 'Not ranked'}"
                 for c in cands]
            )
        )

    # 🧠 Explain AI scoring
    elif "explain" in text and "scoring" in text:
        return (
            "🧠 The AI scoring system analyzes each candidate’s resume "
            "and compares it against the job description using Gemini’s semantic model. "
            "It evaluates keywords, skills, experience, and education to assign a score (0–100). "
            "Higher scores indicate stronger relevance to the job."
        )

    # ✅ Fallback to AI
        # ✅ Fallback: Only allow HR-related AI responses
    else:
        # Detect non-HR topics
        non_hr_keywords = [
            "weather", "movie", "news", "math", "recipe", "joke", "story",
            "history", "science", "sports", "politics", "health", "religion",
            "travel", "finance", "school", "game", "time", "language"
        ]

        if any(word in text for word in non_hr_keywords):
            return "⚠️ I’m sorry, I can only assist with **HRBuddy-related questions** — like jobs, candidates, or reports."

        # Otherwise, pass the query to Gemini for HR-related interpretation
        response = chat_with_hrbuddy(f"[HR ONLY MODE] {user_text}")
        return response


# ==========================================================
# 🧩 Chat UI
# ==========================================================
def render_chatbot(role="HR"):
    render_hr_sidebar(active_page="HR Chatbot")

    st.title("🤖 HRBuddy Chatbot")
    st.caption("Ask me about job openings, candidates, or AI reports — I'm connected to your HRBuddy database!")

    # ---------- Chat History ----------
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # ---------- Quick Question Buttons ----------
    st.markdown("#### ⚡ Quick Questions")
    st.markdown(
        f"""
        <style>
        .hrb-quick button {{
            background-color: white !important;
            color: {ACCENT} !important;
            border: 1.5px solid {ACCENT} !important;
            border-radius: 18px !important;
            padding: 6px 12px !important;
            font-size: 14px !important;
            margin: 3px !important;
            transition: all 0.15s ease;
        }}
        .hrb-quick button:hover {{
            background-color: {ACCENT} !important;
            color: white !important;
            transform: translateY(-1px);
            box-shadow: 0 2px 6px rgba(123,104,238,0.35);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    quick_questions = [
        "Show all job openings.",
        "How many candidates applied?",
        "Show top 5 candidates.",
        "Explain how AI scoring works.",
    ]

    cols = st.columns(len(quick_questions))
    for i, q in enumerate(quick_questions):
        with cols[i]:
            with st.container():
                st.markdown('<div class="hrb-quick">', unsafe_allow_html=True)
                if st.button(q, key=f"qq_{i}"):
                    st.session_state.messages.append({"role": "user", "content": q})
                    answer = handle_hr_query(q)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

    # ---------- Chat Input ----------
    user_input = st.chat_input("Type your question here...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        answer = handle_hr_query(user_input)
        st.session_state.messages.append({"role": "assistant", "content": answer})

        with st.chat_message("assistant"):
            st.markdown(answer)

    # ---------- Clear Chat ----------
    st.markdown("---")
    if st.button("🧹 Clear Chat History"):
        st.session_state.messages = []
        st.info("Chat history cleared.")
        st.rerun()


# ✅ Auto-run
render_chatbot(role="HR")
