"""python -m mpd --meta m.csv --google g.csv --ga4 a.csv [--sheets]   -> output/unified.csv (+ Google Sheets)"""
import argparse
from pathlib import Path

from dotenv import load_dotenv

from .normalize import by_channel, combine

load_dotenv()
ap = argparse.ArgumentParser()
ap.add_argument("--meta")
ap.add_argument("--google")
ap.add_argument("--ga4")
ap.add_argument("--sheets", action="store_true", help="also push to GOOGLE_SHEET_ID for Looker Studio")
a = ap.parse_args()

df = combine(a.meta, a.google, a.ga4)
Path("output").mkdir(exist_ok=True)
df.to_csv("output/unified.csv", index=False)
print(by_channel(df).to_string())
print(f"\nSaved output/unified.csv ({len(df)} rows)")
if a.sheets:
    from .sheets import push
    print("Google Sheet:", push(df))
