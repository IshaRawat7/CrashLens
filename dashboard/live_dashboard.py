import pandas as pd
import plotly.express as px
import streamlit as st

from database.db_manager import (
    initialize_database,
    get_recent_events,
    get_recent_alerts,
    get_risk_history,
    get_event_counts,
)


# CrashLens live monitoring page.
# Keeps the existing SQLite/database interfaces unchanged.


def _format_timestamp(value):
    """Format timestamps for display without assuming a specific input type."""
    try:
        return pd.to_datetime(value).strftime("%d %b %Y · %H:%M:%S")
    except (TypeError, ValueError):
        return str(value)


def _style_chart(fig, height=300):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        margin=dict(l=8, r=8, t=38, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Manrope, sans-serif", color="#9aabc0", size=11),
        title=dict(font=dict(size=14, color="#e8eef7"), x=0.02),
        legend=dict(orientation="h", y=-0.2, x=0),
        hoverlabel=dict(
            bgcolor="#111c2c",
            bordercolor="#2b4059",
            font=dict(color="#e8eef7"),
        ),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#26364c")
    fig.update_yaxes(gridcolor="#1d2a3d", zeroline=False)
    return fig


def _metric_card(label, value, note, accent="#56d6e8"):
    st.markdown(
        f"""
        <div class="cl-metric">
            <div class="cl-metric-top">
                <span>{label}</span>
                <span class="cl-metric-dot" style="background:{accent}"></span>
            </div>
            <div class="cl-metric-value">{value}</div>
            <div class="cl-metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_live_dashboard():
    initialize_database()

    st.markdown(
        """
        <style>
        .cl-heading {
            display:flex; align-items:flex-start; justify-content:space-between;
            gap:16px; margin: 4px 0 18px;
        }
        .cl-eyebrow {
            color:#65d8e8; font-size:.67rem; font-weight:800;
            letter-spacing:.16em; text-transform:uppercase; margin-bottom:7px;
        }
        .cl-title {
            color:#f1f6fc; font-size:1.65rem; line-height:1.2;
            font-weight:850; letter-spacing:-.045em;
        }
        .cl-subtitle { color:#91a2b9; font-size:.86rem; margin-top:7px; }
        .cl-status {
            white-space:nowrap; border:1px solid #245744; background:#10291f;
            color:#6ee7b7; padding:7px 11px; border-radius:999px;
            font-size:.68rem; font-weight:800; letter-spacing:.06em;
        }
        .cl-metric {
            background:linear-gradient(145deg,#131f31,#0d1725);
            border:1px solid #26364c; border-radius:13px;
            padding:16px 17px; min-height:120px;
        }
        .cl-metric-top {
            display:flex; justify-content:space-between; align-items:center;
            color:#91a2b9; font-size:.72rem; font-weight:800;
            letter-spacing:.08em; text-transform:uppercase;
        }
        .cl-metric-dot { width:8px; height:8px; border-radius:50%; }
        .cl-metric-value {
            color:#f1f6fc; font-size:1.85rem; font-weight:850;
            letter-spacing:-.05em; margin-top:10px; line-height:1.1;
        }
        .cl-metric-note { color:#7f91a9; font-size:.72rem; margin-top:8px; }
        .cl-section { color:#e8eef7; font-size:1rem; font-weight:800; margin:8px 0 2px; }
        .cl-section-note { color:#8193aa; font-size:.76rem; margin-bottom:12px; }
        .cl-panel {
            background:linear-gradient(145deg,#111c2c,#0d1624);
            border:1px solid #22334a; border-radius:13px; padding:15px 16px;
        }
        div[data-testid="stDataFrame"] {
            border:1px solid #26364c; border-radius:10px; overflow:hidden;
        }
        div[data-testid="stSelectbox"] label,
        div[data-testid="stTextInput"] label { color:#9aabc0; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    events = get_recent_events(500) or []
    alerts = get_recent_alerts(100) or []
    risks = get_risk_history(200) or []
    counts = get_event_counts() or {}

    total_events = sum(counts.values())
    total_errors = counts.get("ERROR", 0) + counts.get("WARN", 0) + counts.get("WARNING", 0)
    total_critical = counts.get("CRITICAL", 0)
    latest_risk = risks[0] if risks else None

    risk_score = latest_risk.get("risk_score") if latest_risk else None
    risk_level = str(latest_risk.get("risk_level", "UNKNOWN")).upper() if latest_risk else "NO DATA"

    st.markdown(
        """
        <div class="cl-heading">
            <div>
                <div class="cl-eyebrow">Operations / Observability</div>
                <div class="cl-title">Live system monitoring</div>
                <div class="cl-subtitle">A consolidated view of collected events, incident signals and system risk.</div>
            </div>
            <div class="cl-status">● COLLECTOR DATA</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    control_col, info_col = st.columns([1, 3])
    with control_col:
        if st.button("↻  Refresh data", use_container_width=True):
            st.rerun()
    with info_col:
        st.caption("Data is read from the local SQLite database. Use refresh to fetch the latest collector records.")

    metric_cols = st.columns(4)
    with metric_cols[0]:
        _metric_card("Total events", f"{total_events:,}", "Persisted log records", "#56d6e8")
    with metric_cols[1]:
        _metric_card("Errors / warnings", f"{total_errors:,}", "ERROR + WARN + WARNING", "#f6bd60")
    with metric_cols[2]:
        _metric_card("Critical events", f"{total_critical:,}", "Critical severity records", "#ff647c")
    with metric_cols[3]:
        risk_value = f"{float(risk_score):.1f}<span style='font-size:.9rem;color:#8193aa'> / 100</span>" if risk_score is not None else "—"
        risk_note = f"Current level: {risk_level}" if risk_score is not None else "Waiting for collector samples"
        _metric_card("Current risk", risk_value, risk_note, "#54d6a0" if risk_level == "LOW" else "#f6bd60" if risk_level == "MEDIUM" else "#ff647c")

    st.write("")
    st.markdown('<div class="cl-section">Monitoring analytics</div><div class="cl-section-note">Severity mix and historical risk signals from stored records.</div>', unsafe_allow_html=True)

    chart_left, chart_right = st.columns([1, 1.35], gap="large")

    with chart_left:
        if counts and total_events:
            chart_data = pd.DataFrame(
                [{"Severity": str(level), "Events": int(value)} for level, value in counts.items()]
            )
            color_map = {
                "CRITICAL": "#ff647c",
                "ERROR": "#f08b75",
                "WARN": "#f6bd60",
                "WARNING": "#f6bd60",
                "INFO": "#56d6e8",
                "DEBUG": "#7f91a9",
                "UNKNOWN": "#61738d",
            }
            fig = px.pie(
                chart_data,
                names="Severity",
                values="Events",
                hole=0.68,
                color="Severity",
                color_discrete_map=color_map,
            )
            fig.update_traces(
                textposition="outside",
                textinfo="percent",
                marker=dict(line=dict(color="#0b1220", width=2)),
            )
            fig = _style_chart(fig, 310)
            fig.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.12, x=0))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Severity distribution will appear after the collector stores events.")

    with chart_right:
        if risks:
            risk_df = pd.DataFrame(risks)
            if "timestamp" in risk_df.columns and "risk_score" in risk_df.columns:
                risk_df["timestamp"] = pd.to_datetime(risk_df["timestamp"], errors="coerce")
                risk_df["risk_score"] = pd.to_numeric(risk_df["risk_score"], errors="coerce")
                risk_df = risk_df.dropna(subset=["timestamp", "risk_score"]).sort_values("timestamp")
                if not risk_df.empty:
                    fig = px.area(
                        risk_df,
                        x="timestamp",
                        y="risk_score",
                        markers=True,
                        color_discrete_sequence=["#56d6e8"],
                    )
                    fig.update_traces(
                        line=dict(width=2.5),
                        fillcolor="rgba(86,214,232,.12)",
                        marker=dict(size=5),
                    )
                    fig = _style_chart(fig, 310)
                    fig.update_yaxes(range=[0, 100], title="Risk score")
                    fig.update_xaxes(title="")
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
                else:
                    st.info("Risk records exist, but their timestamps or scores could not be plotted.")
            else:
                st.info("Risk history is missing timestamp or risk_score fields.")
        else:
            st.info("Risk history will appear after the collector records its first assessment.")

    st.write("")
    st.markdown('<div class="cl-section">Event and alert activity</div><div class="cl-section-note">Search and filter the records currently stored by the collector.</div>', unsafe_allow_html=True)

    events_df = pd.DataFrame(events)
    alerts_df = pd.DataFrame(alerts)

    tab_events, tab_alerts, tab_risk = st.tabs(
        [f"Events ({len(events_df)})", f"Alerts ({len(alerts_df)})", f"Risk history ({len(risks)})"]
    )

    with tab_events:
        if not events_df.empty:
            filter_cols = st.columns([1, 1.5])
            severity_col = next((c for c in ["level", "severity"] if c in events_df.columns), None)
            service_col = next((c for c in ["service"] if c in events_df.columns), None)
            message_col = next((c for c in ["message", "raw_message"] if c in events_df.columns), None)

            with filter_cols[0]:
                if severity_col:
                    options = ["All"] + sorted(events_df[severity_col].dropna().astype(str).unique().tolist())
                    selected_severity = st.selectbox("Severity", options, key="live_event_severity")
                else:
                    selected_severity = "All"
            with filter_cols[1]:
                search_text = st.text_input("Search events", placeholder="Search service or message...", key="live_event_search")

            filtered = events_df.copy()
            if severity_col and selected_severity != "All":
                filtered = filtered[filtered[severity_col].astype(str) == selected_severity]
            if search_text:
                searchable = [c for c in [service_col, message_col] if c]
                if searchable:
                    mask = pd.Series(False, index=filtered.index)
                    for column in searchable:
                        mask |= filtered[column].astype(str).str.contains(search_text, case=False, na=False)
                    filtered = filtered[mask]

            st.caption(f"Showing {len(filtered)} of {len(events_df)} recent stored events")
            st.dataframe(filtered, use_container_width=True, hide_index=True)
            st.download_button(
                "Export events · CSV",
                filtered.to_csv(index=False).encode("utf-8"),
                file_name="crashlens_live_events.csv",
                mime="text/csv",
            )
        else:
            st.info("No events received yet. Start the collector to begin monitoring.")

    with tab_alerts:
        if not alerts_df.empty:
            st.caption(f"{len(alerts_df)} persisted alert records")
            st.dataframe(alerts_df, use_container_width=True, hide_index=True)
        else:
            st.success("No alerts have been generated yet.")

    with tab_risk:
        if risks:
            risk_table = pd.DataFrame(risks)
            st.dataframe(risk_table, use_container_width=True, hide_index=True)
        else:
            st.info("No risk assessments have been recorded yet.")

    st.caption("CrashLens prototype · Local log collection · SQLite persistence · Heuristic risk scoring")
