import streamlit as st
import pandas as pd
import folium
import numpy as np
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster, HeatMap
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
st.set_page_config(
    page_title="AI Crime Sentinel - Coimbatore",
    page_icon="icon.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CONFIG & STYLING ----------------
st.set_page_config(page_title="AI Crime Sentinel - Coimbatore", layout="wide", initial_sidebar_state="expanded")

# ── CLEAN WHITE THEME ─────────────────────────────────────────────────────────
# Primary BG   : #ffffff  (pure white)
# Card BG      : #f4f7ff  (soft blue-white)
# Sidebar BG   : #eef2ff  (light lavender)
# Accent       : #2563eb  (strong blue)
# Alert Red    : #ef4444
# Text primary : #0f172a  (near black)
# Text muted   : #64748b  (slate grey)
# Border       : #cbd5e1
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&family=Share+Tech+Mono&display=swap');

    html, body, [class*="css"] {
        font-family: 'Rajdhani', sans-serif;
        background-color: #ffffff;
        color: #0f172a;
    }
    .stApp {
        background: linear-gradient(160deg, #ffffff 0%, #f0f4ff 60%, #e8eeff 100%);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #eef2ff 0%, #e0e8ff 100%);
        border-right: 2px solid #2563eb33;
    }
    [data-testid="stSidebar"] * { color: #0f172a !important; }
    [data-testid="stSidebar"] label { color: #2563eb !important; font-weight: 600; }

    /* Metric Cards */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #ffffff, #f0f4ff);
        border: 1px solid #cbd5e1;
        border-top: 3px solid #2563eb;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 16px rgba(37,99,235,0.10);
    }
    [data-testid="metric-container"] label {
        color: #2563eb !important;
        font-size: 13px !important;
        letter-spacing: 1px;
        font-weight: 600;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #0f172a !important;
        font-size: 32px !important;
        font-weight: 700;
    }
    [data-testid="metric-container"] [data-testid="stMetricDelta"] {
        color: #2563eb !important;
        font-weight: 600;
    }

    /* Alert Cards */
    .alert-card {
        background: linear-gradient(135deg, #fff0f0, #ffe4e4);
        border-left: 4px solid #ef4444;
        border-radius: 8px;
        padding: 11px 15px;
        margin: 7px 0;
        font-family: 'Share Tech Mono', monospace;
        font-size: 12px;
        color: #7f1d1d;
        box-shadow: 0 2px 10px rgba(239,68,68,0.12);
        line-height: 1.6;
    }
    .alert-card.medium {
        border-left-color: #f59e0b;
        color: #78350f;
        background: linear-gradient(135deg, #fffbeb, #fef3c7);
        box-shadow: 0 2px 10px rgba(245,158,11,0.12);
    }
    .alert-card.low {
        border-left-color: #10b981;
        color: #064e3b;
        background: linear-gradient(135deg, #ecfdf5, #d1fae5);
        box-shadow: 0 2px 10px rgba(16,185,129,0.10);
    }

    /* Section Headers */
    .section-header {
        font-family: 'Share Tech Mono', monospace;
        font-size: 12px;
        letter-spacing: 3px;
        color: #2563eb;
        text-transform: uppercase;
        border-bottom: 2px solid #2563eb22;
        padding-bottom: 7px;
        margin-bottom: 14px;
    }

    /* Prediction Cards */
    .prediction-card {
        background: linear-gradient(135deg, #f8faff, #eef2ff);
        border: 1px solid #c7d2fe;
        border-radius: 10px;
        padding: 14px 16px;
        margin: 8px 0;
        position: relative;
        overflow: hidden;
        box-shadow: 0 2px 10px rgba(37,99,235,0.07);
    }
    .prediction-card::before {
        content: '';
        position: absolute;
        top: 0; left: -100%;
        width: 100%; height: 2px;
        background: linear-gradient(90deg, transparent, #2563eb, #60a5fa, transparent);
        animation: scan 2.5s linear infinite;
    }
    @keyframes scan {
        0%   { left: -100%; }
        100% { left: 100%; }
    }

    /* Patrol Steps */
    .patrol-step {
        background: #f8faff;
        border: 1px solid #cbd5e1;
        border-radius: 7px;
        padding: 9px 13px;
        margin: 5px 0;
        display: flex;
        align-items: center;
        font-family: 'Share Tech Mono', monospace;
        font-size: 12px;
        color: #0f172a;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #2563eb, #1d4ed8);
        color: #ffffff;
        border: 1px solid #2563eb;
        border-radius: 8px;
        font-family: 'Rajdhani', sans-serif;
        font-weight: 700;
        letter-spacing: 1px;
        transition: all 0.25s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #1d4ed8, #1e40af);
        box-shadow: 0 0 18px rgba(37,99,235,0.35);
        border-color: #1d4ed8;
        color: #ffffff;
    }

    /* Emergency SOS */
    .sos-button > button {
        background: linear-gradient(135deg, #dc2626, #991b1b) !important;
        color: #ffffff !important;
        border-color: #ef4444 !important;
        font-size: 17px !important;
        letter-spacing: 3px !important;
        box-shadow: 0 0 20px rgba(239,68,68,0.3) !important;
    }
    .sos-button > button:hover {
        box-shadow: 0 0 36px rgba(239,68,68,0.55) !important;
    }

    /* Map Container */
    .map-container {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #cbd5e1;
        box-shadow: 0 4px 20px rgba(37,99,235,0.10);
    }

    /* Strobe */
    @keyframes strobe {
        0%   { background-color: transparent; }
        50%  { background-color: rgba(239,68,68,0.18); }
        100% { background-color: transparent; }
    }
    .strobe-active {
        animation: strobe 0.4s infinite;
        position: fixed;
        top: 0; left: 0; width: 100%; height: 100%;
        z-index: 9999; pointer-events: none;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 5px; }
    ::-webkit-scrollbar-track { background: #f0f4ff; }
    ::-webkit-scrollbar-thumb { background: #2563eb55; border-radius: 3px; }

    /* Divider */
    hr { border-color: #e2e8f0 !important; }

    /* Typography */
    h1 { font-family: 'Rajdhani', sans-serif; font-weight: 700; letter-spacing: 2px; color: #0f172a !important; }
    h2, h3, h4 { font-family: 'Rajdhani', sans-serif; font-weight: 600; color: #1e3a5f !important; }
    p, span, div { color: #0f172a; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #f0f4ff;
        border-bottom: 2px solid #e2e8f0;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #64748b;
        font-family: 'Rajdhani', sans-serif;
        font-weight: 700;
        letter-spacing: 1px;
        padding: 8px 20px;
        border-radius: 6px 6px 0 0;
        font-size: 14px;
    }
    .stTabs [aria-selected="true"] {
        color: #2563eb !important;
        background-color: #ffffff !important;
        border-bottom: 2px solid #2563eb !important;
    }

    /* Dataframe */
    [data-testid="stDataFrame"] {
        border: 1px solid #cbd5e1;
        border-radius: 8px;
    }

    /* Input labels */
    label { color: #2563eb !important; font-weight: 600; letter-spacing: 0.5px; }

    /* Selectbox / multiselect tags */
    [data-baseweb="tag"] { background-color: #dbeafe !important; color: #1e40af !important; }
    [data-baseweb="select"] { background-color: #f8faff !important; }

    /* Caption / small text */
    .stCaption, small { color: #64748b !important; }
</style>
""", unsafe_allow_html=True)

# ── Plotly theme helpers ──────────────────────────────────────────────────────
PLOT_BG  = "#f8faff"
PAPER_BG = "#ffffff"
GRID_CLR = "#e2e8f0"
TEXT_CLR = "#0f172a"
ACCENT   = "#2563eb"
FONT_FAM = "Rajdhani"

def navy_layout(**kwargs):
    base = dict(
        plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
        font=dict(family=FONT_FAM, color=TEXT_CLR),
        margin=dict(l=12, r=12, t=16, b=12),
        xaxis=dict(gridcolor=GRID_CLR, color=TEXT_CLR, linecolor=GRID_CLR),
        yaxis=dict(gridcolor=GRID_CLR, color=TEXT_CLR, linecolor=GRID_CLR),
    )
    base.update(kwargs)
    return base

# ── Load & Enrich Data ────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    np.random.seed(42)
    random.seed(42)
    try:
        data = pd.read_csv("crime_data.csv")
    except FileNotFoundError:
        st.error("crime_data.csv not found. Place it in the same folder as app.py")
        st.stop()

    n = len(data)

    if "Date" not in data.columns:
        weights = [1,1,2,2,3,3,3,3,2,2,1,1]
        months  = random.choices(range(1,13), weights=weights, k=n)
        days    = [random.randint(1, 28) for _ in range(n)]
        data["Date"] = [datetime(2024, m, d) for m, d in zip(months, days)]
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce").fillna(pd.Timestamp("2024-06-15"))

    if "Time" not in data.columns:
        hour_weights = [1,1,1,1,1,1,2,2,2,2,2,2,3,3,3,4,4,5,5,4,3,3,2,2]
        hours   = random.choices(range(24), weights=hour_weights, k=n)
        minutes = [random.randint(0,59) for _ in range(n)]
        data["Time"] = [f"{h:02d}:{m:02d}" for h, m in zip(hours, minutes)]

    if "Severity" not in data.columns:
        sev_map = {
            "Robbery":"High","Assault":"High","Burglary":"High","Drug Offense":"High",
            "Vehicle Theft":"Medium","Chain Snatching":"Medium","Theft":"Medium",
            "Eve Teasing":"Medium","Vandalism":"Low","Fraud":"Low",
        }
        data["Severity"] = data["Crime"].map(sev_map).fillna(
            pd.Series(random.choices(["High","Medium","Low"], weights=[25,45,30], k=n), index=data.index)
        )

    if "Status" not in data.columns:
        data["Status"] = random.choices(
            ["Open","Under Investigation","Resolved"], weights=[30,40,30], k=n
        )
    return data

data = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="section-header">⚙ CONTROL PANEL</div>', unsafe_allow_html=True)

    st.markdown("**📅 Date Range**")
    min_date = data["Date"].min().date()
    max_date = data["Date"].max().date()
    date_from = st.date_input("From", min_date, min_value=min_date, max_value=max_date)
    date_to   = st.date_input("To",   max_date, min_value=min_date, max_value=max_date)

    st.markdown("**🔍 Crime Type**")
    all_crimes = sorted(data["Crime"].unique())
    selected_crimes = st.multiselect("Select crimes", all_crimes, default=all_crimes)

    st.markdown("**📍 Area**")
    all_areas = sorted(data["Area"].unique())
    selected_areas = st.multiselect("Select areas", all_areas, default=all_areas)

    st.markdown("**⚠️ Severity**")
    selected_severity = st.multiselect("Select severity", ["High","Medium","Low"], default=["High","Medium","Low"])

    st.divider()
    st.markdown('<div class="section-header">📡 MAP LAYERS</div>', unsafe_allow_html=True)
    show_heatmap  = st.toggle("Heatmap Layer",   value=True)
    show_clusters = st.toggle("Crime Clusters",  value=True)
    show_radar    = st.toggle("Risk Radar Zones", value=True)
    show_patrol   = st.toggle("Patrol Routes",   value=False)

    st.divider()
    st.markdown(
        f'<div style="font-family:\'Share Tech Mono\',monospace;font-size:10px;'
        f'color:#2a4a70;text-align:center;line-height:1.9;">'
        f'LAST SYNC: {datetime.now().strftime("%H:%M:%S")}<br>'
        f'STATUS: <span style="color:#10b981;">ONLINE ●</span></div>',
        unsafe_allow_html=True
    )

# ── Filter ────────────────────────────────────────────────────────────────────
mask = (
    (data["Date"].dt.date >= date_from) &
    (data["Date"].dt.date <= date_to) &
    (data["Crime"].isin(selected_crimes)) &
    (data["Area"].isin(selected_areas)) &
    (data["Severity"].isin(selected_severity))
)
filtered    = data[mask].copy()
crime_count = filtered.groupby("Area").size()

# ── Header ────────────────────────────────────────────────────────────────────
st.image("icon.png", width=120)
st.markdown("# 🚔 AI CRIME SENTINEL")
st.markdown(
    '<div style="font-family:\'Share Tech Mono\',monospace;font-size:11px;'
    'color:#2a4a70;letter-spacing:2px;margin-bottom:22px;">'
    'COIMBATORE DIVISION — TACTICAL INTELLIGENCE SYSTEM v2.0</div>',
    unsafe_allow_html=True
)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("🚨 Total Crimes",  len(filtered), delta="-4% this week")
c2.metric("📍 Active Areas",  filtered["Area"].nunique())
c3.metric("⚖ Crime Types",    filtered["Crime"].nunique())
c4.metric("🔴 High Severity", len(filtered[filtered["Severity"]=="High"]))
c5.metric("📂 Open Cases",    len(filtered[filtered["Status"]=="Open"]))

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️  LIVE MAP", "🔮  AI FORECAST", "🚔  PATROL OPTIMIZER", "📈  TREND ANALYSIS"
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — LIVE MAP
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    user_lat = st.session_state.get("lat", 11.0168)
    user_lon = st.session_state.get("lon", 76.9558)
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.markdown('<div class="section-header">🗺 LIVE RISK HEATMAP</div>', unsafe_allow_html=True)
        severity_color = {"High": "#ff4757", "Medium": "#ffa502", "Low": "#2ed573"}

        m = folium.Map(location=[user_lat, user_lon], zoom_start=12, tiles="CartoDB Voyager")

        # Risk-colored heatmap per severity
        if show_heatmap and len(filtered) > 0:
            for sev, clr1, clr2 in [("High","#ff4757","#c0392b"), ("Medium","#ffa502","#e67e00"), ("Low","#2ed573","#1abc9c")]:
                sev_data = filtered[filtered["Severity"] == sev][["Latitude","Longitude"]].values.tolist()
                if sev_data:
                    HeatMap(sev_data, radius=28, blur=22, min_opacity=0.3,
                            gradient={"0.4": clr1, "1.0": clr2}).add_to(m)

        # Color-coded crime dots by severity
        if show_clusters and len(filtered) > 0:
            for _, row in filtered.iterrows():
                fc = severity_color.get(row.get("Severity", "Medium"), "#ffa502")
                folium.CircleMarker(
                    location=[row["Latitude"], row["Longitude"]],
                    radius=5, color="#ffffff", weight=0.5,
                    fill=True, fill_color=fc, fill_opacity=0.85,
                    popup=folium.Popup(
                        f"<b>{row['Crime']}</b><br>Area: {row['Area']}<br>"
                        f"Severity: {row.get('Severity','N/A')}<br>Date: {str(row['Date'])[:10]}",
                        max_width=200
                    )
                ).add_to(m)

        # Risk zones: color by incident count — red=high, yellow=medium, green=low
        if show_radar and len(crime_count) > 0:
            for area, count in crime_count.items():
                ad = filtered[filtered["Area"] == area]
                lat, lon = ad["Latitude"].mean(), ad["Longitude"].mean()

                # Pick zone color by risk level
                if count >= 5:
                    zone_color = "#ff4757"
                    label_bg   = "#c0392b"
                    risk_label = "HIGH"
                elif count >= 3:
                    zone_color = "#ffa502"
                    label_bg   = "#e67e00"
                    risk_label = "MED"
                else:
                    zone_color = "#2ed573"
                    label_bg   = "#1abc9c"
                    risk_label = "LOW"

                # Single filled zone circle
                folium.Circle(
                    location=[lat, lon], radius=650,
                    color=zone_color, fill=True,
                    fill_color=zone_color, fill_opacity=0.10,
                    weight=2
                ).add_to(m)

                # Pill-shaped readable label with colored left bar
                folium.Marker(
                    location=[lat, lon],
                    icon=folium.DivIcon(
                        html=(
                            f'<div style="'
                            f'display:inline-flex;align-items:center;'
                            f'background:rgba(10,10,20,0.82);'
                            f'border-left:4px solid {zone_color};'
                            f'border-radius:4px;'
                            f'padding:3px 8px 3px 6px;'
                            f'font-family:monospace;font-size:11px;'
                            f'color:#ffffff;font-weight:600;'
                            f'white-space:nowrap;'
                            f'box-shadow:0 1px 6px rgba(0,0,0,0.5);'
                            f'backdrop-filter:blur(2px);'
                            f'">'
                            f'<span style="color:{zone_color};margin-right:5px;">●</span>'
                            f'{area}&nbsp;<span style="color:{zone_color};">({count})</span>'
                            f'</div>'
                        ),
                        icon_size=(160, 26), icon_anchor=(80, 13)
                    )
                ).add_to(m)

        # Patrol route
        if show_patrol and len(crime_count) > 0:
            top_areas = crime_count.nlargest(5).index.tolist()
            coords = []
            for area in top_areas:
                d = filtered[filtered["Area"] == area]
                coords.append([d["Latitude"].mean(), d["Longitude"].mean()])
            if len(coords) >= 2:
                folium.PolyLine(coords, color="#00d4ff", weight=2.5, opacity=0.85, dash_array="6").add_to(m)

        # User location
        folium.Marker(
            [user_lat, user_lon], popup="📍 Your Location",
            icon=folium.Icon(color="blue", icon="user", prefix="fa")
        ).add_to(m)

        st.markdown('<div class="map-container">', unsafe_allow_html=True)
        st_folium(m, width=850, height=500)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="section-header">🔔 LIVE ALERTS</div>', unsafe_allow_html=True)
        high_areas = crime_count[crime_count >= 4].index.tolist() if len(crime_count) > 0 else []
        med_areas  = crime_count[(crime_count >= 2) & (crime_count < 4)].index.tolist() if len(crime_count) > 0 else []

        for area in high_areas[:3]:
            latest = filtered[filtered["Area"]==area].sort_values("Date", ascending=False).iloc[0]
            st.markdown(
                f'<div class="alert-card">🔴 CRITICAL — {area}<br>'
                f'{latest["Crime"]} | {str(latest["Date"])[:10]}</div>',
                unsafe_allow_html=True
            )
        for area in med_areas[:3]:
            st.markdown(
                f'<div class="alert-card medium">🟡 ELEVATED — {area}<br>'
                f'{crime_count[area]} incidents logged</div>',
                unsafe_allow_html=True
            )
        stable = [a for a in all_areas if a not in high_areas and a not in med_areas]
        for area in stable[:2]:
            st.markdown(f'<div class="alert-card low">🟢 STABLE — {area}</div>', unsafe_allow_html=True)

        st.divider()
        st.markdown('<div class="section-header">⚖ AREA RISK CHECK</div>', unsafe_allow_html=True)
        user_area = st.selectbox("Select Area", sorted(filtered["Area"].unique()) if len(filtered) > 0 else all_areas)
        if user_area in crime_count.index:
            cnt = crime_count[user_area]
            if cnt >= 4:   st.error(f"🚨 CRITICAL: {user_area} — {cnt} incidents. Avoid if possible.")
            elif cnt >= 2: st.warning(f"⚠️ ELEVATED: {user_area} — {cnt} incidents. Stay alert.")
            else:          st.success(f"✅ STABLE: {user_area} — Low activity.")
        else:
            st.success(f"✅ No incidents in {user_area} for current filters.")

        st.markdown('<div class="section-header">📊 CRIME BREAKDOWN</div>', unsafe_allow_html=True)
        if len(filtered) > 0:
            crime_fig = px.bar(
                filtered["Crime"].value_counts().reset_index(),
                x="count", y="Crime", orientation="h",
                color="count", color_continuous_scale="Blues"
            )
            crime_fig.update_layout(
                **navy_layout(height=220, margin=dict(l=0,r=0,t=0,b=0)),
                showlegend=False, coloraxis_showscale=False,
                yaxis_title=None, xaxis_title=None
            )
            st.plotly_chart(crime_fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — AI FORECAST
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-header">🔮 AI CRIME PREDICTION ENGINE</div>', unsafe_allow_html=True)
    st.markdown("*Predictive analysis based on historical patterns, time-of-day trends, and area risk scoring.*")

    if len(filtered) > 0:
        area_stats = filtered.groupby("Area").agg(
            total=("Crime","count"),
            high_sev=("Severity", lambda x: (x=="High").sum())
        ).reset_index()
        area_stats["risk_score"] = (area_stats["total"]*0.6 + area_stats["high_sev"]*1.4)
        area_stats["risk_score"] = (area_stats["risk_score"] / area_stats["risk_score"].max() * 100).round(1)
        area_stats = area_stats.sort_values("risk_score", ascending=False)

        col_pred1, col_pred2 = st.columns(2)

        with col_pred1:
            st.markdown("#### 🎯 Predicted Hotspots — Next 7 Days")
            for _, row in area_stats.head(5).iterrows():
                risk  = row["risk_score"]
                color = "#ef4444" if risk >= 70 else "#f59e0b" if risk >= 40 else "#10b981"
                st.markdown(f"""
                <div class="prediction-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                        <span style="font-weight:700;font-size:15px;color:#e2eaf8;">{row['Area']}</span>
                        <span style="color:{color};font-family:'Share Tech Mono',monospace;font-size:20px;font-weight:700;">{risk}%</span>
                    </div>
                    <div style="background:#0b1120;border-radius:4px;height:5px;overflow:hidden;">
                        <div style="width:{int(risk)}%;height:100%;background:linear-gradient(90deg,{color}66,{color});border-radius:4px;"></div>
                    </div>
                    <div style="margin-top:8px;font-size:11px;color:#4a6a90;">
                        {row['total']} incidents &nbsp;·&nbsp; {row['high_sev']} high severity
                    </div>
                </div>
                """, unsafe_allow_html=True)

        with col_pred2:
            st.markdown("#### ⏰ Peak Crime Hours")
            filtered["Hour"] = pd.to_datetime(filtered["Time"], format="%H:%M", errors="coerce").dt.hour.fillna(0).astype(int)
            hourly = filtered.groupby("Hour").size().reindex(range(24), fill_value=0)
            hour_fig = go.Figure()
            hour_fig.add_trace(go.Scatter(
                x=list(range(24)), y=hourly.values,
                mode="lines+markers",
                line=dict(color=ACCENT, width=2.5),
                fill="tozeroy", fillcolor="rgba(59,130,246,0.12)",
                marker=dict(color=ACCENT, size=6)
            ))
            hour_fig.update_layout(
                **navy_layout(
                    height=240,
                    xaxis=dict(title="Hour of Day", gridcolor=GRID_CLR, color=TEXT_CLR, tickmode="linear", tick0=0, dtick=3),
                    yaxis=dict(title="Incidents",   gridcolor=GRID_CLR, color=TEXT_CLR),
                )
            )
            st.plotly_chart(hour_fig, use_container_width=True)

            st.markdown("#### 🔑 Top Predicted Crime Types")
            crime_pred = filtered["Crime"].value_counts().head(5)
            for crime, cnt in crime_pred.items():
                pct = int(cnt / len(filtered) * 100)
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;align-items:center;
                     margin:5px 0;padding:9px 13px;background:#111d35;
                     border-radius:6px;border-left:3px solid {ACCENT};">
                    <span style="color:#c8d8f0;">{crime}</span>
                    <span style="font-family:'Share Tech Mono',monospace;color:{ACCENT};font-size:14px;">{pct}%</span>
                </div>
                """, unsafe_allow_html=True)

        st.divider()
        st.markdown("#### 🌡️ Area Risk Scores")
        risk_fig = px.bar(
            area_stats, x="Area", y="risk_score",
            color="risk_score", color_continuous_scale="RdYlGn_r", text="risk_score"
        )
        risk_fig.update_layout(
            **navy_layout(height=300),
            coloraxis_showscale=False, xaxis_title=None, yaxis_title="Risk Score"
        )
        risk_fig.update_traces(texttemplate="%{text}%", textposition="outside", textfont_color=TEXT_CLR)
        st.plotly_chart(risk_fig, use_container_width=True)
    else:
        st.warning("No data matches current filters.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — PATROL OPTIMIZER
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">🚔 INTELLIGENT PATROL ROUTE OPTIMIZER</div>', unsafe_allow_html=True)

    if len(filtered) > 0 and len(crime_count) > 0:
        col_p1, col_p2 = st.columns(2)

        with col_p1:
            st.markdown("#### ⚙️ Configure Patrol")
            num_units = st.slider("Number of Patrol Units", 1, 5, 2)
            shift     = st.selectbox("Shift", ["Morning (06:00–14:00)","Afternoon (14:00–22:00)","Night (22:00–06:00)"])
            focus_sev = st.multiselect("Focus on Severity", ["High","Medium","Low"], default=["High","Medium"])
            generate_patrol = st.button("🔄 Generate Optimal Routes", use_container_width=True)

        with col_p2:
            st.markdown("#### 📊 Area Priority Ranking")
            patrol_data = filtered[filtered["Severity"].isin(focus_sev)] if focus_sev else filtered
            priority    = patrol_data.groupby("Area").size().sort_values(ascending=False)
            priority_df = priority.reset_index()
            priority_df.columns = ["Area","Incidents"]
            tags = ["P1 🔴","P2 🟠","P3 🟡","P4 🟢","P5 ⚪"]
            priority_df["Priority"] = (tags + ["P5 ⚪"]*max(0, len(priority_df)-5))[:len(priority_df)]
            st.dataframe(priority_df.head(8), use_container_width=True, hide_index=True)

        if generate_patrol:
            st.divider()
            st.markdown("#### 🗺️ Optimised Patrol Routes")
            top_patrol_areas = priority.head(min(6, len(priority))).index.tolist()
            chunks      = [top_patrol_areas[i::num_units] for i in range(num_units)]
            unit_colors = ["#3b82f6","#f59e0b","#10b981","#a855f7","#ef4444"]

            patrol_map = folium.Map(location=[user_lat, user_lon], zoom_start=13, tiles="CartoDB Voyager")
            HeatMap(filtered[["Latitude","Longitude"]].values.tolist(), radius=20, blur=12, min_opacity=0.3).add_to(patrol_map)

            for ui, unit_areas in enumerate(chunks):
                coords = []
                for area in unit_areas:
                    d = filtered[filtered["Area"]==area]
                    if len(d) > 0:
                        lm, lo = d["Latitude"].mean(), d["Longitude"].mean()
                        coords.append([lm, lo])
                        folium.CircleMarker(
                            location=[lm, lo], radius=10,
                            color=unit_colors[ui], weight=2,
                            fill=True, fill_opacity=0.75,
                            popup=f"Unit {ui+1} — {area}"
                        ).add_to(patrol_map)
                if len(coords) >= 2:
                    folium.PolyLine(coords, color=unit_colors[ui], weight=3, opacity=0.85).add_to(patrol_map)

            folium.Marker([user_lat, user_lon], popup="📍 Base", icon=folium.Icon(color="blue")).add_to(patrol_map)
            st.markdown('<div class="map-container">', unsafe_allow_html=True)
            st_folium(patrol_map, width=None, height=450)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown("#### 📋 Unit Assignments")
            unit_cols = st.columns(num_units)
            for i, (col, unit_areas) in enumerate(zip(unit_cols, chunks)):
                with col:
                    st.markdown(
                        f'<div style="color:{unit_colors[i]};font-weight:700;font-size:15px;'
                        f'margin-bottom:8px;font-family:\'Share Tech Mono\',monospace;">UNIT {i+1}</div>',
                        unsafe_allow_html=True
                    )
                    for j, area in enumerate(unit_areas):
                        cnt = crime_count.get(area, 0)
                        st.markdown(f"""
                        <div class="patrol-step">
                            <span style="color:{unit_colors[i]};margin-right:8px;">▶ {j+1}</span>
                            <span>{area}</span>
                            <span style="margin-left:auto;color:#fca5a5;font-size:11px;">{cnt} inc.</span>
                        </div>
                        """, unsafe_allow_html=True)
    else:
        st.warning("No data available. Adjust sidebar filters.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — TREND ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-header">📈 CRIME TREND ANALYSIS</div>', unsafe_allow_html=True)

    if len(filtered) > 0:
        filtered["Month"] = filtered["Date"].dt.to_period("M").astype(str)
        monthly = filtered.groupby("Month").size().reset_index(name="Incidents")

        st.markdown("#### 📅 Monthly Crime Volume")
        trend_fig = go.Figure()
        trend_fig.add_trace(go.Scatter(
            x=monthly["Month"], y=monthly["Incidents"],
            mode="lines+markers+text",
            line=dict(color=ACCENT, width=2.5),
            fill="tozeroy", fillcolor="rgba(59,130,246,0.10)",
            marker=dict(size=8, color=ACCENT),
            text=monthly["Incidents"], textposition="top center",
            textfont=dict(size=11, color=ACCENT)
        ))
        trend_fig.update_layout(**navy_layout(height=280))
        st.plotly_chart(trend_fig, use_container_width=True)

        col_t1, col_t2 = st.columns(2)

        with col_t1:
            st.markdown("#### 🍩 Crime Type Distribution")
            pie_fig = px.pie(
                filtered["Crime"].value_counts().reset_index(),
                names="Crime", values="count",
                color_discrete_sequence=["#3b82f6","#06b6d4","#8b5cf6","#f59e0b","#10b981"],
                hole=0.5
            )
            pie_fig.update_layout(
                plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG, height=300,
                margin=dict(l=10,r=10,t=10,b=10),
                font=dict(family=FONT_FAM, color=TEXT_CLR),
                legend=dict(font=dict(size=11, color=TEXT_CLR))
            )
            st.plotly_chart(pie_fig, use_container_width=True)

        with col_t2:
            st.markdown("#### 🗓️ Crime by Day of Week")
            filtered["DayOfWeek"] = filtered["Date"].dt.day_name()
            day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
            dow = filtered["DayOfWeek"].value_counts().reindex(day_order, fill_value=0)
            dow_fig = px.bar(x=dow.index, y=dow.values, color=dow.values, color_continuous_scale="Blues")
            dow_fig.update_layout(
                **navy_layout(height=300),
                coloraxis_showscale=False, xaxis_title=None, yaxis_title="Incidents"
            )
            st.plotly_chart(dow_fig, use_container_width=True)

        st.markdown("#### 🔥 Crime Heatmap — Area × Type")
        pivot    = filtered.groupby(["Area","Crime"]).size().unstack(fill_value=0)
        heat_fig = px.imshow(pivot, color_continuous_scale="Blues", aspect="auto")
        heat_fig.update_layout(
            plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG, height=340,
            margin=dict(l=10,r=10,t=10,b=10),
            font=dict(family=FONT_FAM, color=TEXT_CLR)
        )
        st.plotly_chart(heat_fig, use_container_width=True)

        st.markdown("#### 📋 Severity Over Time")
        sev_time = filtered.groupby(["Month","Severity"]).size().reset_index(name="Count")
        sev_fig  = px.bar(
            sev_time, x="Month", y="Count", color="Severity", barmode="stack",
            color_discrete_map={"High":"#ef4444","Medium":"#f59e0b","Low":"#10b981"}
        )
        sev_fig.update_layout(**navy_layout(height=280), xaxis_title=None, yaxis_title="Incidents")
        st.plotly_chart(sev_fig, use_container_width=True)
    else:
        st.warning("No data matches current filters.")

# ── Emergency SOS ─────────────────────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-header">🚨 EMERGENCY RESPONSE</div>', unsafe_allow_html=True)
sos_col, info_col = st.columns([1, 2])
with sos_col:
    st.markdown('<div class="sos-button">', unsafe_allow_html=True)
    if st.button("🚨 SEND EMERGENCY SOS", use_container_width=True):
        st.markdown('<div class="strobe-active"></div>', unsafe_allow_html=True)
        with info_col:
            st.error("⚠️ !!! EMERGENCY SOS BROADCASTED TO COIMBATORE CONTROL ROOM !!!")
            st.warning(f"📡 Live Tracking — Lat: {user_lat} | Lon: {user_lon}")
            st.info(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Nearest High-Risk: {crime_count.idxmax() if len(crime_count)>0 else 'N/A'}")
    st.markdown('</div>', unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;margin-top:32px;padding:16px;
border-top:1px solid #1e3560;
font-family:'Share Tech Mono',monospace;font-size:10px;color:#2a4a70;letter-spacing:1px;">
AI CRIME SENTINEL v2.0 &nbsp;·&nbsp; COIMBATORE DIVISION &nbsp;·&nbsp; ALL RIGHTS RESERVED<br>
⚠️ FOR AUTHORIZED LAW ENFORCEMENT USE ONLY
</div>
""", unsafe_allow_html=True)
