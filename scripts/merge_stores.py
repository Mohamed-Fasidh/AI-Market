import pandas as pd
import json
import os
from fuzzywuzzy import process

# Paths
PLAYSTORE_PATH = "outputs/playstore_cleaned.csv"
APPSTORE_PATH = "data/rapidapi_appstore.json"
OUTPUT_PATH = "outputs/merged_appstore_playstore.csv"

def load_playstore():
    df = pd.read_csv(PLAYSTORE_PATH)
    df = df.rename(columns={
        "App": "app_name",
        "Rating": "rating",
        "Reviews": "reviews",
        "Installs": "installs",
        "Category": "category"
    })
    df["store"] = "Google Play"
    df["app_name_norm"] = df["app_name"].str.lower().str.strip()
    return df[["app_name", "rating", "reviews", "installs", "category", "store", "app_name_norm"]]

def load_appstore():
    with open(APPSTORE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Flatten JSON (RapidAPI returns list of dicts)
    df = pd.json_normalize(data)
    df = df.rename(columns={
        "trackName": "app_name",
        "averageUserRating": "rating",
        "userRatingCount": "reviews",
        "genre": "category"
    })
    df["installs"] = df.get("installs", None)  # Some API doesn’t have installs → leave blank
    df["store"] = "Apple App Store"
    df["app_name_norm"] = df["app_name"].str.lower().str.strip()
    return df[["app_name", "rating", "reviews", "installs", "category", "store", "app_name_norm"]]

def fuzzy_merge(df_play, df_app, threshold=90):
    """
    Fuzzy match app names between Playstore and Appstore.
    """
    merged_rows = []
    app_names_appstore = df_app["app_name_norm"].tolist()

    for _, row in df_play.iterrows():
        name = row["app_name_norm"]
        match, score = process.extractOne(name, app_names_appstore)
        if score >= threshold:
            matched_row = df_app[df_app["app_name_norm"] == match].iloc[0]
            merged_rows.append({
                "google_app_name": row["app_name"],
                "apple_app_name": matched_row["app_name"],
                "rating_google": row["rating"],
                "rating_apple": matched_row["rating"],
                "reviews_google": row["reviews"],
                "reviews_apple": matched_row["reviews"],
                "installs_google": row["installs"],
                "installs_apple": matched_row["installs"],
                "category_google": row["category"],
                "category_apple": matched_row["category"]
            })

    merged_df = pd.DataFrame(merged_rows)
    return merged_df

def main():
    print("🔄 Loading datasets...")
    df_play = load_playstore()
    df_app = load_appstore()

    print("🔍 Performing fuzzy merge...")
    merged_df = fuzzy_merge(df_play, df_app)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    merged_df.to_csv(OUTPUT_PATH, index=False)
    print(f"✅ Merged dataset saved to {OUTPUT_PATH}")
    print(merged_df.head())

if __name__ == "__main__":
    main()
