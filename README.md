# Analýza marketingových kampaní z Google Sheetu

Studentská šablona aplikace, která:

1. Načte data o marketingových kampaních z **Google Sheetu**, do kterého firma
   (klient/business) průběžně doplňuje čísla o svých kampaních.
2. Provede v **Pythonu (pandas)** analýzu — útratu, tržby, ROAS, CTR, konverzní
   poměr, trendy v čase, srovnání kanálů a kampaní.
3. Vygeneruje interaktivní **HTML report** (Plotly grafy, KPI dlaždice, tabulka)
   a přes **GitHub Actions** ho automaticky nasadí na **GitHub Pages**.

Report se přegeneruje při každém pushi do `main`, jednou denně automaticky
(6:00 UTC), nebo ručně tlačítkem "Run workflow".

## Jak to funguje — struktura projektu

```
data/sample_campaigns.csv   # ukázková demo data (použijí se, pokud sheet není připojen)
scripts/generate_sample_data.py
src/fetch_data.py           # stažení a vyčištění dat z Google Sheetu
src/analyze.py              # pandas analýza -> KPI a agregace
src/build_report.py         # sestavení grafů + vyrenderování HTML
templates/report.html.jinja # šablona a styl reportu
.github/workflows/deploy.yml
docs/index.html             # vygenerovaný report (publikuje se jako GitHub Pages)
```

## 1. Připrav Google Sheet (pro business/klienta)

List musí mít v prvním řádku přesně tyto sloupce (pořadí nezáleží):

| date       | campaign_name       | channel       | spend | impressions | clicks | conversions | revenue |
|------------|----------------------|---------------|-------|-------------|--------|-------------|---------|
| 2026-06-01 | Letní výprodej        | Facebook Ads  | 3540  | 118000      | 2100   | 84          | 79800   |

- **date** — datum (jeden řádek = jeden týden/den dané kampaně)
- **campaign_name** — název kampaně
- **channel** — kanál (Facebook Ads, Google Ads, Instagram Ads, TikTok Ads, Email, YouTube Ads, …)
- **spend** — útrata za dané období
- **impressions**, **clicks**, **conversions** — počty
- **revenue** — tržby přiřazené dané kampani

Čísla ideálně zadávejte jako obyčejné hodnoty bez měny (`3540`, ne `3 540 Kč`) —
aplikace si s mezerami, čárkami a "Kč" poradí, ale čistá čísla jsou nejspolehlivější.

### Zpřístupnění listu aplikaci

1. V Sheetu: **Soubor → Sdílet → Sdílet s ostatními** → nastav "Kdokoli s
   odkazem" na roli **Čtenář**.
2. Sestav CSV export odkaz podle vzoru:
   `https://docs.google.com/spreadsheets/d/<ID_LISTU>/export?format=csv&gid=<GID_ZALOZKY>`
   - `<ID_LISTU>` najdeš v URL listu mezi `/d/` a `/edit`.
   - `<GID_ZALOZKY>` najdeš v URL za `#gid=` (na aktivní záložce).

## 2. Připoj list k aplikaci

V GitHub repozitáři: **Settings → Secrets and variables → Actions → Variables
→ New repository variable**

- Name: `SHEET_CSV_URL`
- Value: CSV odkaz z kroku výše

Bez nastavené proměnné aplikace použije ukázková demo data z
`data/sample_campaigns.csv`, takže funguje "z krabice" i bez připojeného Sheetu.

## 3. Zapni GitHub Pages

**Settings → Pages → Source: GitHub Actions.**

Po prvním pushi do `main` (nebo ručním spuštění workflow v záložce Actions)
se report objeví na `https://<uzivatel>.github.io/<repo>/`.

## Lokální vývoj

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# volitelné: vlastní sheet místo demo dat
export SHEET_CSV_URL="https://docs.google.com/spreadsheets/d/.../export?format=csv&gid=0"

python src/build_report.py
open docs/index.html   # macOS; na Linuxu použij xdg-open
```

Demo data lze přegenerovat příkazem `python scripts/generate_sample_data.py`.

## Přizpůsobení pro jiné zadání

Šablona je postavená na marketingových datech (kampaně/kanály/ROAS), ale dá se
snadno přepsat na jiné téma (prodej, docházka, zásoby...):

- Uprav `REQUIRED_COLUMNS` v [src/fetch_data.py](src/fetch_data.py) podle sloupců vašeho Sheetu.
- Uprav výpočty v [src/analyze.py](src/analyze.py) (jiné KPI, jiné agregace).
- Uprav grafy a popisky v [src/build_report.py](src/build_report.py) a [templates/report.html.jinja](templates/report.html.jinja).
