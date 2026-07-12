"""Vygeneruje statickou HTML prezentaci výsledků do docs/index.html
(publikuje se přes GitHub Pages)."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import plotly.graph_objects as go
from jinja2 import Environment, FileSystemLoader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import analyze
from fetch_data import load_campaign_data

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT / "templates"
OUTPUT_DIR = ROOT / "docs"

FONT_FAMILY = "system-ui, -apple-system, 'Segoe UI', sans-serif"

# Slot 1 (blue) a slot 2 (aqua) z validované kategorické palety, light-mode hex.
# Tmavý režim se přebarvuje v prohlížeči přes JS (viz report.html.jinja).
BLUE = "#2a78d6"
AQUA = "#1baf7a"

CHART_SURFACE = "#fcfcfb"
GRID = "#e1e0d9"
AXIS_LINE = "#c3c2b7"
TEXT_PRIMARY = "#0b0b0b"


def _base_layout(title: str, y_title: str | None = None) -> go.Layout:
    return go.Layout(
        title=dict(text=title, font=dict(size=15, family=FONT_FAMILY, color=TEXT_PRIMARY), x=0, xanchor="left"),
        margin=dict(l=48, r=16, t=48, b=36),
        paper_bgcolor=CHART_SURFACE,
        plot_bgcolor=CHART_SURFACE,
        font=dict(family=FONT_FAMILY, color=TEXT_PRIMARY, size=12),
        xaxis=dict(gridcolor=GRID, linecolor=AXIS_LINE, zeroline=False),
        yaxis=dict(gridcolor=GRID, linecolor=AXIS_LINE, zeroline=False, title=y_title),
        hovermode="x unified",
        showlegend=False,
        height=320,
    )


def line_chart(df, x, y, title, y_title, color) -> go.Figure:
    fig = go.Figure(layout=_base_layout(title, y_title))
    fig.add_trace(
        go.Scatter(
            x=df[x],
            y=df[y],
            mode="lines+markers",
            line=dict(color=color, width=2, shape="spline", smoothing=0.3),
            marker=dict(size=7, color=color),
            hovertemplate="%{x|%d.%m.%Y}<br>%{y:,.0f}<extra></extra>",
        )
    )
    return fig


def horizontal_bar_chart(df, label_col, value_col, title, x_title, color, value_suffix="") -> go.Figure:
    fig = go.Figure(layout=_base_layout(title))
    fig.add_trace(
        go.Bar(
            y=df[label_col],
            x=df[value_col],
            orientation="h",
            marker=dict(color=color, cornerradius=4),
            hovertemplate="%{y}<br>%{x:,.2f}" + value_suffix + "<extra></extra>",
        )
    )
    fig.update_layout(
        yaxis=dict(autorange="reversed", showgrid=False, automargin=True),
        xaxis=dict(gridcolor=GRID, linecolor=AXIS_LINE, title=x_title),
    )
    return fig


def to_div(fig: go.Figure, div_id: str) -> str:
    return fig.to_html(
        full_html=False,
        include_plotlyjs=False,
        div_id=div_id,
        config={"displayModeBar": False, "responsive": True},
    )


def fmt_czk(value: float) -> str:
    return f"{value:,.0f} Kč".replace(",", " ")


def fmt_pct(value: float) -> str:
    return f"{value:.1f} %"


def fmt_num(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ")


def fmt_roas(value: float) -> str:
    return f"{value:.2f}×"


def main() -> None:
    df = load_campaign_data()
    m = analyze(df)

    charts = {
        "spend_trend": to_div(
            line_chart(m["weekly"], "date", "spend", "Týdenní útrata", "Kč", BLUE),
            "chart-spend-trend",
        ),
        "conversions_trend": to_div(
            line_chart(m["weekly"], "date", "conversions", "Týdenní konverze", "počet", AQUA),
            "chart-conversions-trend",
        ),
        "channel_spend": to_div(
            horizontal_bar_chart(m["by_channel"], "channel", "spend", "Útrata podle kanálu", "Kč", BLUE),
            "chart-channel-spend",
        ),
        "top_campaigns": to_div(
            horizontal_bar_chart(
                m["top_campaigns"], "campaign_name", "roas", "TOP kampaně podle ROAS", "ROAS (×)", AQUA, "×"
            ),
            "chart-top-campaigns",
        ),
    }

    kpis = [
        {"key": "spend", "label": "Celková útrata", "value": fmt_czk(m["total_spend"])},
        {"key": "revenue", "label": "Celkové tržby", "value": fmt_czk(m["total_revenue"])},
        {"key": "roas", "label": "ROAS", "value": fmt_roas(m["roas"])},
        {"key": "conversions", "label": "Konverze", "value": fmt_num(m["total_conversions"])},
        {"key": "ctr", "label": "CTR", "value": fmt_pct(m["ctr"])},
        {"key": "cpa", "label": "CPA", "value": fmt_czk(m["cpa"])},
    ]

    # Data na úrovni jednotlivých řádků pro klientské filtrování (chipy kanálů,
    # výběr období) — grafy a KPI se pak v prohlížeči přepočítají přes JS bez buildu.
    raw_records = df.assign(date=df["date"].dt.strftime("%Y-%m-%d"))[
        ["date", "campaign_name", "channel", "spend", "impressions", "clicks", "conversions", "revenue"]
    ].to_dict("records")
    raw_data_json = json.dumps(raw_records, ensure_ascii=False).replace("</", "<\\/")

    table_rows = []
    for row in m["by_campaign"].to_dict("records"):
        table_rows.append(
            {
                "campaign_name": row["campaign_name"],
                "channel": row["channel"],
                "spend": fmt_czk(row["spend"]),
                "revenue": fmt_czk(row["revenue"]),
                "conversions": fmt_num(row["conversions"]),
                "roas": fmt_roas(row["roas"]) if row["spend"] else "—",
            }
        )

    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR), autoescape=True)
    template = env.get_template("report.html.jinja")

    html = template.render(
        kpis=kpis,
        charts=charts,
        table_rows=table_rows,
        raw_data_json=raw_data_json,
        date_from=m["date_from"].strftime("%d.%m.%Y"),
        date_to=m["date_to"].strftime("%d.%m.%Y"),
        generated_at=datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC"),
    )

    OUTPUT_DIR.mkdir(exist_ok=True)
    (OUTPUT_DIR / "index.html").write_text(html, encoding="utf-8")
    print(f"Report vygenerován: {OUTPUT_DIR / 'index.html'}")


if __name__ == "__main__":
    main()
