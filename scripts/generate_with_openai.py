import os, json
from pathlib import Path
from groq import Groq

# ✅ Hardcode key for testing (bypass .env for now)
API_KEY = "GROQ_API_KEY_PLACEHOLDER".strip()

client = Groq(api_key=API_KEY)

PROMPTS = [
    "Summarize key trends in the Google Play Store apps dataset.",
    "Identify top categories with the highest average ratings.",
    "Highlight business opportunities in underrepresented categories."
]

OUT = Path("outputs/groq_generate_results.json")
results = []

for p in PROMPTS:
    resp = client.chat.completions.create(
        model="lllama-3.3-70b-versatile",   # ✅ must be a Groq model name
        messages=[{"role": "user", "content": p}],
    )
    text = resp.choices[0].message.content
    results.append({"prompt": p, "response": text})

OUT.write_text(json.dumps({"outputs": results}, indent=2, ensure_ascii=False))
print(f"✅ Wrote Groq outputs to {OUT}")
