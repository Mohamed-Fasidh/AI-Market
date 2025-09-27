
import pandas as pd, json
from pathlib import Path
OUT = Path("outputs/combined_insights_cross_market.json")
play = Path("outputs/playstore_cleaned.csv")
d2c = Path("outputs/cleaned_d2c.csv")
combined = {"generated_at": None, "play_aggregates": [], "insights": []}
if not play.exists() or not d2c.exists():
    print("Ensure playstore_cleaned.csv and cleaned_d2c.csv exist in outputs/")
else:
    p = pd.read_csv(play)
    d = pd.read_csv(d2c)
    # basic aggregates for play
    if 'installs_clean' in p.columns:
        agg = p.groupby('category').installs_clean.sum().reset_index().sort_values('installs_clean', ascending=False)
        combined['play_aggregates'] = agg.to_dict(orient='records')
    # basic d2c insights placeholder
    combined['insights'] = [{"title":"Run Phase 5 insights generation","recommendation":"Run scripts/generate_phase5_insights.py"}]
    combined['generated_at'] = pd.Timestamp.utcnow().isoformat() + "Z"
    OUT.write_text(json.dumps(combined, indent=2))
    print("Wrote combined insights to", OUT)
