"""
HRBuddy Gemini API Diagnostic Tool
----------------------------------
This script checks:
✅ 1. Google Generative AI SDK installation
✅ 2. API key validity
✅ 3. Available Gemini models (Flash / Pro)
✅ 4. Model response test
"""

import os
import google.generativeai as genai

print("🔍 HRBuddy Gemini API Diagnostic\n")

# ==========================================================
# 1️⃣ Configure API
# ==========================================================
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("❌ No valid API key found. Please set your GEMINI_API_KEY environment variable.\n")
    print("💡 To set it permanently in PowerShell:")
    print('   setx GEMINI_API_KEY "your-real-api-key-here"')
    exit()

try:
    genai.configure(api_key=API_KEY)
    print("✅ API key loaded successfully.")
except Exception as e:
    print(f"❌ Error configuring API: {e}")
    exit()

# ==========================================================
# 2️⃣ Show installed SDK version
# ==========================================================
try:
    import pkg_resources
    version = pkg_resources.get_distribution("google-generativeai").version
    print(f"✅ google-generativeai version: {version}\n")
except Exception:
    print("⚠️ Could not detect SDK version. Please run:")
    print("   pip install --upgrade google-generativeai\n")

# ==========================================================
# 3️⃣ List available models
# ==========================================================
try:
    models = genai.list_models()
    print("✅ Available Gemini models:")
    for m in models:
        if "generateContent" in m.supported_generation_methods:
            print("   •", m.name)
except Exception as e:
    print(f"⚠️ Could not list models: {e}\n")
    print("   You can still test directly below.\n")

# ==========================================================
# 4️⃣ Try a test completion
# ==========================================================
print("\n🚀 Testing simple text generation...")

for model_name in ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]:
    try:
        print(f"\n🧠 Trying model: {model_name}")
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say hello from HRBuddy Gemini diagnostics.")
        print("✅ Response:", response.text.strip())
        break  # stop after first success
    except Exception as e:
        print(f"❌ Model {model_name} failed: {e}")

print("\n🎯 Test complete.")
print("If all models fail, check your:")
print(" - API key at https://aistudio.google.com/app/apikey")
print(" - Billing / quota at https://ai.google.dev/usage")
