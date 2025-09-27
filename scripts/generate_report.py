import json
from pathlib import Path
from datetime import datetime

# ---- File Paths ----
OUT = Path("outputs/executive_report.html")
INS_CROSS = Path("outputs/combined_insights_cross_market.json")
P5 = Path("outputs/insights_phase5.json")
GEM = Path("outputs/creative_outputs_gemini.json")

# ---- Helpers ----
def load_json(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}

def render_insight(ins):
    html = ['<div class="card">']
    html.append(f"<h3>{ins.get('title','')}</h3>")
    if "value" in ins:
        html.append("<ul>")
        for k, v in ins["value"].items():
            html.append(f"<li><b>{k}:</b> {v}</li>")
        html.append("</ul>")
    if "recommendation" in ins:
        html.append(f"<p><b>Recommendation:</b> {ins['recommendation']}</p>")
    if "evidence" in ins:
        html.append("<details><summary>Evidence</summary><ul>")
        for k, v in ins["evidence"].items():
            html.append(f"<li>{k}: {v}</li>")
        html.append("</ul></details>")
    html.append("</div>")
    return "\n".join(html)

# ---- Main ----
def main():
    cross_data = load_json(INS_CROSS)
    p5_data = load_json(P5)
    gem_data = load_json(GEM)

    insights = []
    if "insights" in cross_data:
        insights += cross_data["insights"]
    if "insights" in p5_data:
        insights += p5_data["insights"]

    creatives = []
    if "creatives" in p5_data:
        creatives = p5_data["creatives"]
    if "outputs" in gem_data:
        for k, v in gem_data["outputs"].items():
            creatives.append({"type": k, "text": v})

    # ---- HTML Layout ----
    timestamp = p5_data.get("generated_at", datetime.utcnow().isoformat() + "Z")
    html = [
        "<html><head>",
        "<meta charset='UTF-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1.0'>",
        "<title>Executive Report</title>",
        "<style>",
        "body { font-family: Arial, sans-serif; margin: 20px; }",
        "h1 { color: #2c3e50; }",
        "h2 { margin-top: 30px; }",
        "div.card { background: #f9f9f9; border-radius: 8px; padding: 15px; margin: 10px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1);} ",
        "details { margin-top: 10px; }",
        "</style>",
        "</head><body>",
        "<h1>Executive Report</h1>",
        f"<p><em>Generated at: {timestamp}</em></p>",
    ]

    # ---- Phase5 Global KPIs ----
    if "global_summary" in p5_data:
        summary = p5_data["global_summary"]
        html.append("<h2>Phase5 Global Summary</h2><div class='card'><ul>")
        for k, v in summary.items():
            html.append(f"<li><b>{k}:</b> {v}</li>")
        html.append("</ul></div>")

    # ---- Insights ----
    html.append("<h2>Insights</h2>")
    if insights:
        for ins in insights:
            html.append(render_insight(ins))
    else:
        html.append("<div class='card'>⚠️ No insights available</div>")

    # ---- Creatives ----
    html.append("<h2>AI-Generated Creatives</h2>")
    if creatives:
        for c in creatives:
            html.append(f"<div class='card'><b>{c.get('type')}:</b> {c.get('text')}</div>")
    else:
        html.append("<div class='card'>⚠️ No creatives generated</div>")

    html.append("</body></html>")

    OUT.write_text("\n".join(html), encoding="utf-8")
    print("✅ Wrote improved report to", OUT)

if __name__ == "__main__":
    main()
