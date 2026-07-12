"""Vygeneruje ukázková marketingová data do data/sample_campaigns.csv.

Slouží jako demo náhrada za skutečný Google Sheet, dokud studenti nepřipojí
vlastní list. Deterministické (fixní seed), takže výstup je vždy stejný.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_campaigns.csv"

# (campaign_name, channel, weekly_spend, cpm, ctr, cvr, aov)
CAMPAIGNS = [
    ("Letní výprodej", "Facebook Ads", 3500, 150, 0.018, 0.040, 950),
    ("Google Search Brand", "Google Ads", 5200, 220, 0.032, 0.060, 1100),
    ("Google Shopping", "Google Ads", 4300, 260, 0.024, 0.045, 1250),
    ("Instagram Stories Léto", "Instagram Ads", 2800, 140, 0.015, 0.035, 880),
    ("TikTok Gen Z", "TikTok Ads", 1800, 90, 0.021, 0.028, 650),
    ("Newsletter Léto", "Email", 300, 20, 0.045, 0.080, 1050),
    ("YouTube Bumper", "YouTube Ads", 2400, 180, 0.009, 0.030, 990),
    ("Facebook Retargeting", "Facebook Ads", 2100, 130, 0.026, 0.070, 1020),
]

WEEKS = 10


def jitter(value, spread=0.18):
    return value * random.uniform(1 - spread, 1 + spread)


def main():
    today = date.today()
    last_sunday = today - timedelta(days=(today.weekday() + 1) % 7)
    week_starts = [last_sunday - timedelta(weeks=w) for w in range(WEEKS - 1, -1, -1)]

    rows = []
    for campaign_name, channel, base_spend, cpm, ctr, cvr, aov in CAMPAIGNS:
        for week_start in week_starts:
            spend = round(jitter(base_spend), 2)
            impressions = round(spend / cpm * 1000)
            clicks = round(impressions * jitter(ctr, 0.15))
            conversions = round(clicks * jitter(cvr, 0.2))
            revenue = round(conversions * jitter(aov, 0.1), 2)
            rows.append(
                {
                    "date": week_start.isoformat(),
                    "campaign_name": campaign_name,
                    "channel": channel,
                    "spend": spend,
                    "impressions": impressions,
                    "clicks": clicks,
                    "conversions": conversions,
                    "revenue": revenue,
                }
            )

    rows.sort(key=lambda r: (r["date"], r["campaign_name"]))

    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["date", "campaign_name", "channel", "spend", "impressions", "clicks", "conversions", "revenue"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Vygenerováno {len(rows)} řádků do {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
