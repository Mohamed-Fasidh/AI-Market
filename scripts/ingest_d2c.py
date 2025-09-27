
import pandas as pd
from pathlib import Path
OUT = Path("outputs/cleaned_d2c.csv")
SRC = Path("data/Kasparro_Phase5_D2C.xlsx")
if not SRC.exists():
    print("Place Kasparro_Phase5_D2C.xlsx into data/ and re-run")
else:
    df = pd.ExcelFile(SRC).parse(0)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    # basic cleaning, keep as-is for phase5 scripts
    df.to_csv(OUT, index=False)
    print("Wrote cleaned D2C to", OUT)
