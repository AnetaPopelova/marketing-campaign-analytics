"""Analýza marketingových kampaní pomocí pandas."""
import pandas as pd


def analyze(df: pd.DataFrame) -> dict:
    total_spend = df["spend"].sum()
    total_revenue = df["revenue"].sum()
    total_impressions = df["impressions"].sum()
    total_clicks = df["clicks"].sum()
    total_conversions = df["conversions"].sum()

    ctr = (total_clicks / total_impressions * 100) if total_impressions else 0.0
    conversion_rate = (total_conversions / total_clicks * 100) if total_clicks else 0.0
    cpc = (total_spend / total_clicks) if total_clicks else 0.0
    cpa = (total_spend / total_conversions) if total_conversions else 0.0
    roas = (total_revenue / total_spend) if total_spend else 0.0

    weekly = (
        df.set_index("date")
        .resample("W")[["spend", "conversions", "revenue"]]
        .sum()
        .reset_index()
    )

    by_channel = df.groupby("channel", as_index=False).agg(
        spend=("spend", "sum"),
        revenue=("revenue", "sum"),
        conversions=("conversions", "sum"),
    )
    by_channel["roas"] = by_channel.apply(
        lambda r: round(r["revenue"] / r["spend"], 2) if r["spend"] else 0.0, axis=1
    )
    by_channel = by_channel.sort_values("spend", ascending=False).reset_index(drop=True)

    by_campaign = df.groupby(["campaign_name", "channel"], as_index=False).agg(
        spend=("spend", "sum"),
        revenue=("revenue", "sum"),
        conversions=("conversions", "sum"),
        clicks=("clicks", "sum"),
        impressions=("impressions", "sum"),
    )
    by_campaign["roas"] = by_campaign.apply(
        lambda r: round(r["revenue"] / r["spend"], 2) if r["spend"] else 0.0, axis=1
    )

    top_campaigns = by_campaign.sort_values("roas", ascending=False).head(8).reset_index(drop=True)
    by_campaign = by_campaign.sort_values("spend", ascending=False).reset_index(drop=True)

    return dict(
        total_spend=total_spend,
        total_revenue=total_revenue,
        total_impressions=int(total_impressions),
        total_clicks=int(total_clicks),
        total_conversions=int(total_conversions),
        ctr=ctr,
        conversion_rate=conversion_rate,
        cpc=cpc,
        cpa=cpa,
        roas=roas,
        weekly=weekly,
        by_channel=by_channel,
        by_campaign=by_campaign,
        top_campaigns=top_campaigns,
        date_from=df["date"].min(),
        date_to=df["date"].max(),
    )
