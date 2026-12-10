"""Turn Meta Ads, Google Ads and GA4 exports into one table:
date | channel | campaign | spend | impressions | clicks | leads
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

COLUMNS = ["date", "channel", "campaign", "spend", "impressions", "clicks", "leads"]

# Each source: {our column: [possible header names in the export]}
MAPS = {
    "meta": {
        "date": ["Day", "Reporting starts", "Date"],
        "campaign": ["Campaign name", "Campaign"],
        "spend": ["Amount spent (INR)", "Amount spent (USD)", "Amount spent (AED)", "Amount spent"],
        "impressions": ["Impressions"],
        "clicks": ["Link clicks", "Clicks (all)"],
        "leads": ["Leads", "Results", "On-Facebook leads", "Website leads"],
    },
    "google_ads": {
        "date": ["Day", "Date"],
        "campaign": ["Campaign"],
        "spend": ["Cost", "Cost (INR)"],
        "impressions": ["Impr.", "Impressions"],
        "clicks": ["Clicks"],
        "leads": ["Conversions", "Conv."],
    },
    "ga4": {
        "date": ["Date"],
        "campaign": ["Session campaign", "Session source / medium", "Session default channel group"],
        "clicks": ["Sessions"],
        "leads": ["Key events", "Conversions", "generate_lead"],
    },
}


def _num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(r"[^\d.\-]", "", regex=True).replace("", "0"), errors="coerce").fillna(0)


def _read(path: Path) -> pd.DataFrame:
    """Google Ads and GA4 exports start with a few title lines; find the real header row."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    start = next((i for i, ln in enumerate(lines) if re.match(r'^"?(Day|Date|Reporting starts)"?,', ln)), 0)
    return pd.read_csv(path, skiprows=start, thousands=",")


def normalize(path: str | Path, source: str) -> pd.DataFrame:
    df = _read(Path(path))
    out = pd.DataFrame()
    for col, options in MAPS[source].items():
        found = next((o for o in options if o in df.columns), None)
        out[col] = df[found] if found else 0
    for col in ("spend", "impressions", "clicks", "leads"):
        out[col] = _num(out[col]) if col in out else 0
    out["date"] = pd.to_datetime(out["date"].astype(str).str.replace(r"^(\d{4})(\d{2})(\d{2})$", r"\1-\2-\3", regex=True),
                                 errors="coerce").dt.date
    out = out.dropna(subset=["date"])
    out = out[~out["campaign"].astype(str).str.lower().isin(["total", "total: account", "grand total"])]
    out["channel"] = {"meta": "Meta Ads", "google_ads": "Google Ads", "ga4": "GA4 (site)"}[source]
    if source == "ga4":
        out["spend"], out["impressions"] = 0.0, 0
    return out[COLUMNS]


def combine(meta=None, google=None, ga4=None) -> pd.DataFrame:
    parts = [normalize(p, s) for p, s in ((meta, "meta"), (google, "google_ads"), (ga4, "ga4")) if p]
    return pd.concat(parts, ignore_index=True).sort_values(["date", "channel"])


def by_channel(df: pd.DataFrame) -> pd.DataFrame:
    t = df.groupby("channel")[["spend", "impressions", "clicks", "leads"]].sum()
    t["ctr_%"] = (100 * t["clicks"] / t["impressions"].where(t["impressions"] > 0)).round(2)
    paid = t["spend"] > 0
    t["cpc"] = (t["spend"] / t["clicks"].where(t["clicks"] > 0)).where(paid).round(2)
    t["cost_per_lead"] = (t["spend"] / t["leads"].where(t["leads"] > 0)).where(paid).round(2)
    return t.sort_values("spend", ascending=False)
