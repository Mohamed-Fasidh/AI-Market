import pandas as pd
from pathlib import Path
from ydata_profiling import ProfileReport

# --- Config ---
APPSTORE_FILE = Path("data/appstore.csv")
PLAYSTORE_FILE = Path("data/googleplaystore.csv")
OUT = Path("outputs/merged_appstore_playstore.csv")
REPORT = Path("outputs/merged_profile_report.html")
OUT.parent.mkdir(exist_ok=True, parents=True)

if not APPSTORE_FILE.exists() or not PLAYSTORE_FILE.exists():
    print("⚠️ Please make sure data/appstore.csv and data/googleplaystore.csv exist.")
else:
    # Load datasets
    appstore = pd.read_csv(APPSTORE_FILE)
    playstore = pd.read_csv(PLAYSTORE_FILE)

    print("App Store columns:", list(appstore.columns))
    print("Play Store columns:", list(playstore.columns))

    # --- Normalize names for matching ---
    appstore["app_name_norm"] = appstore["App"].astype(str).str.lower().str.strip()
    playstore["app_name_norm"] = playstore["App"].astype(str).str.lower().str.strip()

    # --- Merge on normalized app name ---
    merged = pd.merge(
        playstore,
        appstore,
        on="app_name_norm",
        suffixes=("_google", "_apple"),
        how="inner"
    )

    # --- Define flexible column mappings ---
    keep_cols = {
        "App_google": "google_app_name",
        "Category": "google_category",
        "Rating_google": "rating_google",
        "Reviews": "reviews_google",
        "Installs": "installs_google",
        "App_apple": "apple_app_name",
        "Primary_Genre": "apple_category",
        "Rating_apple": "rating_apple",
        "Rating Count": "reviews_apple",
    }

    existing_cols = [c for c in keep_cols.keys() if c in merged.columns]
    merged = merged[existing_cols].rename(columns=keep_cols)

    # Save merged dataset
    merged.to_csv(OUT, index=False)
    print(f"✅ Merged dataset written to {OUT}, shape={merged.shape}")

    # --- Generate profiling report ---
    print("🔎 Generating profiling report...")
    profile = ProfileReport(merged, title="Merged App Store + Play Store Report", explorative=True)
    profile.to_file(REPORT)
    print(f"📊 Profiling report saved to {REPORT}")
