import streamlit as st
import json
from pathlib import Path

# Paths
P5 = Path("outputs/insights_phase5.json")
CROSS = Path("outputs/combined_insights_cross_market.json")
GEM = Path("outputs/creative_outputs_gemini.json")

def load_json(path):
    if path.exists():
        return json.loads(path.read_text())
    return {}

# Load data
p5_data = load_json(P5)
cross_data = load_json(CROSS)
gem_data = load_json(GEM)

# Combine insights
insights = []
if "insights" in p5_data:
    insights += p5_data["insights"]
if "insights" in cross_data:
    insights += cross_data["insights"]

# Combine creatives
creatives = []
if "creatives" in p5_data:
    creatives += p5_data["creatives"]
if "outputs" in gem_data:
    for k, v in gem_data["outputs"].items():
        creatives.append({"type": k, "text": v})

# ---- Streamlit UI ----
st.set_page_config(page_title="Executive Insights Dashboard", layout="wide")
st.title("📊 Executive Insights Dashboard")
st.write(f"Generated at: {p5_data.get('generated_at','N/A')}")

# Sidebar filters
st.sidebar.header("Filters")
categories = sorted(set(i.get("insight_type","General") for i in insights))
selected_category = st.sidebar.selectbox("Filter by Insight Type", ["All"] + categories)

# Show insights
st.header("🔍 Insights")
for ins in insights:
    if selected_category != "All" and ins.get("insight_type","General") != selected_category:
        continue
    with st.expander(ins.get("title","(untitled)"), expanded=False):
        if "value" in ins:
            st.json(ins["value"])
        if "recommendation" in ins:
            st.markdown(f"**Recommendation:** {ins['recommendation']}")
        if "evidence" in ins:
            st.subheader("Evidence")
            st.json(ins["evidence"])

# Show creatives
if creatives:
    st.header("✨ AI-Generated Creatives")
    for c in creatives:
        st.markdown(f"**{c['type']}**: {c['text']}")
