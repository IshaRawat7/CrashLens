import streamlit as st
import pandas as pd
import plotly.express as px

from dashboard.live_dashboard import render_live_dashboard
from engine.log_parser import parse_logs
from engine.incident_grouper import group_incidents
from engine.anomaly_detector import detect_anomalies
from ai.incident_analyzer import analyze_incident


st.set_page_config(
    page_title="CrashLens | Observability",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --bg:#080d17; --panel:#101827; --panel2:#0c1422; --line:#1d2a3d; --muted:#8b9bb1; --text:#e8eef7; --cyan:#56d6e8; --red:#ff647c; --amber:#f6bd60; --green:#54d6a0; }
html, body, [class*="css"] { font-family:'Manrope',sans-serif; }
.stApp { background:radial-gradient(ellipse at 70% -10%, #14243b 0%, #080d17 48%); color:var(--text); }
.block-container { max-width:1500px; padding-top:1.4rem; padding-bottom:3rem; }
[data-testid="stSidebar"] { background:#0a111e; border-right:1px solid #1d2a3d; }
[data-testid="stSidebar"] * { color:#dce6f3; }
h1,h2,h3 { letter-spacing:-.04em !important; color:#f2f6fc !important; }
h1 {font-weight:800 !important; font-size:2.0rem !important;}
h2 {font-size:1.18rem !important; font-weight:750 !important;}
p, label { color:#aebbd0; }
div[data-testid="stMetric"] { background:linear-gradient(145deg,#131f31,#0e1725); border:1px solid #26364c; border-radius:13px; padding:17px 18px; box-shadow:0 8px 24px #0002; }
div[data-testid="stMetricLabel"] { color:#8b9bb1 !important; font-size:.78rem; font-weight:700; text-transform:uppercase; letter-spacing:.08em; }
div[data-testid="stMetricValue"] { color:#f1f6ff !important; font-weight:800; }
div[data-testid="stMetricDelta"] {font-family:'DM Mono',monospace;}
[data-testid="stFileUploader"] { background:#101827; border:1px dashed #38506d; border-radius:12px; padding:10px; }
.stButton>button, .stDownloadButton>button { border:1px solid #2a4960; border-radius:9px; background:#13283a; color:#dff8fc; font-weight:700; transition:.15s; }
.stButton>button:hover, .stDownloadButton>button:hover { border-color:#56d6e8; color:white; background:#17354a; }
[data-testid="stExpander"] { background:#101827; border:1px solid #26364c; border-radius:12px; margin-bottom:9px; }
[data-testid="stDataFrame"] { border:1px solid #26364c; border-radius:10px; overflow:hidden; }
hr { border-color:#1d2a3d !important; }
section[data-testid="stSidebar"] .stRadio label { font-weight:650; }
.smallcaps { color:#71849e; text-transform:uppercase; font-size:.68rem; letter-spacing:.16em; font-weight:800; }
.brand { display:flex; align-items:center; gap:11px; padding:8px 2px 22px; }
.brandmark { width:38px;height:38px;border-radius:11px;display:grid;place-items:center;background:linear-gradient(145deg,#56d6e8,#287caa);color:#07111d;font-size:23px;font-weight:900;box-shadow:0 0 24px #56d6e833; }
.brandname {font-size:1.1rem;font-weight:850;letter-spacing:-.04em;color:#f3f8ff;}
.brandmeta {font-size:.66rem;color:#71849e;letter-spacing:.12em;text-transform:uppercase;}
.hero { display:flex; justify-content:space-between; align-items:center; gap:20px; padding:4px 0 20px; }
.hero-sub {color:#91a2b9;font-size:.9rem;margin-top:4px;}
.statuspill {border:1px solid #245744;background:#10291f;color:#6ee7b7;padding:7px 11px;border-radius:999px;font-size:.72rem;font-weight:800;letter-spacing:.06em;}
.panel { background:linear-gradient(145deg,#111c2c,#0d1624); border:1px solid #22334a; border-radius:14px; padding:17px 18px; }
.panel-title {font-weight:800;color:#e9f0fa;font-size:.92rem;margin-bottom:3px;}
.panel-sub {color:#8193aa;font-size:.75rem;}
.incident-title {font-weight:750;color:#e8eef7;}
.tag {display:inline-block;border-radius:5px;padding:3px 7px;font-size:.65rem;font-weight:800;letter-spacing:.06em;}
.tag-high {background:#3a1823;color:#ff8194;border:1px solid #743044;}
.tag-medium {background:#382b17;color:#f6c66f;border:1px solid #73572a;}
.mono {font-family:'DM Mono',monospace;color:#8ea3bc;font-size:.76rem;}
div[data-testid="stTabs"] button {font-weight:750;color:#8fa2bb;}
div[data-testid="stTabs"] button[aria-selected="true"] {color:#63d9e9;border-bottom-color:#56d6e8;}
</style>
""", unsafe_allow_html=True)


# Sidebar navigation and controls
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brandmark">⌁</div><div>'
        '<div class="brandname">CrashLens</div>'
        '<div class="brandmeta">AI observability</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="smallcaps">Workspace</div>', unsafe_allow_html=True)
    page = st.radio(
        "Navigation",
        ["Overview", "Live Monitoring", "Incidents", "Log explorer", "About"],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown('<div class="smallcaps">Data source</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Import application logs", type=["log", "txt"])
    use_sample = st.toggle("Load demo dataset", value=uploaded is None)

    st.divider()
    st.markdown('<div class="smallcaps">AI investigator</div>', unsafe_allow_html=True)
    api_key = st.text_input("API key · optional", type="password")
    model = st.text_input("Model", value="gpt-4o-mini")
    st.caption("No key? Rule-based analysis remains available.")


# Live monitoring must be rendered before checking uploaded/demo log input.
# It reads events already stored by the separate collector process.
if page == "Live Monitoring":
    st.markdown(
        '<div class="hero"><div><div class="smallcaps">APPLICATION INTELLIGENCE / LIVE WORKSPACE</div>'
        '<h1>Live monitoring</h1><div class="hero-sub">Inspect events, risk history and alerts collected from your log file.</div>'
        '</div><div class="statuspill">● COLLECTOR DASHBOARD</div></div>',
        unsafe_allow_html=True,
    )
    render_live_dashboard()
    st.divider()
    st.markdown(
        '<div style="display:flex;justify-content:space-between;color:#64758c;font-size:.72rem">'
        '<span>CRASHLENS AI · OBSERVABILITY PROTOTYPE</span>'
        '<span>Evidence first. Hypotheses second.</span></div>',
        unsafe_allow_html=True,
    )
    st.stop()


# Uploaded/demo data is needed only by the original analysis pages.
if uploaded is not None:
    raw = uploaded.getvalue().decode("utf-8", errors="replace")
elif use_sample:
    with open("data/sample.log", "r", encoding="utf-8") as file:
        raw = file.read()
else:
    raw = ""

st.markdown(
    '<div class="hero"><div><div class="smallcaps">APPLICATION INTELLIGENCE / LIVE WORKSPACE</div>'
    '<h1>System overview</h1><div class="hero-sub">Understand what failed, when it happened, and what to investigate next.</div>'
    '</div><div class="statuspill">● ANALYSIS ENGINE READY</div></div>',
    unsafe_allow_html=True,
)

if not raw.strip():
    st.markdown(
        '<div class="panel"><div class="panel-title">No log source connected</div>'
        '<div class="panel-sub">Import a .log or .txt file from the sidebar, or enable the demo dataset to explore CrashLens.</div></div>',
        unsafe_allow_html=True,
    )
    st.stop()

df = parse_logs(raw)
if df.empty:
    st.warning("No log entries found in this file.")
    st.stop()

incidents = group_incidents(df)
anomalies = detect_anomalies(df)
errors = int(df.level.isin(["ERROR", "CRITICAL"]).sum())
warnings = int((df.level == "WARNING").sum())
unknown = int((df.level == "UNKNOWN").sum())
services = int(df.service.nunique())


if page == "Overview":
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total events", f"{len(df):,}")
    k2.metric(
        "Errors & critical",
        f"{errors:,}",
        delta="Needs attention" if errors else "No errors",
        delta_color="inverse" if errors else "normal",
    )
    k3.metric("Warnings", f"{warnings:,}")
    k4.metric("Services", f"{services:,}")

    st.write("")
    left, right = st.columns([1.55, 1])

    with left:
        st.markdown(
            '<div class="panel-title">Event activity</div>'
            '<div class="panel-sub">Log volume aggregated by minute</div>',
            unsafe_allow_html=True,
        )
        timeline = (
            df.dropna(subset=["timestamp"])
            .set_index("timestamp")
            .resample("1min")
            .size()
            .rename("events")
            .reset_index()
        )
        if not timeline.empty:
            fig = px.area(timeline, x="timestamp", y="events", template="plotly_dark")
            fig.update_traces(line_color="#56d6e8", fillcolor="rgba(86,214,232,.13)")
            fig.update_layout(
                height=290,
                margin=dict(l=5, r=5, t=15, b=5),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#91a2b9",
                xaxis_title="",
                yaxis_title="Events",
                showlegend=False,
            )
            fig.update_xaxes(showgrid=False)
            fig.update_yaxes(gridcolor="#1d2a3d")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No timestamps were recognized.")

    with right:
        st.markdown(
            '<div class="panel-title">Severity breakdown</div>'
            '<div class="panel-sub">Distribution across parsed events</div>',
            unsafe_allow_html=True,
        )
        sev = df.level.value_counts().rename_axis("severity").reset_index(name="events")
        fig = px.pie(
            sev,
            names="severity",
            values="events",
            hole=0.72,
            template="plotly_dark",
            color_discrete_sequence=["#ff647c", "#f6bd60", "#56d6e8", "#54d6a0", "#61738d"],
        )
        fig.update_layout(
            height=290,
            margin=dict(l=5, r=5, t=15, b=5),
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#91a2b9",
            legend=dict(orientation="h", y=-0.12, x=0),
        )
        st.plotly_chart(fig, use_container_width=True)

    st.write("")
    st.markdown(
        '<div class="panel-title">Priority incidents</div>'
        '<div class="panel-sub">Recurring error signatures that deserve investigation</div>',
        unsafe_allow_html=True,
    )
    if incidents.empty:
        st.success("No repeated error patterns found.")
    else:
        for _, inc in incidents.head(4).iterrows():
            tag = "tag-high" if inc.severity == "High" else "tag-medium"
            st.markdown(
                f'<div class="panel" style="margin-top:9px"><div style="display:flex;justify-content:space-between;gap:10px">'
                f'<span class="incident-title">{inc.message}</span><span class="tag {tag}">{inc.severity.upper()}</span></div>'
                f'<div class="mono" style="margin-top:9px">{inc.service} &nbsp;·&nbsp; {inc["count"]} occurrences &nbsp;·&nbsp; First seen {inc.first_seen}</div></div>',
                unsafe_allow_html=True,
            )

    st.write("")
    st.markdown(
        '<div class="panel-title">Anomaly signals</div>'
        '<div class="panel-sub">Unusual event-volume intervals based on robust statistical thresholds</div>',
        unsafe_allow_html=True,
    )
    if anomalies.empty:
        st.caption("No unusual minute-level spikes detected.")
    else:
        st.dataframe(anomalies, use_container_width=True, hide_index=True)


elif page == "Incidents":
    st.markdown('<div class="smallcaps">TRIAGE CENTER</div><h1>Incident investigation</h1>', unsafe_allow_html=True)
    st.caption("Each incident is grouped from matching error messages. AI output is advisory, not a confirmed root cause.")
    if incidents.empty:
        st.success("No errors found in this dataset.")

    for idx, inc in incidents.iterrows():
        tag = "tag-high" if inc.severity == "High" else "tag-medium"
        with st.expander(f"{'🔴' if inc.severity == 'High' else '🟠'}  {inc.message}  ·  {inc['count']} events"):
            st.markdown(
                f'<span class="tag {tag}">{inc.severity.upper()} PRIORITY</span> &nbsp; '
                f'<span class="mono">{inc.service} · {inc.first_seen} → {inc.last_seen}</span>',
                unsafe_allow_html=True,
            )
            st.write("**Evidence**")
            st.write(f"CrashLens grouped {inc['count']} matching error event(s) for service `{inc.service}`.")
            if st.button("Run AI investigation", key=f"ai_{idx}"):
                with st.spinner("Reviewing incident evidence..."):
                    st.markdown(analyze_incident(inc.to_dict(), api_key=api_key or None, model=model))


elif page == "Log explorer":
    st.markdown('<div class="smallcaps">RAW TELEMETRY</div><h1>Log explorer</h1>', unsafe_allow_html=True)
    levels = ["All"] + sorted(df.level.unique().tolist())
    selected = st.selectbox("Severity filter", levels)
    query = st.text_input("Search log messages", placeholder="Search for timeout, payment, connection...")
    view = df.copy()
    if selected != "All":
        view = view[view.level == selected]
    if query:
        view = view[view.message.str.contains(query, case=False, na=False)]
    st.caption(f"{len(view)} matching events")
    st.dataframe(view.sort_values("timestamp", ascending=False), use_container_width=True, hide_index=True)
    st.download_button(
        "Export filtered events · CSV",
        view.to_csv(index=False).encode(),
        "crashlens_events.csv",
        "text/csv",
    )


elif page == "About":
    st.markdown('<div class="smallcaps">PROJECT DETAILS</div><h1>About CrashLens</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div class="panel">
    <div class="panel-title">From noisy logs to actionable incidents.</div>
    <p>CrashLens is a prototype observability workspace that parses application logs, groups recurring failures, detects unusual event-volume spikes and provides AI-assisted investigation notes.</p>
    <p><b>Detection pipeline</b><br>Ingestion → parsing → error fingerprinting → anomaly signals → incident investigation.</p>
    <p><b>Design principle</b><br>Deterministic monitoring works independently of the language model. AI explanations are hypotheses and should be validated against metrics, traces and deployment history.</p>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    st.markdown("**Current prototype limitations**")
    st.write("- Live monitoring tails a local log file through a separate collector process.")
    st.write("- Risk scoring is heuristic; it is not a trained model or guaranteed outage forecast.")
    st.write("- Local persistence uses SQLite; a hosted deployment needs a remote ingestion API and database.")
    st.write("- Supports common timestamp/severity formats; adapt the parser for your application's format.")


st.divider()
st.markdown(
    '<div style="display:flex;justify-content:space-between;color:#64758c;font-size:.72rem">'
    '<span>CRASHLENS AI · OBSERVABILITY PROTOTYPE</span>'
    '<span>Evidence first. Hypotheses second.</span></div>',
    unsafe_allow_html=True,
)
