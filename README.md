
# AI Market Intelligence - Final Package

This package contains the full pipeline for the Applied AI Engineer assignment: ingestion, cleaning, merging,
insights generation, Phase 5 funnel & SEO analysis, creative generation, and reporting. Two steps require
local execution because they call external APIs (RapidAPI and Groq).

## Folder layout
- data/                 -> place your datasets here (googleplaystore.csv, Kasparro_Phase5_D2C.xlsx)
- outputs/              -> generated outputs (cleaned datasets, insights, creatives, reports)
- scripts/              -> ingestion, merge, LLM, and reporting scripts
- notebooks/            -> optional analysis notebooks
- .env.example          -> environment variable template

## Prerequisites
- Python 3.10+
- Create virtualenv and install dependencies:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Required environment variables
Create a `.env` file in the project root with:
```
GROQ_API_KEY=your_groq_api_key_here
RAPIDAPI_KEY=your_rapidapi_key_here
```

## Runbook to complete pending steps (one-liners)
1. Clean D2C and Playstore data:
```bash
python scripts/ingest_d2c.py
python scripts/ingest_playstore.py
```
2. Fetch App Store data via RapidAPI (run locally because this environment cannot call external APIs):
```bash
python scripts/ingest_rapidapi_appstore.py
# This writes outputs/rapidapi_appstore.jsonl
```
3. Merge datasets and generate insights (includes Phase5 funnel + SEO):
```bash
python scripts/merge_insights.py
python scripts/generate_phase5_insights.py
```
4. Generate LLM-enhanced creatives & executive narrative with Gemini:
```bash
python scripts/generate_with_groq.py

5. Regenerate the executive report (includes Groq outputs if present):
```bash
python scripts/generate_report.py
```
6. Run the Streamlit UI to explore insights:
```bash
streamlit run app.py
```

## Notes on security
- Do NOT commit `.env` to source control.



