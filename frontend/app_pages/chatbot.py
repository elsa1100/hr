import streamlit as st
from backend.ai.gemini_ranker import chat_with_hrbuddy  # Gemini / AI responder

ACCENT = "#7B68EE"  # HRBuddy lilac


def render_chatbot(role="Candidate"):
    # ---------- Header ----------
    st.title("🤖 HRBuddy Chatbot")

    if role == "HR":
        st.caption("I'm your recruiting assistant. Ask about candidates, rankings, or reports.")
        quick_questions = [
            "Show me top candidates for Data Scientist.",
            "How many applications did we receive today?",
            "Generate a report for Software Engineer role.",
            "Explain how the AI scoring works.",
        ]
    elif role == "Employee":
        st.caption("I'm your HR helpdesk assistant. Ask about policies, benefits, or leave.")
        quick_questions = [
            "What’s the leave policy?",
            "How can I request vacation?",
            "Who do I contact for salary issues?",
            "Show company announcements.",
        ]
    else:
        st.caption("I'm your career assistant. Ask about jobs, applications, or interview updates.")
        quick_questions = [
            "Show open jobs for me.",
            "What’s the status of my last application?",
            "When will interviews start?",
            "How can I improve my resume?",
        ]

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

    cols = st.columns(len(quick_questions))
    for i, q in enumerate(quick_questions):
        with cols[i]:
            with st.container():
                st.markdown('<div class="hrb-quick">', unsafe_allow_html=True)
                if st.button(q, key=f"qq_{i}"):
                    st.session_state.messages.append({"role": "user", "content": q})
                    query = f"[User role: {role}] {q}"
                    try:
                        resp = chat_with_hrbuddy(query)
                    except Exception as e:
                        resp = f"⚠️ Error: {e}"
                    st.session_state.messages.append({"role": "assistant", "content": resp})
                    try:
                        st.rerun()
                    except AttributeError:
                        st.experimental_rerun()
                st.markdown("</div>", unsafe_allow_html=True)

    # ---------- Chat Input ----------
    user_input = st.chat_input("Type your question here...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Add role context for tailored response
        query = f"[User role: {role}] {user_input}"
        try:
            response = chat_with_hrbuddy(query)
        except Exception as e:
            response = f"⚠️ Error: {e}"

        st.session_state.messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.markdown(response)

    # ---------- Clear Chat ----------
    st.markdown("---")
    if st.button("🧹 Clear Chat History"):
        st.session_state.messages = []
        st.info("Chat history cleared.")
        try:
            st.rerun()
        except AttributeError:
            st.experimental_rerun()
