import pandas as pd, numpy as np, json, os
from pathlib import Path
import requests  # for LLM API

OUT = Path("outputs/insights_phase5.json")
D2C = Path("outputs/cleaned_d2c.csv")
MERGED = Path("outputs/merged_appstore_playstore.csv")

# 🔑 Load API Key from env (not hardcoded)
LLM_API_KEY = os.getenv("LLM_API_KEY")

def call_llm(prompt: str) -> str:
    """Call an LLM API (replace with Groq/OpenAI as needed)."""
    if not LLM_API_KEY:
        return "⚠️ Missing LLM_API_KEY"
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [{"role": "system", "content": "You are a marketing analyst."},
                             {"role": "user", "content": prompt}],
                "max_tokens": 150
            }
        )
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return f"LLM call failed: {e}"

def main():
    if not D2C.exists():
        print("Run scripts/ingest_d2c.py first")
        return

    d = pd.read_csv(D2C)

    # ensure numeric
    for c in ['spend_usd','impressions','clicks','installs','signups',
              'first_purchase','repeat_purchase','revenue_usd',
              'monthly_search_volume','conversion_rate']:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')

    # derived metrics
    d['cac_usd'] = d.apply(lambda r: r['spend_usd']/r['first_purchase']
                           if r.get('first_purchase') and r.get('first_purchase')>0 else None, axis=1)
    d['roas'] = d.apply(lambda r: r['revenue_usd']/r['spend_usd']
                        if r.get('spend_usd') and r.get('spend_usd')>0 else None, axis=1)

    insights = []

    # global summary
    insights.append({
        'title': 'Phase5 Global Summary',
        'value': {
            'total_spend': float(d['spend_usd'].sum(skipna=True)),
            'total_revenue': float(d['revenue_usd'].sum(skipna=True)),
            'avg_cac': float(d['cac_usd'].mean(skipna=True)),
            'avg_roas': float(d['roas'].mean(skipna=True))
        }
    })

    # funnel issues
    d['signup_to_purchase'] = d.apply(lambda r: r['first_purchase']/r['signups']
                                      if r.get('signups') and r.get('signups')>0 else None, axis=1)
    low = d.sort_values('signup_to_purchase').head(5)
    for _,r in low.iterrows():
        insights.append({
            'title': f"Signup->Purchase drop: {r.get('campaign_id')}",
            'recommendation': "Audit onboarding flow",
            'evidence': {
                'signups': int(r.get('signups') or 0),
                'first_purchase': int(r.get('first_purchase') or 0)
            }
        })

    # cross-market insights if merged dataset available
    if MERGED.exists():
        merged = pd.read_csv(MERGED)
        for _, row in merged.head(5).iterrows():
            insights.append({
                'title': f"Cross-Market Rating Gap: {row.get('google_app_name')} vs {row.get('apple_app_name')}",
                'recommendation': "Align UX across platforms",
                'evidence': {
                    'google_rating': row.get('rating_google'),
                    'apple_rating': row.get('rating_apple')
                }
            })

    # AI-driven creatives
    seed = d['seo_category'].dropna().iloc[0] if 'seo_category' in d.columns and d['seo_category'].dropna().shape[0]>0 else 'Product'
    prompt = f"Generate 2 ad headlines and 1 SEO meta description for a {seed} campaign."
    ai_creatives = call_llm(prompt)

    creatives = [
        {'type':'ai_generated', 'text': ai_creatives}
    ]

    OUT.write_text(json.dumps({
        'generated_at': pd.Timestamp.utcnow().isoformat()+'Z',
        'insights': insights,
        'creatives': creatives
    }, indent=2))

    print("✅ Wrote improved Phase5 insights to", OUT)

if __name__ == "__main__":
    main()
