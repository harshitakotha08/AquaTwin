import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import time
import streamlit.components.v1 as components
from pathlib import Path

from predictor import predict
from digital_twin.scenarios import simulate_scenario
from notifications import send_gmail_alert, notifications_configured


# -------------------------------------------------
# Page Configuration
# -------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "aquarium_data.json"
CONTROL_FILE = PROJECT_DIR / "simulation_control.json"

st.set_page_config(
    page_title="Fish Aquarium Digital Twin",
    page_icon="🐠",
    layout="wide"
)

# ---------- SIDEBAR ----------

st.markdown("""
<style>
/* Sidebar background */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102A43 0%, #183B56 100%);
}

/* Sidebar text */
[data-testid="stSidebar"] * {
    color: #EAF4FF;
}

/* Sidebar title */
.sidebar-title {
    font-size: 25px;
    font-weight: 700;
    color: #FFFFFF;
    padding-bottom: 4px;
}

.sidebar-subtitle {
    font-size: 12px;
    color: #9FBAD0;
    letter-spacing: 1px;
    margin-bottom: 25px;
}

/* Navigation buttons */
[data-testid="stSidebar"] .stButton button {
    width: 100%;
    border-radius: 10px;
    border: 1px solid transparent;
    background-color: transparent;
    color: #EAF4FF;
    text-align: left;
    padding: 10px 14px;
    transition: 0.2s;
}

/* Hover effect */
[data-testid="stSidebar"] .stButton button:hover {
    background-color: #285477;
    border-color: #4C8DB8;
    color: white;
}

/* Sidebar divider */
.sidebar-divider {
    border-top: 1px solid #35566F;
    margin: 18px 0;
}
</style>
""", unsafe_allow_html=True)


if "simulation_running" not in st.session_state:
    st.session_state.simulation_running = True

