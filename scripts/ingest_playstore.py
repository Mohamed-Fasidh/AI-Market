
import pandas as pd
from pathlib import Path
SRC = Path("data/googleplaystore.csv")
OUT = Path("outputs/playstore_cleaned.csv")
if not SRC.exists():
    print("Place googleplaystore.csv into data/ and re-run")
else:
    df = pd.read_csv(SRC)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    if 'installs' in df.columns:
        df['installs_clean'] = df['installs'].astype(str).str.replace(r"[+,]", "", regex=True).str.replace("Varies with device","0")
        df['installs_clean'] = pd.to_numeric(df['installs_clean'], errors='coerce').fillna(0).astype(int)
    df.to_csv(OUT, index=False)
    print("Wrote cleaned Playstore to", OUT)
