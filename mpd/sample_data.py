"""Write SAMPLE exports in the same format as the real ones (made-up numbers for the demo)."""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np

rng = np.random.default_rng(3)
days = [dt.date(2026, 11, 1) + dt.timedelta(d) for d in range(30)]
out = Path("sample_exports")
out.mkdir(exist_ok=True)

with open(out / "meta_ads.csv", "w", encoding="utf-8") as f:
    f.write("Day,Campaign name,Amount spent (INR),Impressions,Link clicks,Leads\n")
    for d in days:
        for camp, budget, cpl in (("Leadgen - Chennai - Lookalike", 1500, 120), ("Retargeting - Site visitors", 600, 70)):
            spend = round(budget * rng.uniform(.8, 1.1), 2)
            impr = int(spend * rng.uniform(5, 8))
            f.write(f"{d},{camp},{spend},{impr},{int(impr * rng.uniform(.01, .02))},{rng.poisson(spend / cpl)}\n")

with open(out / "google_ads.csv", "w", encoding="utf-8") as f:
    f.write("Campaign performance report\n\"November 1, 2026 - November 30, 2026\"\n")
    f.write("Day,Campaign,Cost,Impr.,Clicks,Conversions\n")
    for d in days:
        for camp, budget, cpl in (("Search - Brand", 400, 60), ("Search - Generic services", 1200, 180)):
            cost = round(budget * rng.uniform(.85, 1.1), 2)
            impr = int(cost * rng.uniform(1.5, 3))
            f.write(f"{d},{camp},\"{cost:,.2f}\",{impr},{int(impr * rng.uniform(.04, .09))},{rng.poisson(cost / cpl):.2f}\n")

with open(out / "ga4.csv", "w", encoding="utf-8") as f:
    f.write("# ----------------------------------------\n# Traffic acquisition\n# ----------------------------------------\n")
    f.write("Date,Session default channel group,Sessions,Key events\n")
    for d in days:
        for ch, s in (("Paid Social", 180), ("Paid Search", 140), ("Organic Search", 220), ("Direct", 90)):
            sessions = rng.poisson(s)
            f.write(f"{d:%Y%m%d},{ch},{sessions},{rng.binomial(sessions, .03)}\n")

print("Sample exports written to sample_exports/ (made-up data)")
