# Marketing Performance Dashboard

Combines **Meta Ads**, **Google Ads** and **GA4** data into one view of **spend, leads and cost per lead by channel**, so budget decisions are made from one number per channel instead of three different platforms.

```
Meta Ads export ─┐
Google Ads export┼─► normalise (header detection, number cleanup, date formats) ─► unified table
GA4 export ──────┘                                                                 │
                                    Streamlit dashboard ◄──────────────────────────┤
                                    Google Sheets ─► Looker Studio ◄───────────────┘
```

## Run the dashboard

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python -m mpd.sample_data        # sample exports with made-up numbers
streamlit run dashboard.py
```

Upload your own exports in the sidebar, or tick **Use sample data**.

## Build the unified table (for Sheets / Looker Studio)

```bash
python -m mpd --meta meta.csv --google google_ads.csv --ga4 ga4.csv            # output/unified.csv
python -m mpd --meta meta.csv --google google_ads.csv --ga4 ga4.csv --sheets   # also push to Google Sheets
```

Looker Studio setup (calculated fields, layout, weekly review): [docs/looker-studio.md](docs/looker-studio.md).

## Which exports

| Source | Where | Columns used |
| --- | --- | --- |
| Meta Ads | Ads Manager → Reports → breakdown by Day, export CSV | Day, Campaign name, Amount spent, Impressions, Link clicks, Leads/Results |
| Google Ads | Campaigns → segment by Day → Download CSV | Day, Campaign, Cost, Impr., Clicks, Conversions |
| GA4 | Reports → Traffic acquisition → Share → Download CSV | Date, Session default channel group, Sessions, Key events |

Paid totals (spend, leads, cost per lead) use the ad platforms only; GA4 is shown separately as on-site key events, so leads are not counted twice.

## Tests

```bash
pytest
```
