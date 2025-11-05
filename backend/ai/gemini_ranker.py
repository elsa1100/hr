import os
import re
import json
import time
import random
import google.generativeai as genai

# ==========================================================
# 🔑 Configure Gemini API
# ==========================================================
API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyA-KFwfw6xY6_mOOFbXt5e7LWy6jGdH-Z4")
if not API_KEY:
    raise EnvironmentError("❌ Missing GEMINI_API_KEY.")
genai.configure(api_key=API_KEY)


# ==========================================================
# 🧠 Resume Scoring Function (Gemini 2.5 Models)
# ==========================================================
def score_resume(resume_text: str, job_description: str):
    """Compare resume with job description and return (score, reasoning)."""

    if not resume_text.strip():
        return 0, "⚠️ Empty resume text — no data to evaluate."

    prompt = f"""
    You are an expert HR assistant.
    Compare the candidate’s resume to this job description and rate the match.

    JOB DESCRIPTION:
    {job_description}

    RESUME:
    {resume_text}

    Return only JSON in this format:
    {{
      "score": 0–100,
      "reasoning": "Brief explanation of why this score was given"
    }}
    """

    for model_name in [
        "gemini-2.5-flash",
        "gemini-2.5-pro",
        "gemini-flash-latest",
        "gemini-pro-latest",
    ]:
        try:
            print(f"✅ Using {model_name} for scoring...")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            text = response.text.strip()

            match = re.search(r"\{.*?\}", text, re.S)
            if match:
                try:
                    data = json.loads(match.group())
                    score = int(data.get("score", 0))
                    reasoning = data.get("reasoning", "No reasoning returned.").strip()
                    print(f"🎯 Score: {score}")
                    return score, reasoning
                except json.JSONDecodeError:
                    print("⚠️ JSON parse error — skipping this response.")
                    continue

        except Exception as e:
            print(f"⚠️ {model_name} unavailable — {e}")
            continue

    # --- Local keyword fallback ---
    keywords = {
        "python": 10, "sql": 8, "ml": 10, "machine learning": 10, "data": 6,
        "ai": 8, "cloud": 6, "azure": 6, "security": 5, "communication": 4,
        "team": 3, "project": 3
    }

    score = 40
    for word, weight in keywords.items():
        if word in resume_text.lower():
            score += weight
    score = min(score, 100)

    reasoning = (
        f"Local AI Fallback: Estimated match based on keyword overlap "
        f"between resume and job description. ({score}/100)"
    )

    print(f"⚠️ Gemini unavailable — using fallback score {score}")
    return score, reasoning


# ==========================================================
# 💬 Chatbot Handler (Gemini 2.5 Models)
# ==========================================================
def chat_with_hrbuddy(query: str):
    """HRBuddy chatbot using Gemini 2.5 models with fallback."""
    if not query.strip():
        return "⚠️ Please enter a message to chat."

    for model_name in [
        "gemini-2.5-flash",
        "gemini-2.5-pro",
        "gemini-flash-latest",
        "gemini-pro-latest",
    ]:
        try:
            print(f"💬 Trying {model_name} for chatbot response...")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(
                f"You are HRBuddy — a friendly professional HR assistant. "
                f"Answer clearly and conversationally.\n\nUser: {query}"
            )

            if hasattr(response, "text") and response.text:
                return response.text.strip()

        except Exception as e:
            print(f"⚠️ {model_name} unavailable — {e}")
            continue

    return random.choice([
        "⚙️ I'm having trouble connecting to my AI brain right now. Try again soon!",
        "📡 Connection issue — HRBuddy is on a quick coffee break ☕.",
        "🧠 My AI circuits are recharging — please retry in a bit!"
    ])
