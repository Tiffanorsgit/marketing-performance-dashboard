"""Streamlit dashboard: spend, leads and cost per lead by channel."""
import pandas as pd
import plotly.express as px
import streamlit as st

from mpd.normalize import by_channel, combine

st.set_page_config(page_title="Marketing Performance", page_icon="📊", layout="wide")
st.title("📊 Marketing Performance Dashboard")

with st.sidebar:
    st.header("Data")
    meta = st.file_uploader("Meta Ads export (CSV)", type="csv")
    google = st.file_uploader("Google Ads export (CSV)", type="csv")
    ga4 = st.file_uploader("GA4 traffic acquisition (CSV)", type="csv")
    use_sample = st.checkbox("Use sample data", value=not (meta or google or ga4))


def _save(f, name):
    if not f:
        return None
    p = f"output/_{name}.csv"
    import os
    os.makedirs("output", exist_ok=True)
    with open(p, "wb") as out:
        out.write(f.getvalue())
    return p


if use_sample:
    df = combine("sample_exports/meta_ads.csv", "sample_exports/google_ads.csv", "sample_exports/ga4.csv")
    st.caption("Showing sample data (made-up numbers).")
else:
    df = combine(_save(meta, "meta"), _save(google, "google"), _save(ga4, "ga4"))

df["date"] = pd.to_datetime(df["date"])
start, end = st.sidebar.date_input("Date range", (df["date"].min(), df["date"].max()))
df = df[(df["date"] >= pd.Timestamp(start)) & (df["date"] <= pd.Timestamp(end))]

paid = df[df["channel"] != "GA4 (site)"]
spend, leads = paid["spend"].sum(), paid["leads"].sum()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Ad spend", f"₹{spend:,.0f}")
c2.metric("Leads (ads)", f"{leads:,.0f}")
c3.metric("Cost per lead", f"₹{spend / leads:,.0f}" if leads else "–")
site = df[df["channel"] == "GA4 (site)"]
c4.metric("Site key events (GA4)", f"{site['leads'].sum():,.0f}")

st.subheader("By channel")
st.dataframe(by_channel(df), width="stretch")

left, right = st.columns(2)
daily = paid.groupby(["date", "channel"], as_index=False)[["spend", "leads"]].sum()
left.plotly_chart(px.bar(daily, x="date", y="spend", color="channel", title="Daily spend"), width="stretch")
weekly = paid.assign(week=paid["date"].dt.to_period("W").dt.start_time).groupby(["week", "channel"], as_index=False)[["spend", "leads"]].sum()
weekly["cpl"] = weekly["spend"] / weekly["leads"].where(weekly["leads"] > 0)
right.plotly_chart(px.line(weekly, x="week", y="cpl", color="channel", markers=True, title="Weekly cost per lead"),
                   width="stretch")

st.subheader("By campaign")
camp = paid.groupby(["channel", "campaign"])[["spend", "clicks", "leads"]].sum()
camp["cost_per_lead"] = (camp["spend"] / camp["leads"].where(camp["leads"] > 0)).round(0)
st.dataframe(camp.sort_values("cost_per_lead"), width="stretch")
