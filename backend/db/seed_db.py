import sqlite3
import os
import random

# ==========================================================
# 📁 Connect to your HRBuddy database
# ==========================================================
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "hrbuddy.db"))
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# ==========================================================
# ⚙️ Select job to attach candidates to
# ==========================================================
JOB_TITLE = "Data Scientist"

job = cur.execute("SELECT id FROM jobs WHERE title=?", (JOB_TITLE,)).fetchone()
if not job:
    raise ValueError(f"❌ Job '{JOB_TITLE}' not found in database. Please insert it first.")
job_id = job[0]

# ==========================================================
# 👥 Generate 20 random candidates for this job
# ==========================================================
names = [
    "Sara Ahmed", "Ali Hassan", "Lina Khalid", "Yousef Omar", "Rana Salem",
    "Mohammed AlZahrani", "Huda AlQahtani", "Noura AlMutairi", "Abdullah AlOtaibi",
    "Fahad AlHarbi", "Mona AlSubaie", "Khalid AlDosari", "Lujain AlRashid",
    "Omar AlShehri", "Amal AlGhamdi", "Hassan AlShammari", "Reem AlOlayan",
    "Tariq AlMansour", "Aisha AlNasser", "Rashed AlFaisal"
]

skills_pool = [
    "Python, SQL, Machine Learning", "TensorFlow, PyTorch, Deep Learning",
    "Data Analysis, Pandas, NumPy", "Data Visualization, Power BI, Tableau",
    "Cloud Computing, AWS, Docker", "Statistics, A/B Testing, Hypothesis Testing",
    "Natural Language Processing, LLMs", "Data Engineering, ETL, Airflow",
    "Big Data, Spark, Hadoop", "Feature Engineering, Model Optimization"
]

educations = [
    "BSc Computer Science", "MSc Data Science", "BSc Statistics", "MSc Artificial Intelligence",
    "PhD Machine Learning", "BSc Information Systems", "BSc Computer Engineering"
]

reasonings = [
    "Excellent grasp of machine learning and Python.",
    "Strong analytical background and real project experience.",
    "Great communication and teamwork skills.",
    "Has practical experience with AI models and data pipelines.",
    "Proficient in data analysis and cloud tools."
]

candidates = []
for name in names:
    email = f"{name.split()[0].lower()}@example.com"
    skills = random.choice(skills_pool)
    experience = f"{random.randint(1, 7)} years"
    education = random.choice(educations)
    resume_path = f"files/{name.split()[0].lower()}_resume.pdf"
    score = round(random.uniform(60, 98), 1)
    resume_text = f"{name} has strong expertise in {skills.lower()} and applied ML projects."
    reasoning = random.choice(reasonings)

    candidates.append((
        job_id, name, email, skills, experience, education,
        resume_path, score, resume_text, reasoning
    ))

# ==========================================================
# 💾 Insert into database
# ==========================================================
cur.executemany("""
INSERT INTO candidates (
    job_id, name, email, skills, experience, education,
    resume_path, score, resume_text, reasoning
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", candidates)

conn.commit()
conn.close()

print(f"✅ Added {len(candidates)} candidates for '{JOB_TITLE}' job successfully!")
