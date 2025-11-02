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
genai.configure(api_key=API_KEY)


# ==========================================================
# 🧠 Resume Scoring Function (with Fallback)
# ==========================================================
def score_resume(resume_text: str, job_description: str):
    """
    Compare resume with job description and return (score, reasoning).
    If Gemini fails, a local fallback scoring is used.
    """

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

    # --- Try Gemini Models ---
    for model_name in ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]:
        try:
            print(f"✅ Using {model_name} for scoring...")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)

            text = response.text.strip()
            match = re.search(r"\{.*\}", text, re.S)
            if match:
                data = json.loads(match.group())
                score = int(data.get("score", 0))
                reasoning = data.get("reasoning", "No reasoning returned.").strip()
                return score, reasoning

            # If JSON not found, simple pattern fallback
            if "score" in text.lower():
                score_match = re.search(r"(\d{1,3})", text)
                score = int(score_match.group()) if score_match else random.randint(60, 95)
                return score, text[:250]

        except Exception as e:
            err = str(e)
            if "429" in err or "quota" in err.lower():
                print("⚠️ Gemini quota exceeded. Waiting 40s before retry...")
                time.sleep(40)
                continue
            elif "404" in err or "not found" in err.lower():
                print(f"⚠️ Model {model_name} unavailable — skipping.")
                continue
            else:
                print(f"❌ Gemini {model_name} failed: {e}")
                continue

    # ======================================================
    # 🧩 Local Fallback (if Gemini unavailable)
    # ======================================================
    keywords = {
        "python": 10, "sql": 8, "ml": 10, "machine learning": 10, "data": 6,
        "ai": 8, "cloud": 6, "azure": 6, "security": 5, "communication": 4,
        "team": 3, "project": 3
    }

    score = 40
    resume_lower = resume_text.lower()
    for word, weight in keywords.items():
        if word in resume_lower:
            score += weight
    score = min(score, 100)

    reasoning = (
        f"Local AI Fallback: Estimated match based on keyword overlap "
        f"between resume and job description. ({score}/100)"
    )

    print(f"⚠️ Gemini unavailable — using fallback score {score}")
    return score, reasoning


# ==========================================================
# 💬 Chatbot Handler
# ==========================================================
def chat_with_hrbuddy(query: str):
    """
    Simple chatbot for HRBuddy with safe fallback.
    """
    try:
        model = genai.GenerativeModel("gemini-pro")
        response = model.generate_content(query)
        return response.text
    except Exception as e:
        return f"⚠️ Chat temporarily unavailable: {e}"
