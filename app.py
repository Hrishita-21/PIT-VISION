"""PIT-VISION: a readable Streamlit dashboard for telemetry-to-engagement decisions."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from data.telemetry import load_telemetry
from models.pit_window import forecast_pit_window
from services.commentary import create_commentary
from services.fan_propensity import FanProfile, score_fan


st.set_page_config(
    page_title="PIT-VISION | F1 Telemetry Desk",
    page_icon="🏁",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def get_telemetry(source: str, driver: str, grand_prix: str, session_name: str) -> tuple[pd.DataFrame, str]:
    return load_telemetry(source, grand_prix=grand_prix, session_name=session_name, driver=driver)


def load_css() -> None:
    css_path = Path(__file__).parent / "assets" / "styles.css"
    st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)


def metric_card(label: str, value: str, note: str) -> str:
    return (
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>'
    )


def chart_layout(fig: go.Figure, height: int = 340) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=20, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Manrope, sans-serif", color="#d9a4ab", size=11),
        legend=dict(orientation="h", y=1.1, x=0, font=dict(size=10)),
        hoverlabel=dict(bgcolor="#24161c", bordercolor="#e22d4f", font_color="#f7f1ee"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="rgba(255,210,220,.12)")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(255,210,220,.08)", zeroline=False)
    return fig


def pace_figure(data: pd.DataFrame) -> go.Figure:
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Scatter(
            x=data["lap"], y=data["lap_time"], mode="lines+markers", name="Lap time",
            line=dict(color="#ff6680", width=3), marker=dict(size=5),
            hovertemplate="Lap %{x}<br>%{y:.3f}s<extra></extra>",
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=data["lap"], y=data["speed"], mode="lines", name="Speed trap",
            line=dict(color="#d9a4ab", width=1.5, dash="dot"),
            hovertemplate="Lap %{x}<br>%{y:.1f} km/h<extra></extra>",
        ),
        secondary_y=True,
    )
    for lap in data.loc[data["event"] == "PIT STOP", "lap"].tolist():
        fig.add_vline(x=lap, line_width=1, line_dash="dash", line_color="#e22d4f")
        fig.add_annotation(x=lap, y=1.03, yref="paper", text="PIT", showarrow=False, font=dict(color="#ff6680", size=10))
    fig.update_yaxes(title_text="Lap time (s)", secondary_y=False)
    fig.update_yaxes(title_text="Speed (km/h)", secondary_y=True, showgrid=False)
    fig.update_xaxes(title_text="Lap")
    return chart_layout(fig, 360)


def degradation_figure(data: pd.DataFrame, threshold: float, prediction: float) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=data["lap"], y=data["pace_loss"], mode="lines+markers", name="Observed degradation",
            line=dict(color="#e22d4f", width=3), marker=dict(size=5),
            hovertemplate="Lap %{x}<br>+%{y:.2f}s/lap<extra></extra>",
        )
    )
    next_lap = int(data["lap"].iloc[-1] + 1)
    fig.add_trace(
        go.Scatter(
            x=[data["lap"].iloc[-1], next_lap], y=[data["pace_loss"].iloc[-1], prediction],
            mode="lines+markers", name="RF forecast",
            line=dict(color="#ffb0bc", width=2, dash="dot"), marker=dict(size=8, symbol="diamond"),
            hovertemplate="Lap %{x}<br>Forecast +%{y:.2f}s/lap<extra></extra>",
        )
    )
    fig.add_hline(y=threshold, line_dash="dash", line_color="#ffb0bc", annotation_text="1.5s decision line", annotation_position="top left")
    fig.update_xaxes(title_text="Lap")
    fig.update_yaxes(title_text="Pace loss vs best lap (s/lap)")
    return chart_layout(fig, 330)


def main() -> None:
    load_css()

    with st.sidebar:
        st.markdown(
            '<div class="brand-lockup"><div class="brand-mark">↗</div><div class="brand-name">PIT—VISION</div></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="eyebrow">Race control / 01</div>', unsafe_allow_html=True)
        st.markdown("### Session controls")
        source = st.radio("Telemetry source", ["Demo telemetry", "FastF1 session"], index=0)
        driver = st.selectbox("Driver", ["VER", "LEC", "HAM"], index=0)
        grand_prix = st.selectbox("Grand Prix", ["Belgian Grand Prix", "Monaco Grand Prix", "British Grand Prix"], index=0)
        session_name = st.selectbox("Session", ["Race", "Qualifying", "Sprint"], index=0)
        persona = st.radio("Commentary audience", ["Analyst", "Casual", "Beginner"], index=0)
        st.divider()
        st.markdown('<div class="eyebrow">Fan signal lab</div>', unsafe_allow_html=True)
        race_interest = st.slider("Race interest", 0, 100, 88)
        driver_affinity = st.slider("Driver affinity", 0, 100, 92)
        recent_engagement = st.slider("Recent engagement", 0, 100, 84)
        purchase_history = st.slider("Purchase history", 0, 100, 62)
        st.caption("Signals are intentionally visible so the score is easy to explain.")

    telemetry, data_source = get_telemetry(source, driver, grand_prix, session_name)
    model = forecast_pit_window(telemetry)
    commentary, retrieved_facts, retrieval_engine = create_commentary(
        telemetry, persona, model.pit_window_open, model.predicted_loss
    )
    fan = score_fan(
        FanProfile(race_interest, driver_affinity, recent_engagement, purchase_history), driver
    )

    latest = telemetry.iloc[-1]
    best_lap = float(telemetry["lap_time"].min())
    current_lap = int(latest["lap"])
    stint_age = int(latest["stint_lap"])
    status_label = "PIT WINDOW OPEN" if model.pit_window_open else "STINT STABLE"
    status_class = "alert-panel" if model.pit_window_open else "panel"

    st.markdown(
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;">'
        '<div class="live-pill"><span class="live-dot"></span>Live decision desk</div>'
        f'<div class="section-note">{data_source} · {grand_prix} · {session_name}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="eyebrow" style="margin-top:1.45rem;">Telemetry → strategy → fan relevance</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">The race, in its decisive seconds.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-subtitle">PIT-VISION turns pace degradation into a pit-stop signal, a grounded commentary moment, and a fan action that feels timely — not intrusive.</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="metric-row">'
        + metric_card("Current lap", f"{current_lap:02d}", f"P{int(latest.position)} · {driver}")
        + metric_card("Best lap", f"{best_lap:.3f}s", "Session benchmark")
        + metric_card("Tyre stint", f"{stint_age:02d} laps", str(latest["compound"]) + " compound")
        + metric_card("Next-lap loss", f"+{model.predicted_loss:.2f}s", "Random Forest forecast")
        + '</div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns([2.15, 1], gap="large")
    with left:
        st.markdown('<div class="section-head"><div><div class="eyebrow">Race trace</div><div class="section-title">Pace and speed tell the same story</div></div><div class="section-note">thin red lines = pit events</div></div>', unsafe_allow_html=True)
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.plotly_chart(pace_figure(telemetry), use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-head"><div><div class="eyebrow">Model signal</div><div class="section-title">Degradation crosses the decision line</div></div><div class="section-note">Random Forest · next lap forecast</div></div>', unsafe_allow_html=True)
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.plotly_chart(degradation_figure(telemetry, model.threshold, model.predicted_loss), use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-head"><div><div class="eyebrow">Telemetry ledger</div><div class="section-title">The exact evidence behind the call</div></div><div class="section-note">last 8 laps</div></div>', unsafe_allow_html=True)
        view = telemetry[["lap", "lap_time", "speed", "compound", "stint_lap", "position", "event"]].tail(8).copy()
        view.columns = ["Lap", "Lap time", "Speed", "Compound", "Stint lap", "Position", "Event"]
        st.dataframe(view, hide_index=True, use_container_width=True, column_config={"Lap time": st.column_config.NumberColumn(format="%.3f s"), "Speed": st.column_config.NumberColumn(format="%.1f km/h")})

    with right:
        st.markdown(f'<div class="{status_class}"><div class="eyebrow">Strategy alert</div><div class="section-title" style="margin-top:.35rem;">{status_label}</div><p style="color:#d9a4ab;font-size:.8rem;line-height:1.55;margin-bottom:0;">Next lap projects <strong style="color:#fff6f4;">+{model.predicted_loss:.2f}s/lap</strong> of degradation against the 1.5s decision line.</p></div>', unsafe_allow_html=True)

        st.markdown('<div class="section-head"><div><div class="eyebrow">GenAI broadcast</div><div class="section-title">Commentary overlay</div></div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="panel"><span class="tag">{persona} voice</span><div class="commentary" style="margin-top:.8rem;">{commentary}</div><div style="margin-top:1rem;"><small>Grounded with {retrieval_engine} · no unsupported race facts</small></div></div>', unsafe_allow_html=True)

        st.markdown('<div class="section-head"><div><div class="eyebrow">Fan engagement</div><div class="section-title">One useful offer, not a takeover</div></div></div>', unsafe_allow_html=True)
        offer_border = "alert-panel" if fan.triggered else "panel"
        trigger_copy = "Targeting unlocked · >70% likelihood" if fan.triggered else "Nurture only · below 70% likelihood"
        st.markdown(f'<div class="{offer_border}"><div style="display:flex;justify-content:space-between;gap:.5rem;align-items:center;"><span class="tag">{trigger_copy}</span><strong style="font-size:1.5rem;">{fan.score}%</strong></div><div style="color:#d9a4ab;font-size:.73rem;margin-top:.7rem;">{", ".join(fan.reasons)}.</div><div class="offer-card"><div><div class="offer-name">{fan.offer["name"]}</div><div class="offer-why">{fan.offer["tag"]} · {fan.offer["price"]}</div></div><div class="offer-price">→</div></div></div>', unsafe_allow_html=True)

        st.markdown('<div class="section-head"><div><div class="eyebrow">Retrieval context</div><div class="section-title">Why the commentary said that</div></div></div>', unsafe_allow_html=True)
        for fact in retrieved_facts:
            st.markdown(f'<div style="border-bottom:1px solid rgba(255,210,220,.1);padding:.55rem 0;color:#b99aa2;font-size:.74rem;line-height:1.45;">{fact}</div>', unsafe_allow_html=True)

    st.markdown('<div style="border-top:1px solid rgba(255,210,220,.12);margin-top:2.5rem;padding-top:1rem;color:#836a72;font-size:.68rem;display:flex;justify-content:space-between;gap:1rem;"><span>PIT-VISION / telemetry intelligence for the paddock and the fan</span><span>Model inputs: lap · compound · stint age · speed</span></div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
