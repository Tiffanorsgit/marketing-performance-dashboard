# Looker Studio version

The same dashboard built in Looker Studio, fed by the unified Google Sheet.

## 1. Data

Run `python -m mpd --meta ... --google ... --ga4 ... --sheets` (or schedule it weekly). The sheet tab `unified` has:
`date | channel | campaign | spend | impressions | clicks | leads`.

Alternative without code: connect Looker Studio directly to **Google Ads**, **GA4** and a **Meta Ads** connector (or a Sheet that a Zapier/Make scenario fills daily), then **Blend** them on `date` + `channel`.

## 2. Calculated fields

| Field | Formula |
| --- | --- |
| Cost per lead | `SUM(spend) / NULLIF(SUM(leads), 0)` |
| CTR | `SUM(clicks) / NULLIF(SUM(impressions), 0)` |
| CPC | `SUM(spend) / NULLIF(SUM(clicks), 0)` |
| Paid channel | `CASE WHEN channel = "GA4 (site)" THEN "No" ELSE "Yes" END` |

## 3. Page layout

1. **Scorecards**: Spend, Leads, Cost per lead (filter: Paid channel = Yes), GA4 key events. Compare to previous period.
2. **Table**: channel × spend, clicks, leads, CTR, CPC, cost per lead, with heatmap on cost per lead.
3. **Time series**: daily spend stacked by channel; weekly cost per lead by channel.
4. **Campaign table**: sorted by cost per lead, so the worst campaigns are easy to spot.
5. **Controls**: date range, channel, campaign.

## 4. Weekly review

- Which channel's cost per lead moved more than 20% vs last week, and why?
- Pause or fix the most expensive campaign; move budget to the cheapest one that still has volume.
- Check that ad leads roughly match GA4 key events; a big gap usually means broken tracking.
