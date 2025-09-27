import streamlit as st
import re
import pandas as pd
import os, json
import plotly.express as px
from groq import Groq
import streamlit.components.v1 as components

# ---- CONFIG ----
os.makedirs("outputs", exist_ok=True)
st.set_page_config(page_title="AI Market Intelligence Explorer", layout="wide")

st.title(" AI-Powered Market Intelligence Explorer")

# ---- DATA PATHS ----
D2C_FILE = "outputs/cleaned_d2c.csv"
MERGED_FILE = "outputs/merged_appstore_playstore.csv"
P5_FILE = "outputs/insights_phase5.json"
EXEC_FILE = "outputs/executive_report.html"
OUTPUT_FILE = "outputs/combined_insights_cross_market.json"

# ---- TABS ----
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Dataset Explorer",
    "📈 D2C Funnel Analysis",
    "🏪 Cross-Market Insights",
    "🎨 AI Creatives",
    "📝 Executive Summary",
    "🔎 Query Interface"   # ✅ fixed missing tab name
])

# =========================================================
# TAB 1: Dataset Explorer
# =========================================================
with tab1:
    st.header("📊 Dataset Explorer")

    uploaded_file = st.file_uploader("Upload a dataset (CSV)", type=["csv"])

    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.success("✅ Dataset loaded!")
        st.dataframe(df.head())

        # ---- BASIC VISUALIZATION ----
        st.subheader("🔍 Basic Data Insights")

        if "Category" in df.columns:
            cat_counts = df["Category"].value_counts().nlargest(10)
            fig = px.bar(cat_counts, x=cat_counts.index, y=cat_counts.values,
                        title="Top 10 Categories", labels={"x": "Category", "y": "Count"})
            st.plotly_chart(fig, use_container_width=True)

        if "Rating" in df.columns and "Installs" in df.columns:
            try:
                df["Installs_clean"] = (
                    df["Installs"].astype(str).str.replace(r"[+,]", "", regex=True).astype(float)
                )
                fig2 = px.scatter(df, x="Rating", y="Installs_clean", color="Category",
                                title="Rating vs Installs", size_max=50, opacity=0.7)
                st.plotly_chart(fig2, use_container_width=True)
            except Exception:
                st.warning("⚠️ Could not parse Installs column.")

        # ---- RUN LLM ANALYSIS ----
        if st.button("🤖 Generate AI Insights with Groq"):
            try:
                stats = {}
                if "Category" in df.columns:
                    stats["top_categories"] = df["Category"].value_counts().head(5).to_dict()
                if "Rating" in df.columns:
                    stats["rating"] = {
                       "mean": round(df["Rating"].mean(), 2),
                       "min": round(df["Rating"].min(), 2),
                       "max": round(df["Rating"].max(), 2)
                 }

                if "Installs" in df.columns:
                    try:
                       df["Installs_clean"] = (
                        df["Installs"].astype(str)
                       .str.replace(r"[+,]", "", regex=True)
                       .astype(float)
                       )
                       stats["installs"] = {
                      "mean": round(float(df["Installs_clean"].mean()), 2),
                      "max": round(float(df["Installs_clean"].max()), 2)
                      }
                    except Exception:
                      pass
                prompt = f"""
                You are an AI market analyst. 
                Analyze this dataset sample:
                {json.dumps(stats, indent=2)}

                Provide 3 key insights with titles and recommendations in JSON format like:
                {{
                  "insights": [
                    {{"title": "...", "recommendation": "..."}}
                  ]
                }}
                """

                client = Groq(api_key=st.secrets["GROQ_API_KEY"])
                chat_completion = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": "You are an AI that must ONLY return valid JSON."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                )

                response = chat_completion.choices[0].message.content.strip()

                try:
                    insights = json.loads(response)
                except json.JSONDecodeError:
                    insights = {"insights": [{"title": "Raw AI Output", "recommendation": response}]}

                with open(OUTPUT_FILE, "w") as f:
                    json.dump(insights, f, indent=2)

                st.success("✅ AI Insights generated!")
            except Exception as e:
                st.error(f"LLM error: {e}")

    # ---- SHOW INSIGHTS ----
    if os.path.exists(OUTPUT_FILE):
        st.subheader("🤖 AI-Generated Insights")
        with open(OUTPUT_FILE, "r") as f:
            insights = json.load(f)
            for i in insights.get("insights", []):
                st.markdown(f"### {i.get('title','No title')}")
                st.write(i.get("recommendation", ""))

        st.download_button("⬇ Download Insights JSON",
                        data=json.dumps(insights, indent=2),
                        file_name="insights.json",
                        mime="application/json")

        # ---- Profiling Report ----
        report_file = "outputs/merged_profile_report.html"
        if os.path.exists(report_file):
            st.subheader("📊 Explore Full Data Profiling Report")

            with open(report_file, "r", encoding="utf-8") as f:
                html_content = f.read()

            # Download option
            st.download_button("⬇ Download Profiling Report (HTML)",
                            data=html_content,
                            file_name="merged_profile_report.html",
                            mime="text/html")

            # Embedded viewer
            st.subheader("📊 Embedded Profiling Report")
            components.html(html_content, height=1000, scrolling=True)
    else:
        st.info("Upload a dataset and run AI analysis to see insights.")