with st.sidebar:

    st.markdown("""
    <div class="sidebar-title">🌊 AquaTwin</div>
    <div class="sidebar-subtitle">
        AQUARIUM DIGITAL TWIN
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-divider"></div>',
                unsafe_allow_html=True)

    if "page" not in st.session_state:
        st.session_state.page = "Dashboard"

    pages = {
        "🏠 Dashboard": "Dashboard",
        "🐟 Fish Monitoring": "Fish Monitoring",
        "🫧 3D Aquarium": "3D Aquarium",
        "💧 Water Quality & Analytics": "Water Quality & Analytics",
        "🧪 What If Scenario": "Scenario Lab",
        "🔔 Alerts Portal": "Alerts",
    }

    for label, page in pages.items():
        if st.button(label, key=f"nav_{page}"):
            st.session_state.page = page

    st.markdown('<div class="sidebar-divider"></div>',
                unsafe_allow_html=True)

    st.caption("Simulation Controls")

    def set_simulation_state(running):
        previous_state = st.session_state.get("simulation_running", True)
        st.session_state.simulation_running = running

        if bool(previous_state) != bool(running):
            events = st.session_state.get("simulation_activity_events", [])
            events.append({
                "running": bool(running),
                "timestamp": time.time(),
            })
            st.session_state.simulation_activity_events = events[-20:]

        with open(CONTROL_FILE, "w", encoding="utf-8") as file:
            json.dump({"running": running}, file)


    if st.button("▶ Start Simulation"):
        set_simulation_state(True)

    if st.button("⏸ Pause Simulation"):
        set_simulation_state(False)

    st.markdown('<div class="sidebar-divider"></div>',
                unsafe_allow_html=True)

    st.caption("AquaTwin • Version 1.0")

# ---------- PAGE NAVIGATION ----------

page = st.session_state.page

page_titles = {
    "Dashboard": "🏠 Aquarium Dashboard",
    "Fish Monitoring": "🐟 Fish Monitoring",
    "Water Quality & Analytics": "💧 Water Quality & Analytics",
    "3D Aquarium": "🫧 3D Digital Twin",
    "Scenario Lab": "🧪 Scenario Lab",
    "Alerts": "🔔 Alerts Portal"
}

st.title(page_titles.get(page, "Aquarium Dashboard"))

# -------------------------------------------------
# Compact presentation styling
# -------------------------------------------------

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 1.5rem;
    }
    [data-testid="stMetric"] {
        padding: 0.25rem 0;
    }
    [data-testid="stExpander"] {
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# The demonstration selector lives with alert testing; other pages use live data.
demo_mode = "Live Data"

if page == "Dashboard":
    st.caption("Real-time aquarium monitoring using digital twin technology.")

if page == "Alerts":
    if notifications_configured():
        st.success("Gmail credentials are configured")
        st.caption("Delivery will be reported when an alert triggers.")
    else:
        st.info("Gmail credentials are not configured")
        st.caption("Set GMAIL_SENDER_EMAIL, GMAIL_APP_PASSWORD, and GMAIL_RECIPIENT_EMAIL in the project .env file.")

    demo_mode = st.selectbox(
        "Demonstration Mode",
        ["Live Data", "Warning Scenario", "Critical Scenario"],
        key="demo_mode"
    )

    if demo_mode != "Live Data":
        st.caption("Demo mode: simulated abnormal conditions for presentation. Live data is not modified.")


# 3D DIGITAL TWIN
# -------------------------------------------------

if page == "3D Aquarium":
    html_path = Path(__file__).parent / "digital_twin" / "aquarium_3d.html"
    
    if html_path.exists():
        with open(html_path, "r", encoding="utf-8") as file:
            aquarium_3d_html = file.read()
    
        # Keep this OUTSIDE the auto-refreshing fragment so the
        # OrbitControls camera and rotation do not reset every 2 seconds.
        components.html(
            aquarium_3d_html,
            height=610,
            scrolling=False
        )
    else:
        st.error(f"3D aquarium file not found: {html_path}")


if page == "Dashboard":
    st.divider()


# =================================================
# LIVE DASHBOARD SECTION
# =================================================

def render_fish_monitoring(data, demo_mode):
    # =================================================
    # FISH HEALTH & BIO-DATA
    # =================================================
    
    if page == "Dashboard":
        st.header("🐟 Fish Health & Bio-Data")
    
    fish_list = [dict(fish) for fish in data["fish"]]
    
    # In demo scenarios, show a corresponding fish-health response
    # without changing the saved simulation data.
    if demo_mode == "Warning Scenario":
        demo_health = [78, 70, 84]
        demo_hunger = [28, 35, 22]
        for fish, health, hunger in zip(fish_list, demo_health, demo_hunger):
            fish["health"] = health
            fish["hunger"] = hunger
            fish["disease_risk"] = "Medium" if health < 80 else "Low"
    
    elif demo_mode == "Critical Scenario":
        demo_health = [48, 36, 55]
        demo_hunger = [52, 60, 45]
        for fish, health, hunger in zip(fish_list, demo_health, demo_hunger):
            fish["health"] = health
            fish["hunger"] = hunger
            fish["disease_risk"] = "High" if health < 50 else "Medium"
    
    fish_columns = st.columns(len(fish_list))
    
    for i, fish in enumerate(fish_list):
    
        with fish_columns[i]:
    
            with st.expander(
                f"🐟 {fish['name']}",
                expanded=False
            ):
    
                health_col, hunger_col = st.columns(2)
    
                health_col.metric(
                    "❤️ Health",
                    f"{fish['health']}%"
                )
    
                hunger_col.metric(
                    "🍽 Hunger",
                    f"{fish['hunger']}%"
                )
    
                st.caption(
                    f"🏊 Swimming: {fish.get('speed', 'Normal')}  •  "
                    f"🪽 Fin Movement: {fish.get('fin_movement', 'Normal')}"
                )
    
                st.caption(
                    f"🍽️ Feeding Pattern: {fish.get('feeding_pattern', 'Normal')}  •  "
                    f"🦠 Disease Risk: {fish['disease_risk']}  •  "
                    f"🎂 Age: {data['current']['day']} days"
                )
    
                if fish["health"] >= 80:
    
                    st.success("🟢 Healthy Fish")
    
                elif fish["health"] >= 50:
    
                    st.warning("🟡 Monitor Fish")
    
                else:
    
                    st.error("🔴 Critical Fish")
    
    st.divider()


def _dashboard_number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def get_alert_conditions(reading):
    """Return the active alert labels for a sensor reading."""
    conditions = []
    temperature = _dashboard_number(reading.get("temperature"))
    ph = _dashboard_number(reading.get("ph"))
    oxygen = _dashboard_number(reading.get("oxygen"))
    ammonia = _dashboard_number(reading.get("ammonia"))
    nitrite = _dashboard_number(reading.get("nitrite"))
    nitrate = _dashboard_number(reading.get("nitrate"))
    quality = _dashboard_number(reading.get("water_quality"))

    if temperature is not None and temperature > 28:
        conditions.append("High Temperature")
    if temperature is not None and temperature < 24:
        conditions.append("Temperature Too Low")
    if oxygen is not None and oxygen < 5:
        conditions.append("Low Oxygen Level")
    if ammonia is not None and ammonia > 0.5:
        conditions.append("High Ammonia Level")
    if nitrite is not None and nitrite > 1:
        conditions.append("High Nitrite Level")
    if nitrate is not None and nitrate > 40:
        conditions.append("High Nitrate Level")
    if ph is not None and (ph < 6.8 or ph > 7.8):
        conditions.append("pH Out of Safe Range")
    if quality is not None and quality < 75:
        conditions.append("Poor Water Quality")
    return conditions


def _dashboard_display(value, suffix="", decimals=1):
    number = _dashboard_number(value)
    if number is None:
        return "Unavailable"
    return f"{number:.{decimals}f}{suffix}"


def _dashboard_status_badge(status):
    classes = {
        "Healthy": "healthy",
        "Warning": "warning",
        "Critical": "critical",
        "Unavailable": "unavailable",
        "Running": "healthy",
        "Paused": "warning",
        "Feeding now": "healthy",
        "Not feeding now": "unavailable",
        "Low": "healthy",
        "Medium": "warning",
        "High": "critical",
    }
    css_class = classes.get(status, "unavailable")
    st.markdown(
        f'<span class="dashboard-status {css_class}">{status}</span>',
        unsafe_allow_html=True
    )


def build_recent_activity(history_records, current, control_events=None):
    """Return the latest five unique events derived from real readings and controls."""
    events = []
    control_events = control_events or []

    def add_event(key, order, category, when, detail):
        events.append({
            "key": key,
            "order": order,
            "category": category,
            "when": when,
            "detail": detail,
        })

    for index, reading in enumerate(history_records):
        previous = history_records[index - 1] if index else None
        day = reading.get("day", "unknown")
        when = f"Day {day} / reading {index + 1}"

        if reading.get("feeding") is True and (previous is None or previous.get("feeding") is not True):
            add_event(
                ("feeding", "recorded"), (0, index, 0), "Feeding",
                when, "Feeding recorded"
            )

        if previous is not None:
            before_temp = _dashboard_number(previous.get("temperature"))
            after_temp = _dashboard_number(reading.get("temperature"))
            if before_temp is not None and after_temp is not None and abs(after_temp - before_temp) >= 0.05:
                add_event(
                    ("temperature", "changed"), (0, index, 1), "Temperature",
                    when, f"Temperature changed to {after_temp:.1f}{chr(176)}C"
                )

            before_quality = _dashboard_number(previous.get("water_quality"))
            after_quality = _dashboard_number(reading.get("water_quality"))
            if before_quality is not None and after_quality is not None and abs(after_quality - before_quality) >= 0.05:
                direction = "improved" if after_quality > before_quality else "decreased"
                add_event(
                    ("water_quality", direction), (0, index, 2), "Water quality",
                    when, f"Water quality {direction} to {after_quality:.1f}%"
                )

            previous_alerts = set(get_alert_conditions(previous))
            for alert in get_alert_conditions(reading):
                if alert not in previous_alerts:
                    add_event(
                        ("threshold", alert), (0, index, 3), "Threshold",
                        when, f"Parameter crossed a threshold: {alert}"
                    )

    if history_records:
        latest_alerts = set(get_alert_conditions(history_records[-1]))
        for alert in get_alert_conditions(current):
            if alert not in latest_alerts:
                add_event(
                    ("threshold", alert), (0, len(history_records), 0), "Threshold",
                    "Current reading", f"Parameter crossed a threshold: {alert}"
                )

    for index, event in enumerate(control_events):
        if not isinstance(event, dict) or "running" not in event:
            continue
        started = bool(event["running"])
        timestamp = _dashboard_number(event.get("timestamp"))
        when = time.strftime("%H:%M:%S", time.localtime(timestamp)) if timestamp is not None else "This session"
        state = "started" if started else "paused"
        add_event(
            ("simulation", state), (1, index, timestamp or 0), "Simulation",
            when, f"Simulation {state}"
        )

    # Keep only the most recent occurrence for each event kind/direction.
    unique_events = {}
    for event in events:
        unique_events[event["key"]] = event

    latest = sorted(unique_events.values(), key=lambda event: event["order"], reverse=True)
    return [
        (event["order"], event["category"], event["when"], event["detail"])
        for event in latest[:5]
    ]


def render_dashboard_page(data, current, history, history_records):
    """Render a compact AquaTwin overview without changing simulation data."""
    fish = data.get("fish") if isinstance(data.get("fish"), list) else []
    summary = data.get("summary") if isinstance(data.get("summary"), dict) else {}
    fish_count = summary.get("fish_count", len(fish))
    health_values = [
        _dashboard_number(item.get("health"))
        for item in fish if isinstance(item, dict)
    ]
    health_values = [value for value in health_values if value is not None]
    active_alerts = get_alert_conditions(current)
    disease_risk = str(current.get("disease_risk", summary.get("disease_risk", "Unavailable"))).title()
    quality = _dashboard_number(current.get("water_quality"))
    temperature = _dashboard_number(current.get("temperature"))
    ph_value = _dashboard_number(current.get("ph"))
    oxygen = _dashboard_number(current.get("oxygen"))
    ammonia = _dashboard_number(current.get("ammonia"))
    nitrite = _dashboard_number(current.get("nitrite"))
    nitrate = _dashboard_number(current.get("nitrate"))

    required_fields = ("temperature", "ph", "oxygen", "water_quality")
    if any(_dashboard_number(current.get(field)) is None for field in required_fields):
        aquarium_status = "Unavailable"
    elif (
        (quality is not None and quality < 50)
        or (temperature is not None and (temperature < 22 or temperature > 30))
        or (ph_value is not None and (ph_value < 6.5 or ph_value > 8.0))
        or (oxygen is not None and oxygen < 3.5)
        or (ammonia is not None and ammonia > 1.0)
        or (nitrite is not None and nitrite >= 2.0)
        or (nitrate is not None and nitrate >= 60.0)
        or disease_risk == "High"
        or any(value < 50 for value in health_values)
    ):
        aquarium_status = "Critical"
    elif active_alerts or disease_risk == "Medium" or any(value < 80 for value in health_values):
        aquarium_status = "Warning"
    else:
        aquarium_status = "Healthy"

    temperature_unit = chr(176) + "C"
    oxygen_unit = " mg/L"
    quality_unit = "%"
    running_status = "Running" if st.session_state.get("simulation_running", False) else "Paused"
    feeding_value = current.get("feeding")
    feeding_status = "Feeding now" if feeding_value is True else "Not feeding" if feeding_value is False else "Unavailable"
    last_feeding = next(
        (record for record in reversed(history_records) if record.get("feeding") is True),
        None
    )

    with st.container(key="dashboard_content"):
        st.markdown("""
        <style>
        .st-key-dashboard_content { color: #e7eef7; }
        .st-key-dashboard_content .dash-kicker {
            color: #8fa8bd; font-size: .82rem; margin: -.35rem 0 1rem 0;
        }
        .st-key-dashboard_content .dash-section {
            color: #e8f1fa; font-size: 1.08rem; font-weight: 650;
            margin: 1.25rem 0 .55rem 0;
        }
        .st-key-dashboard_content .dash-rule {
            border: 0; border-top: 1px solid rgba(148,163,184,.16);
            margin: .65rem 0 1rem 0;
        }
        .st-key-dashboard_content .dash-status {
            display: inline-block; border-radius: 20px; padding: 3px 9px;
            font-size: 11px; font-weight: 650; letter-spacing: .2px;
            background: rgba(148,163,184,.12); color: #cbd5e1;
        }
        .st-key-dashboard_content .dash-status.healthy { color: #86efac; background: rgba(34,197,94,.10); }
        .st-key-dashboard_content .dash-status.warning { color: #fcd34d; background: rgba(245,158,11,.11); }
        .st-key-dashboard_content .dash-status.critical { color: #fca5a5; background: rgba(239,68,68,.11); }
        .st-key-dashboard_content .dash-status.unavailable { color: #cbd5e1; background: rgba(148,163,184,.10); }
        .st-key-dashboard_content [data-testid="stMetric"] { padding: .15rem 0 .35rem 0; }
        .st-key-dashboard_content [data-testid="stMetricLabel"] { color: #9fb2c5; font-size: .82rem; }
        .st-key-dashboard_content [data-testid="stMetricValue"] { color: #f3f7fb; font-size: clamp(1.35rem, 2vw, 1.8rem); }
        .st-key-dashboard_content [data-testid="stMetricDelta"] { font-size: .75rem; }
        .st-key-dashboard_content [data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(18, 37, 55, .34); border: 1px solid rgba(120,160,190,.13);
            border-radius: 10px;
        }
        .st-key-dashboard_content h4 { font-size: 1.05rem; }
        </style>
        """, unsafe_allow_html=True)

        st.markdown('<div class="dash-kicker">Live aquarium telemetry · Digital twin overview</div>', unsafe_allow_html=True)

        # Compact overview strip: no large individual cards.
        overview = st.columns([1, 1, 1.25, 1.15], gap="large")
        overview[0].metric("SIMULATION DAY", current.get("day", "—"))
        overview[1].metric("FISH", fish_count)
        overview[2].metric("AQUARIUM STATUS", aquarium_status)
        if aquarium_status in {"Healthy", "Warning", "Critical"}:
            overview[2].markdown(
                f'<span class="dash-status {aquarium_status.lower()}">{aquarium_status}</span>',
                unsafe_allow_html=True
            )
        overview[3].metric("SIMULATION", running_status)
        st.markdown('<hr class="dash-rule">', unsafe_allow_html=True)

        st.markdown('<div class="dash-section">Water quality</div>', unsafe_allow_html=True)
        water_columns = st.columns(4, gap="large")
        water_metrics = [
            ("Temperature", current.get("temperature"), temperature_unit, 1, "temperature"),
            ("pH", current.get("ph"), "", 2, "ph"),
            ("Dissolved oxygen", current.get("oxygen"), oxygen_unit, 2, "oxygen"),
            ("Water quality", current.get("water_quality"), quality_unit, 1, "quality"),
        ]
        for column, (label, value, suffix, decimals, kind) in zip(water_columns, water_metrics):
            number = _dashboard_number(value)
            if number is None:
                status = "Unavailable"
            elif kind == "temperature":
                status = "Critical" if number < 22 or number > 30 else "Warning" if number < 24 or number > 28 else "Healthy"
            elif kind == "ph":
                status = "Critical" if number < 6.5 or number > 8.0 else "Warning" if number < 6.8 or number > 7.8 else "Healthy"
            elif kind == "oxygen":
                status = "Critical" if number < 3.5 else "Warning" if number < 5 else "Healthy"
            else:
                status = "Critical" if number < 50 else "Warning" if number < 75 else "Healthy"
            column.metric(label, _dashboard_display(value, suffix, decimals))
            if status in {"Warning", "Critical"}:
                column.markdown(f'<span class="dash-status {status.lower()}">{status}</span>', unsafe_allow_html=True)
            elif status == "Unavailable":
                column.caption("Status unavailable")

        st.markdown('<hr class="dash-rule">', unsafe_allow_html=True)
        left, right = st.columns([1.1, 1], gap="large")

        with left:
            st.markdown('<div class="dash-section">Fish health</div>', unsafe_allow_html=True)
            if fish:
                fish_columns = st.columns(min(3, len(fish)), gap="medium")
                for column, fish_item in zip(fish_columns, fish[:3]):
                    if not isinstance(fish_item, dict):
                        continue
                    health = _dashboard_number(fish_item.get("health"))
                    status = "Unavailable" if health is None else "Healthy" if health >= 80 else "Warning" if health >= 50 else "Critical"
                    column.caption(str(fish_item.get("name", "Fish")))
                    column.metric("Health", _dashboard_display(health, "%", 0))
                    if status in {"Warning", "Critical"}:
                        column.markdown(f'<span class="dash-status {status.lower()}">{status}</span>', unsafe_allow_html=True)
                    elif status == "Unavailable":
                        column.caption("Status unavailable")
            else:
                st.caption("Fish health data is unavailable.")

            st.markdown('<div class="dash-section">Feeding & disease</div>', unsafe_allow_html=True)
            feed_col, risk_col = st.columns(2, gap="medium")
            feed_col.metric("Feeding", feeding_status)
            if last_feeding is not None:
                feed_col.caption(f"Last recorded: Day {last_feeding.get('day', 'unknown')}")
            else:
                feed_col.caption("No feeding event in history")
            risk_col.metric("Disease risk", disease_risk)
            if disease_risk == "Medium":
                risk_col.markdown('<span class="dash-status warning">Warning</span>', unsafe_allow_html=True)
            elif disease_risk == "High":
                risk_col.markdown('<span class="dash-status critical">Critical</span>', unsafe_allow_html=True)

        with right:
            st.markdown('<div class="dash-section">Nitrogen cycle</div>', unsafe_allow_html=True)
            nitrogen_metrics = [
                ("Ammonia", "ammonia", " ppm", 2, 0.5, 1.0),
                ("Nitrite", "nitrite", " ppm", 2, 1.0, 2.0),
                ("Nitrate", "nitrate", " ppm", 1, 40.0, 60.0),
            ]
            nitrogen_columns = st.columns(3, gap="medium")
            for column, (label, key, suffix, decimals, warning_limit, critical_limit) in zip(nitrogen_columns, nitrogen_metrics):
                value = _dashboard_number(current.get(key))
                if value is None:
                    status = "Unavailable"
                elif critical_limit is not None and (
                    value >= critical_limit if key in {"nitrite", "nitrate"} else value > critical_limit
                ):
                    status = "Critical"
                elif value > warning_limit:
                    status = "Warning"
                else:
                    status = "Healthy"
                column.metric(label, _dashboard_display(value, suffix, decimals))
                if status in {"Warning", "Critical"}:
                    column.markdown(f'<span class="dash-status {status.lower()}">{status}</span>', unsafe_allow_html=True)
                elif status == "Unavailable":
                    column.caption("Status unavailable")

            st.markdown('<div class="dash-section">Current alerts</div>', unsafe_allow_html=True)
            if active_alerts:
                for alert in active_alerts[:4]:
                    st.markdown(f"- :orange[{alert}]")
                if len(active_alerts) > 4:
                    st.caption(f"And {len(active_alerts) - 4} more active alert(s).")
            else:
                st.markdown(":green[●] No active alerts")

        st.markdown('<hr class="dash-rule">', unsafe_allow_html=True)
        chart_column, activity_column = st.columns([1.65, 1], gap="large")
        with chart_column:
            st.markdown('<div class="dash-section">Water quality trends</div>', unsafe_allow_html=True)
            trend_fields = [
                ("temperature", "Temperature", temperature_unit),
                ("ph", "pH", ""),
                ("oxygen", "Dissolved oxygen", oxygen_unit),
            ]
            plot_history = history.copy()
            available_fields = []
            for item in trend_fields:
                field = item[0]
                if field in plot_history.columns:
                    plot_history[field] = pd.to_numeric(plot_history[field], errors="coerce")
                    if plot_history[field].count() >= 2:
                        available_fields.append(item)
            if len(plot_history) < 2 or not available_fields:
                st.caption("At least two historical readings for a sensor are needed to show a trend.")
            else:
                figure = make_subplots(
                    rows=len(available_fields), cols=1, shared_xaxes=True,
                    vertical_spacing=0.09
                )
                x_values = list(range(1, len(plot_history) + 1))
                day_values = plot_history["day"].tolist() if "day" in plot_history.columns else ["unknown"] * len(plot_history)
                colors = {"temperature": "#38bdf8", "ph": "#a78bfa", "oxygen": "#34d399"}
                for row_index, (field, label, unit) in enumerate(available_fields, start=1):
                    unit_label = f" ({unit.strip()})" if unit else ""
                    precision = ".1f" if field == "temperature" else ".2f"
                    figure.add_trace(go.Scatter(
                        x=x_values, y=plot_history[field], customdata=day_values,
                        name=label, mode="lines+markers", connectgaps=False,
                        line=dict(color=colors[field], width=2), marker=dict(size=4),
                        hovertemplate=f"Reading %{{x}}<br>Day %{{customdata}}<br>{label}: %{{y:{precision}}}{unit}<extra></extra>"
                    ), row=row_index, col=1)
                    figure.update_yaxes(title_text=f"{label}{unit_label}", row=row_index, col=1,
                                        gridcolor="rgba(148,163,184,.10)")
                figure.update_layout(
                    height=285, margin=dict(l=8, r=8, t=8, b=8),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#cbd5e1", size=10), showlegend=False,
                    hovermode="x unified", uirevision="aquarium-dashboard-trends"
                )
                figure.update_xaxes(title_text="Historical reading", gridcolor="rgba(148,163,184,.10)",
                                    row=len(available_fields), col=1)
                st.plotly_chart(figure, use_container_width=True, key="dashboard_water_trends", config={"displayModeBar": False})
                if len(available_fields) < len(trend_fields):
                    st.caption("Some sensor history is unavailable; showing the recorded series.")

        with activity_column:
            st.markdown('<div class="dash-section">Recent activity</div>', unsafe_allow_html=True)
            activity = build_recent_activity(
                history_records,
                current,
                st.session_state.get("simulation_activity_events", [])
            )
            if not activity:
                st.caption("No recent feeding, water-quality or alert events recorded.")
            else:
                for _, category, when, detail in activity[:5]:
                    st.caption(f"{when}  ·  {category}")
                    st.markdown(detail)

@st.fragment(
    run_every="2s" if st.session_state.simulation_running else None
)
def live_dashboard():

    if page not in {
        "Dashboard",
        "Fish Monitoring",
        "Water Quality & Analytics",
        "Scenario Lab",
        "Alerts",
    }:
        return

    # -------------------------------------------------
    # Read Simulation Data
    # -------------------------------------------------

    try:

        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            st.warning("Aquarium data is not in the expected format.")
            return
        raw_current = data.get("current")
        if not isinstance(raw_current, dict) or not raw_current:
            st.warning("Current aquarium readings are not available yet.")
            return
        current = dict(raw_current)
        raw_history = data.get("history", [])
        history_records = [record for record in raw_history if isinstance(record, dict)] if isinstance(raw_history, list) else []
        history = pd.DataFrame(history_records)

        # -------------------------------------------------
        # Presentation demo scenarios
        # -------------------------------------------------

        if demo_mode == "Warning Scenario":
            current.update({
                "temperature": 29.2,
                "ph": 7.95,
                "oxygen": 4.4,
                "water_quality": 68.0,
                "ammonia": 0.68,
                "nitrite": 1.15,
                "nitrate": 45.0,
                "disease_risk": "Medium"
            })

        elif demo_mode == "Critical Scenario":
            current.update({
                "temperature": 31.0,
                "ph": 6.35,
                "oxygen": 3.2,
                "water_quality": 42.0,
                "ammonia": 1.10,
                "nitrite": 2.00,
                "nitrate": 60.0,
                "disease_risk": "High"
            })

        if page == "Dashboard":
            render_dashboard_page(data, current, history, history_records)

        if page == "Fish Monitoring":
            render_fish_monitoring(data, demo_mode)
            return

        predictions = predict(current, history_records) if page == "Water Quality & Analytics" else []


        if page == 'Water Quality & Analytics':
            # -------------------------------------------------
            # Water Quality
            # -------------------------------------------------


            st.progress(current["water_quality"] / 100)

            st.write(
                f"Current Water Quality : **{current.get('water_quality', 'Unavailable')} %**"
            )


            # -------------------------------------------------
            # Overall Aquarium Condition
            # -------------------------------------------------

            if current["water_quality"] >= 85:

                st.success(
                    "🟢 Excellent Aquarium Condition"
                )

            elif current["water_quality"] >= 70:

                st.warning(
                    "🟡 Aquarium Needs Monitoring"
                )

            else:

                st.error(
                    "🔴 Aquarium Condition is Poor"
                )


            if page == "Alerts":
                st.divider()


        if page == 'Water Quality & Analytics':
            # =================================================
            # LIVE SENSOR TRENDS
            # =================================================


            # Split the trends into two readable groups instead of putting
            # all sensors with different scales on one graph.
            trend_col1, trend_col2 = st.columns(2)

            with trend_col1:

                fig_environment = px.line(
                    history,
                    y=["temperature", "oxygen", "ph"],
                    markers=True,
                    title="Environment Parameters"
                )

                fig_environment.update_layout(
                    xaxis_title="Reading Number",
                    yaxis_title="Value",
                    legend_title="Parameters",
                    height=300,
                    margin=dict(l=10, r=10, t=45, b=10)
                )

                st.plotly_chart(
                    fig_environment,
                    use_container_width=True
                )

            with trend_col2:

                fig_nitrogen = px.line(
                    history,
                    y=["ammonia", "nitrite", "nitrate"],
                    markers=True,
                    title="Nitrogen Cycle Parameters"
                )

                fig_nitrogen.update_layout(
                    xaxis_title="Reading Number",
                    yaxis_title="Concentration (ppm)",
                    legend_title="Parameters",
                    height=300,
                    margin=dict(l=10, r=10, t=45, b=10)
                )

                st.plotly_chart(
                    fig_nitrogen,
                    use_container_width=True
                )


        if page in {'Dashboard', 'Alerts'}:
            # =================================================
            # SMART ALERTS
            # =================================================


            alerts = get_alert_conditions(current)

            if len(alerts) == 0:

                if page == "Alerts":
                    st.success("No active alerts. Aquarium is healthy.")

                # Reset so a future abnormal condition can trigger a new notification.
                st.session_state.last_successful_notification_signature = None
                st.session_state.last_notification_attempt_signature = None
                st.session_state.last_notification_attempt_time = 0
                st.session_state.active_alert_conditions = []

            else:

                previous_alerts = st.session_state.get("active_alert_conditions", [])
                new_alerts = [alert for alert in alerts if alert not in previous_alerts]
                st.session_state.active_alert_conditions = alerts
                if new_alerts:
                    st.toast(
                        "New aquarium alert: " + "; ".join(new_alerts),
                        icon=chr(0x26A0) + chr(0xFE0F)
                    )

                # Determine an overall severity for phone notifications.
                quality_value = _dashboard_number(current.get("water_quality"))
                oxygen_value = _dashboard_number(current.get("oxygen"))
                ammonia_value = _dashboard_number(current.get("ammonia"))
                if (
                    (quality_value is not None and quality_value < 50)
                    or (oxygen_value is not None and oxygen_value < 3.5)
                    or (ammonia_value is not None and ammonia_value > 1.0)
                ):
                    alert_level = "CRITICAL"
                else:
                    alert_level = "WARNING"

                notification_signature = alert_level + "|" + "|".join(sorted(alerts))
                last_signature = st.session_state.get("last_successful_notification_signature")
                last_attempt_signature = st.session_state.get("last_notification_attempt_signature")
                last_attempt_time = st.session_state.get("last_notification_attempt_time", 0)
                retry_due = (
                    last_attempt_signature != notification_signature
                    or time.time() - last_attempt_time >= 60
                )
                action_map = {
                    "High Temperature": "Check the heater and reduce temperature gradually.",
                    "Temperature Too Low": "Check the heater.",
                    "Low Oxygen Level": "Turn on the air pump immediately.",
                    "High Ammonia Level": "Change some aquarium water and check the filter.",
                    "High Nitrite Level": "Change some aquarium water and check the filter.",
                    "High Nitrate Level": "Change some aquarium water and clean the aquarium.",
                    "pH Out of Safe Range": "Check and adjust the water pH gradually.",
                    "Poor Water Quality": "Clean the aquarium and check the filter."
                }

                recommended_actions = [
                    action_map[alert]
                    for alert in alerts
                    if alert in action_map
                ]
                if notification_signature != last_signature and retry_due:
                    st.session_state.last_notification_attempt_signature = notification_signature
                    st.session_state.last_notification_attempt_time = time.time()
                    alert_message = (
                        f"{alert_level} ALERT!\n\n"
                        "Your aquarium needs attention.\n\n"
                        "Problem: " + ", ".join(alerts)
                        + "\n\nWhat to do:\n"
                        + "\n".join(f"- {action}" for action in recommended_actions)
                        + "\n\nPlease act now to keep your fish safe.\n"
                        "AquaTwin Monitoring System"
                    )

                    if notifications_configured():
                        sent, error = send_gmail_alert(
                            f"Aquarium {alert_level} Alert",
                            alert_message
                        )

                        if sent:
                            st.session_state.last_successful_notification_signature = notification_signature
                            st.session_state.alert_email_status = (
                                "success",
                                "Gmail accepted the aquarium alert email for delivery."
                            )
                        else:
                            st.session_state.alert_email_status = (
                                "error",
                                f"Email sending failed: {error}. The app will retry in one minute."
                            )
                    else:
                        st.session_state.alert_email_status = (
                            "error",
                            "Gmail credentials are not configured. The app will retry in one minute."
                        )


                    if page == "Alerts":
                        status = st.session_state.get("alert_email_status")

                        if status:
                            if status[0] == "success":
                                st.success(status[1])
                            else:
                                st.error(status[1])

                        st.divider()


        if page == 'Water Quality & Analytics':
            # =================================================
            # AI PREDICTION + RECOMMENDATIONS
            # =================================================


            for item in predictions:

                if item["level"] == "good":

                    st.success(
                        item["message"]
                    )

                elif item["level"] == "warning":

                    st.warning(
                        item["message"]
                    )



            recommendation_given = False

            if current["ammonia"] > 0.4:

                st.info(
                    "✔ Reduce feeding frequency."
                )

                recommendation_given = True

            if current["oxygen"] < 5.5:

                st.info(
                    "✔ Increase aeration."
                )

                recommendation_given = True

            if current["water_quality"] < 80:

                st.info(
                    "✔ Perform a partial water change."
                )

                recommendation_given = True

            if not recommendation_given:

                st.success(
                    "Aquarium conditions are good. Continue regular monitoring."
                )

            st.divider()


        if page == 'Scenario Lab':
            # =================================================
            # WHAT-IF SCENARIOS
            # =================================================


            st.write(
                "Simulate how changes in the aquarium may affect water quality."
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                fish_count = st.slider(
                    "🐟 Number of Fish",
                    min_value=1,
                    max_value=10,
                    value=3,
                    key="scenario_fish_count_input"
                )

            with col2:

                feeding_frequency = st.selectbox(
                    "🍽️ Feeding Frequency",
                    ["Low", "Normal", "High"],
                    key="scenario_feeding_input"
                )

            with col3:

                filtration = st.selectbox(
                    "💧 Filtration",
                    ["Poor", "Normal", "Good"],
                    key="scenario_filtration_input"
                )

            if st.button("🔮 Run Scenario", key="run_scenario"):

                st.session_state.scenario_result = simulate_scenario(
                    fish_count,
                    feeding_frequency,
                    filtration
                )

                st.session_state.scenario_fish_count = fish_count
                st.session_state.scenario_feeding = feeding_frequency
                st.session_state.scenario_filtration = filtration


            # -------------------------------------------------
            # Scenario Result
            # -------------------------------------------------

            if "scenario_result" in st.session_state:

                result = st.session_state.scenario_result


                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "☣ Ammonia",
                    f"{result['ammonia']} ppm"
                )

                col2.metric(
                    "🧪 Nitrite",
                    f"{result['nitrite']} ppm"
                )

                col3.metric(
                    "🌱 Nitrate",
                    f"{result['nitrate']} ppm"
                )

                col4.metric(
                    "💧 Water Quality",
                    f"{result['water_quality']} %"
                )


                current_quality = current["water_quality"]
                scenario_quality = result["water_quality"]
                change = scenario_quality - current_quality

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Current Water Quality",
                    f"{current_quality}%"
                )

                col2.metric(
                    "Scenario Water Quality",
                    f"{scenario_quality}%"
                )

                col3.metric(
                    "Change",
                    f"{change:+.1f}%"
                )

                # -------------------------------------------------
                # Clear Scenario Verdict
                # -------------------------------------------------

                selected_fish = st.session_state.scenario_fish_count

                if scenario_quality >= 85:

                    st.success(
                        f"✅ Suitable to keep {selected_fish} fish in the aquarium. "
                        "Current water conditions are good for this scenario."
                    )

                elif scenario_quality >= 75:

                    st.warning(
                        f"⚠️ Adding/keeping {selected_fish} fish needs caution. "
                        "Water quality is acceptable but should be monitored."
                    )

                else:

                    st.error(
                        f"❌ Not recommended to keep {selected_fish} fish under these conditions. "
                        "The simulated water quality is too low."
                    )

                st.write(
                    f"**Scenario:** {selected_fish} fish, "
                    f"{st.session_state.scenario_feeding} feeding, "
                    f"{st.session_state.scenario_filtration} filtration."
                )


    except FileNotFoundError:

        st.warning(
            "Simulation is not running.\n\n"
            "Start **simulation.py** first."
        )

    except json.JSONDecodeError:

        st.warning(
            "Waiting for valid simulation data..."
        )

    except Exception as e:

        st.error(
            f"Unexpected Error: {e}"
        )


if page in {"Dashboard", "Fish Monitoring", "Water Quality & Analytics", "Scenario Lab", "Alerts"}:
    live_dashboard()
elif page not in {"3D Aquarium"}:
    st.info(f"{page} page is ready for implementation.")


