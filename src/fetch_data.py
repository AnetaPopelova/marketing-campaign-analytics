"""Načtení dat marketingových kampaní z Google Sheetu (nebo z ukázkových dat)."""
import io
import os
import re
from pathlib import Path

import pandas as pd
import requests

SAMPLE_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_campaigns.csv"

REQUIRED_COLUMNS = [
    "date",
    "campaign_name",
    "channel",
    "spend",
    "impressions",
    "clicks",
    "conversions",
    "revenue",
]
NUMERIC_COLUMNS = ["spend", "impressions", "clicks", "conversions", "revenue"]


def _clean_numeric(value) -> float:
    """Vyčistí buňky typu '3 540,50 Kč' na float 3540.5. Prázdné/neplatné -> 0."""
    if pd.isna(value):
        return 0.0
    text = re.sub(r"[^\d,.\-]", "", str(value).strip())
    if not text or text == "-":
        return 0.0
    if "," in text and "." not in text:
        text = text.replace(",", ".")
    else:
        text = text.replace(",", "")
    try:
        return float(text)
    except ValueError:
        return 0.0


def load_campaign_data() -> pd.DataFrame:
    """Stáhne CSV export Google Sheetu podle proměnné SHEET_CSV_URL,
    nebo (pokud není nastavená) použije ukázková data pro demo/vývoj.
    """
    sheet_url = os.environ.get("SHEET_CSV_URL", "").strip()
    if sheet_url:
        response = requests.get(sheet_url, timeout=30)
        response.raise_for_status()
        df = pd.read_csv(io.StringIO(response.text))
    else:
        df = pd.read_csv(SAMPLE_DATA_PATH)

    df.columns = [c.strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            "Google Sheet nemá očekávané sloupce. Chybí: "
            + ", ".join(missing)
            + f". Očekávané sloupce jsou: {', '.join(REQUIRED_COLUMNS)}."
        )

    df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["date"])

    for col in NUMERIC_COLUMNS:
        df[col] = df[col].apply(_clean_numeric)

    df["campaign_name"] = df["campaign_name"].astype(str).str.strip()
    df["channel"] = df["channel"].astype(str).str.strip()

    if df.empty:
        raise ValueError("Po vyčištění dat nezbyl žádný platný řádek. Zkontroluj formát sloupce 'date'.")

    return df.sort_values("date").reset_index(drop=True)
