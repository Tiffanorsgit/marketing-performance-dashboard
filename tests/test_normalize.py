from mpd.normalize import by_channel, combine, normalize


def test_each_export_normalizes():
    m = normalize("sample_exports/meta_ads.csv", "meta")
    g = normalize("sample_exports/google_ads.csv", "google_ads")   # has title lines and "1,234.00" numbers
    a = normalize("sample_exports/ga4.csv", "ga4")                 # has comment lines and 20261101 dates
    assert len(m) == 60 and len(g) == 60 and len(a) == 120
    assert g["spend"].min() > 0 and str(a["date"].iloc[0]) == "2026-11-01"


def test_channel_table():
    t = by_channel(combine("sample_exports/meta_ads.csv", "sample_exports/google_ads.csv", "sample_exports/ga4.csv"))
    assert set(t.index) == {"Meta Ads", "Google Ads", "GA4 (site)"}
    row = t.loc["Meta Ads"]
    assert abs(row["cost_per_lead"] - row["spend"] / row["leads"]) < 0.01
