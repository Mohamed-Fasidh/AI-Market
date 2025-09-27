import os, requests, json, time
from pathlib import Path
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()
API_KEY = os.getenv("RAPIDAPI_KEY")
OUT = Path("outputs/rapidapi_appstore.jsonl")

if not API_KEY:
    print("Set RAPIDAPI_KEY in .env before running this script.")
    raise SystemExit(1)

HEADERS = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "appstore-scrapper-api.p.rapidapi.com"
}

# Example app IDs (replace with the ones you need)
APP_IDS = ["364709193", "333903271"]

def fetch_reviews(app_id, page=1):
    """Fetch reviews for a given app ID from RapidAPI."""
    url = "https://appstore-scrapper-api.p.rapidapi.com/v1/app-store-api/reviews"
    params = {
        "id": app_id,
        "sort": "mostRecent",
        "page": str(page),
        "country": "us",
        "lang": "en"
    }

    for attempt in range(4):
        r = requests.get(url, headers=HEADERS, params=params, timeout=20)
        if r.status_code == 200:
            return r.json()
        elif r.status_code in (429, 503):  # rate limits
            time.sleep((attempt+1) * 2)
            continue
        else:
            print("Error", r.status_code, r.text)
            return None
    return None

# Save results
OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open("w") as f:
    for aid in APP_IDS:
        data = fetch_reviews(aid)
        if data:
            f.write(json.dumps({"app_id": aid, "reviews": data}) + "\n")

print("Saved RapidAPI results to", OUT)