# =========================================================
# TAB 2: D2C Funnel Analysis
# =========================================================
with tab2:
    st.header("📈 D2C Funnel Analysis")
    if os.path.exists(D2C_FILE):
        df = pd.read_csv(D2C_FILE)
        st.dataframe(df.head())

        if "spend_usd" in df.columns and "revenue_usd" in df.columns:
            df["CAC"] = df["spend_usd"] / df["first_purchase"].replace(0, pd.NA)
            df["ROAS"] = df["revenue_usd"] / df["spend_usd"].replace(0, pd.NA)

            fig1 = px.bar(df, x="campaign_id", y="CAC", title="CAC by Campaign")
            fig2 = px.bar(df, x="campaign_id", y="ROAS", title="ROAS by Campaign")
            st.plotly_chart(fig1, use_container_width=True)
            st.plotly_chart(fig2, use_container_width=True)

    else:
        st.info("⚠️ Run Phase 5 ingestion to generate D2C dataset.")

# =========================================================
# TAB 3: Cross-Market Insights
# =========================================================
with tab3:
    st.header("🏪 Cross-Market Insights (Play Store vs App Store)")

    if os.path.exists(MERGED_FILE):
        merged = pd.read_csv(MERGED_FILE)
        st.dataframe(merged.head())

        if "rating_google" in merged.columns and "rating_apple" in merged.columns:
            fig = px.scatter(
                merged, x="rating_google", y="rating_apple",
                hover_data=["google_app_name", "apple_app_name"],
                title="App Ratings: Google vs Apple"
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("⚠️ Run merging script to generate cross-market dataset.")

# =========================================================
# TAB 4: AI Creatives
# =========================================================
with tab4:
    st.header("🎨 AI-Generated Creatives")
    api_key = st.secrets.get("GROQ_API_KEY")
    if not api_key:
        st.warning("⚠ Missing GROQ_API_KEY in Streamlit secrets.")
    else:
        client = Groq(api_key=api_key)

        if st.button("✨ Generate AI Creatives"):
            try:
                # Use merged dataset as context if available
                if os.path.exists(MERGED_FILE):
                    merged = pd.read_csv(MERGED_FILE)
                    sample = merged.head(10).to_dict(orient="records")
                else:
                    sample = []

                prompt = f"""
                You are a creative ad copywriter.
                Based on this merged app dataset sample:
                {sample}

                Generate 3 creative outputs in strict JSON:
                {{
                  "creatives": [
                    {{"type": "ad_headline", "text": "..." }},
                    {{"type": "seo_meta_description", "text": "..." }},
                    {{"type": "product_copy", "text": "..." }}
                  ]
                }}
                """

                chat_completion = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": "Return only valid JSON."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                )

                response = chat_completion.choices[0].message.content.strip()
                clean_response = re.sub(r"^```json|```$", "", response, flags=re.MULTILINE).strip()

                try:
                    creatives = json.loads(clean_response)
                except json.JSONDecodeError:
                    creatives = {"creatives": [{"type": "raw_output", "text": response}]}

                with open(P5_FILE, "w") as f:
                    json.dump(creatives, f, indent=2)

                st.success("✅ AI creatives generated!")

                for c in creatives.get("creatives", []):
                    c_type = c.get("type", "Unknown")
                    c_text = c.get("text", "")
                    st.markdown(f"**{c_type.capitalize()}**: {c_text}")

            except Exception as e:
                st.error(f"LLM error: {e}")

    if os.path.exists(P5_FILE):
        p5 = json.loads(open(P5_FILE).read())
        creatives = p5.get("creatives", [])
        for c in creatives:
            st.markdown(f"**{c['type'].capitalize()}**: {c['text']}")
    else:
        st.info("⚠️ No Phase 5 creatives found. Run insights generation first.")

# =========================================================
# TAB 5: Executive Summary
# =========================================================
with tab5:
    st.header("📝 Executive Summary")

    if os.path.exists(EXEC_FILE):
        with open(EXEC_FILE, "r", encoding="utf-8") as f:
            st.markdown(f.read(), unsafe_allow_html=True) 
    else:
        st.info("⚠️ Run generate_report.py to produce the executive summary.")

# =========================================================
# TAB 6: Query Interface
# =========================================================
with tab6:
    st.header("🔎 Query Interface")

    uploaded_file = st.file_uploader("Upload dataset for querying", type=["csv"], key="query_upload")

    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.success("✅ Dataset ready for queries!")
        st.dataframe(df.head())

        query = st.text_input("Ask a question about the dataset:")

        if st.button("Run Query"):
            if query.strip():
                try:
                    # ---- LLM-powered query answering ----
                    sample = df.head(30).to_dict(orient="records")
                    prompt = f"""
                    You are a data analyst. Answer the user's question about this dataset sample:
                    {sample}

                    Question: {query}

                    Provide the answer in plain text, with insights if possible.
                    """

                    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
                    chat_completion = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "system", "content": "You are a helpful analyst that answers dataset queries."},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.3,
                    )

                    response = chat_completion.choices[0].message.content.strip()
                    st.markdown(f"**Answer:** {response}")

                except Exception as e:
                    st.error(f"LLM query failed: {e}")
            else:
                st.warning("⚠️ Please enter a question.")
    else:
        st.info("Upload a dataset to start querying.")
