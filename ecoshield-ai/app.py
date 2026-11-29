"""Accessible Streamlit application for everyday air-quality decisions."""

from __future__ import annotations

import io
import logging
import uuid
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from config import DATABASE_PATH, GEMINI_API_KEY, GEMINI_MODEL
from database.db_manager import (
    get_community_stats,
    initialize_database,
    record_action,
    register_household,
)
from modules.ai_assistant import GeminiAssistant
from modules.air_quality import classify_aqi
from modules.green_alternatives import find_green_alternatives
from modules.impact_calculator import calculate_impact
from modules.indoor_air import indoor_recommendations
from modules.routine_planner import generate_daily_routine
from utils.validators import clean_text, validate_aqi

BASE_DIR = Path(__file__).resolve().parent
LOGGER = logging.getLogger(__name__)
EXAMPLE_QUESTIONS = (
    "How can I protect my family during severe smog?",
    "Is outdoor exercise safe today?",
    "How can I reduce indoor pollution?",
)
NAVIGATION = (
    "🏠 Home",
    "🌫️ Air Quality",
    "💬 Ask EcoShield",
    "🗓️ Daily Routine",
    "🏡 Clean-air Home",
    "🌱 Greener Choices",
    "📊 My Impact",
    "👥 Community",
)


def configure_page() -> None:
    st.set_page_config(
        page_title="EcoShield AI",
        page_icon="🌿",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        :root { color-scheme: light; }
        .block-container { max-width: 1220px; padding-top: 1.4rem; font-size: 1rem; }
        h1, h2, h3 { color: #12372a; }
        [data-testid="stMarkdownContainer"] p {
            font-size: 1.04rem; line-height: 1.55;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(160deg, #12372a, #256347);
        }
        [data-testid="stSidebar"] * { color: #ffffff; }
        .eco-card {
            height: 100%; padding: 1.1rem; border: 1px solid #d5e8dc;
            border-radius: 1rem; background: #ffffff;
            box-shadow: 0 3px 14px rgba(18, 55, 42, .07);
            transition: transform .16s ease, box-shadow .16s ease;
        }
        .eco-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 20px rgba(18, 55, 42, .12);
        }
        .eco-card h3 { color: #12372a; }
        .eco-card p { color: #24352d; }
        .skip-link {
            position: absolute; left: -999px; top: 0.5rem; z-index: 1000;
            background: #ffffff; color: #12372a; padding: 0.7rem;
        }
        .skip-link:focus { left: 0.5rem; }
        .stButton > button {
            min-height: 2.8rem; border-radius: .65rem; font-weight: 650;
        }
        :focus-visible { outline: 3px solid #f4b942 !important; outline-offset: 3px; }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: .01ms !important;
                transition-duration: .01ms !important;
                scroll-behavior: auto !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_state() -> None:
    defaults: dict[str, Any] = {
        "aqi": 100,
        "aqi_source": "Manual entry",
        "aqi_updated": "Not yet saved",
        "aqi_input": 100,
        "aqi_source_input": "",
        "participant_id": str(uuid.uuid4()),
        "chat_history": [],
        "impact_result": None,
        "impact_recorded": False,
        "community_notice": "",
        "notice": "",
        "aqi_history": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    initialize_database_once(DATABASE_PATH)


@st.cache_resource(show_spinner=False)
def initialize_database_once(database_path: Path) -> None:
    initialize_database(database_path)


@st.cache_data(ttl=15, show_spinner=False)
def cached_community_stats(database_path: str) -> dict[str, Any]:
    return get_community_stats(Path(database_path))


def page_header(title: str, subtitle: str) -> None:
    st.title(title)
    st.caption(subtitle)


def answer_question(question: str, location: str, lifestyle: str) -> None:
    """Answer and persist one question before Streamlit's next rerun."""
    question = clean_text(question, 1500)
    if not question:
        raise ValueError("Type a question or choose an example.")
    answer = GeminiAssistant(GEMINI_API_KEY, GEMINI_MODEL).ask(question, location, lifestyle)
    st.session_state.chat_history.extend([("You", question), ("EcoShield AI", answer)])


def render_home() -> None:
    page_header("EcoShield AI", "Breathe Smarter. Live Greener. Stay Safer.")
    st.write(
        "Simple help for smoky-air days. You can use this app without an AI account "
        "or a live air-quality connection."
    )
    illustration = BASE_DIR / "assets" / "quick-start.svg"
    if illustration.exists():
        st.image(
            str(illustration),
            caption=(
                "Picture guide: check the air, keep a clean room, choose a safer trip, "
                "and save energy. Each picture has its meaning written underneath."
            ),
            width="stretch",
        )
    else:
        st.info("Picture guide unavailable. Use the written steps below.")

    st.subheader("What would you like to do?")
    destinations = [
        ("🌫️", "Check the air", "See AQI guidance and enter a reading you trust."),
        ("💬", "Ask a question", "Get simple tips about smog, family, and home air."),
        ("🏡", "Make home air cleaner", "Get practical steps for ventilation and cooking."),
        ("🌱", "Choose a greener action", "Find lower-emission options that fit your day."),
    ]
    for row in range(0, len(destinations), 2):
        left, right = st.columns(2)
        for column, item in zip((left, right), destinations[row : row + 2], strict=False):
            icon, title, description = item
            with column:
                st.markdown(
                    f'<div class="eco-card"><h2 aria-hidden="true">{icon}</h2>'
                    f"<h3>{title}</h3><p>{description}</p></div>",
                    unsafe_allow_html=True,
                )
    st.write("")
    st.subheader("Check today’s air")
    st.caption("Use a trusted local source. This app does not fetch or invent live readings.")
    st.number_input("AQI from your source (0–500)", 0, 500, key="aqi_input")
    st.text_input("Name of your AQI source", key="aqi_source_input")
    if st.button("Save today’s air reading", key="save_home_aqi", type="primary"):
        save_aqi("aqi_input", "aqi_source_input")
    show_notice()


def save_aqi(aqi_key: str, source_key: str) -> None:
    try:
        st.session_state.aqi = validate_aqi(st.session_state[aqi_key])
        source = clean_text(st.session_state[source_key], 120)
        st.session_state.aqi_source = source or "Manual entry"
        timestamp = pd.Timestamp.now()
        st.session_state.aqi_updated = timestamp.strftime("%d %b %Y, %I:%M %p")
        history = st.session_state.setdefault("aqi_history", [])
        history.append(
            {
                "Recorded": st.session_state.aqi_updated,
                "AQI": int(st.session_state.aqi),
                "Source": st.session_state.aqi_source,
            }
        )
        st.session_state.aqi_history = history[-20:]
        st.session_state.notice = "Air reading saved."
    except ValueError as exc:
        st.session_state.notice = str(exc)


def show_notice() -> None:
    notice = st.session_state.get("notice", "")
    if notice:
        if "saved" in notice.lower() or "recorded" in notice.lower():
            st.success(notice)
        else:
            st.error(notice)
        st.session_state.notice = ""


def render_air_quality() -> None:
    page_header("🌫️ Air Quality", "What the AQI means and what you can do")
    st.info(
        "No live reading is connected. Enter a value from a trusted local source; "
        "your source and save time will be shown."
    )
    st.number_input("AQI (0–500)", 0, 500, key="aqi_input")
    st.text_input("Where did this AQI come from?", key="aqi_source_input")
    if st.button("Save AQI reading", key="save_dashboard_aqi", type="primary"):
        save_aqi("aqi_input", "aqi_source_input")
    show_notice()

    result = classify_aqi(int(st.session_state.aqi))
    with st.container(border=True):
        st.metric("Saved AQI · US EPA scale", int(st.session_state.aqi), result.category)
        st.markdown(f"### What to do: {result.guidance}")
        st.caption(f"Source: {st.session_state.aqi_source} · Saved: {st.session_state.aqi_updated}")
    st.subheader("AQI levels")
    scale = pd.DataFrame(
        [
            {"AQI": "0–50", "Meaning": "Good", "Simple advice": "Usual outdoor plans are okay."},
            {
                "AQI": "51–100",
                "Meaning": "Moderate",
                "Simple advice": "Sensitive people should take care.",
            },
            {
                "AQI": "101–150",
                "Meaning": "Sensitive groups",
                "Simple advice": "Take breaks from hard outdoor activity.",
            },
            {"AQI": "151–200", "Meaning": "Unhealthy", "Simple advice": "Reduce outdoor exertion."},
            {
                "AQI": "201–300",
                "Meaning": "Very unhealthy",
                "Simple advice": "Stay inside if possible.",
            },
            {
                "AQI": "301–500",
                "Meaning": "Hazardous",
                "Simple advice": "Avoid going outside; follow local alerts.",
            },
        ]
    )
    st.dataframe(scale, hide_index=True, width="stretch")
    st.caption("AQI colors are also described in words so color is never the only signal.")
    history = st.session_state.get("aqi_history", [])
    if history:
        st.subheader("Recent readings")
        history_frame = pd.DataFrame(history)
        history_chart = px.line(
            history_frame,
            x="Recorded",
            y="AQI",
            markers=True,
            title="AQI saved during this session",
        )
        history_chart.update_layout(height=300, margin=dict(l=12, r=12, t=48, b=24))
        st.plotly_chart(
            history_chart,
            width="stretch",
            theme=None,
            config={"displayModeBar": False, "staticPlot": True},
        )
        st.dataframe(history_frame, hide_index=True, width="stretch")
        csv_buffer = io.StringIO()
        history_frame.to_csv(csv_buffer, index=False)
        st.download_button(
            "Download AQI history (CSV)",
            csv_buffer.getvalue(),
            file_name="ecoshield-aqi-history.csv",
            mime="text/csv",
            key="download_aqi_history",
        )


def render_assistant() -> None:
    page_header("💬 Ask EcoShield", "Ask in your own words, or tap a ready-made question")
    if GEMINI_API_KEY:
        st.caption("AI responses are generated using the configured Gemini service.")
    else:
        st.info("Simple offline answers are active. No API key is needed.")
    location = st.text_input("Your city (optional)", key="chat_location")
    lifestyle = st.text_input(
        "Who or what should the advice consider? (optional)",
        key="chat_lifestyle",
        help="For example: a child, an older person, walking to work, or a tight budget.",
    )
    st.markdown("**Tap a question to get an answer:**")
    columns = st.columns(len(EXAMPLE_QUESTIONS))
    for index, question in enumerate(EXAMPLE_QUESTIONS):
        if columns[index].button(question, key=f"example_question_{index}", width="stretch"):
            try:
                answer_question(question, location, lifestyle)
            except ValueError as exc:
                st.error(str(exc))
            st.rerun()

    for role, message in st.session_state.chat_history:
        with st.chat_message("user" if role == "You" else "assistant"):
            st.write(message)
    question = st.chat_input("Type your question here")
    if question:
        try:
            answer_question(question, location, lifestyle)
        except ValueError as exc:
            st.error(str(exc))
        st.rerun()
    if st.session_state.chat_history and st.button("Clear conversation", key="clear_conversation"):
        st.session_state.chat_history.clear()
        st.rerun()


def render_routine() -> None:
    page_header("🗓️ Daily Routine", "A simple plan shaped around your day")
    aqi_category = classify_aqi(int(st.session_state.aqi)).category
    st.caption(f"Using your saved AQI: {st.session_state.aqi} · {aqi_category}")
    with st.form("routine_form"):
        location = st.text_input("City or area", key="routine_location")
        occupation = st.text_input("Work, school, or daily role", key="routine_occupation")
        transport = st.selectbox(
            "How do you usually travel?",
            ["Private vehicle", "Public transport", "Walking", "Cycling", "Carpool"],
        )
        outdoor = st.slider("Minutes outside on a usual day", 0, 480, 60)
        household = st.number_input("People in your home", 1, 20, 2)
        lifestyle = st.text_area(
            "Anything important to consider?",
            "Family meals, moderate outdoor activity",
        )
        budget = st.selectbox("Budget", ["Low", "Moderate", "Flexible"])
        submitted = st.form_submit_button("Make my daily plan", type="primary")
    if submitted:
        try:
            routine = generate_daily_routine(
                location,
                occupation,
                transport,
                outdoor,
                household,
                lifestyle,
                budget,
                int(st.session_state.aqi),
            )
            st.session_state.routine = routine
        except ValueError as exc:
            st.error(str(exc))
    for item in st.session_state.get("routine", []):
        with st.expander(f"{item['period']} — {item['difficulty']}", expanded=True):
            st.markdown(f"**Do this:** {item['action']}")
            st.write(f"**Why:** {item['reason']}")
            st.write(f"**Good for the environment:** {item['benefit']}")
            st.caption(f"Estimated impact: {item['impact']}")


def render_indoor_air() -> None:
    page_header("🏡 Cleaner Air at Home", "Simple changes for a cleaner room")
    if "indoor_aqi" not in st.session_state:
        st.session_state.indoor_aqi = st.session_state.aqi
    st.number_input("Outdoor AQI now (0–500)", 0, 500, key="indoor_aqi")
    conditions = st.multiselect(
        "What is in your home?",
        ["HEPA purifier", "Children", "Elderly or sensitive people", "Indoor cooking"],
        help="Pick any that apply. You can leave this blank.",
    )
    st.caption("Tips update when you change the air reading or household choices.")
    try:
        tips = indoor_recommendations(int(st.session_state.indoor_aqi), conditions)
        for number, tip in enumerate(tips, 1):
            with st.container(border=True):
                st.markdown(f"### {number}. {tip['action']}")
                st.write(f"**Why:** {tip['reason']}")
                st.write(f"**Benefit:** {tip['benefit']}")
                st.write(f"**Expected impact:** {tip['impact']}")
                st.caption(f"Limitation: {tip['limitation']}")
    except ValueError as exc:
        st.error(str(exc))


def render_alternatives() -> None:
    page_header("🌱 Greener Choices", "Pick what you do now to see a practical alternative")
    choices = st.multiselect(
        "Which of these do you do?",
        [
            "Private vehicle",
            "Short car trips",
            "Old inefficient appliance",
            "Disposable items",
            "Incense or candle use",
        ],
        help="Select one or more. Suggestions appear below.",
    )
    suggestions = find_green_alternatives(choices)
    if not suggestions:
        st.info("Choose an activity above to see a possible alternative.")
    for suggestion in suggestions:
        with st.container(border=True):
            st.markdown(f"### {suggestion['current']} → {suggestion['alternative']}")
            st.write(f"**Possible benefit:** {suggestion['benefit']}")
            st.write(f"**Expected impact:** {suggestion['impact']}")
            st.write(f"**Keep in mind:** {suggestion['limitation']}")


def render_impact() -> None:
    page_header("📊 My Impact", "Explore a transparent estimate, not a measured AQI change")
    st.caption(
        "The estimate uses the factors shown below. Real savings vary by place and behavior."
    )
    with st.form("impact_form"):
        distance = st.number_input("Kilometres per car trip avoided", 0.0, 500.0, 5.0)
        trips = st.number_input("Car trips avoided per week", 0, 100, 3)
        actions = st.number_input("Sustainable actions per week", 0, 100, 5)
        energy = st.number_input("Energy saved per week (kWh)", 0.0, 10000.0, 2.0)
        weeks = st.number_input("Number of weeks", 1, 52, 1)
        calculate = st.form_submit_button("Calculate my estimate", type="primary")
    if calculate:
        try:
            st.session_state.impact_result = calculate_impact(
                distance, trips, actions, energy, weeks
            )
            st.session_state.impact_recorded = False
        except ValueError as exc:
            st.error(str(exc))

    result = st.session_state.get("impact_result")
    if result:
        metric_columns = st.columns(4)
        metric_columns[0].metric("Estimated CO₂ avoided", f"{result['co2_avoided_kg']:.2f} kg")
        metric_columns[1].metric("Trips avoided", int(result["vehicle_trips_avoided"]))
        metric_columns[2].metric("Actions", int(result["sustainable_actions"]))
        metric_columns[3].metric("Energy saved", f"{result['energy_savings_kwh']:.2f} kWh")
        st.caption(
            "Formula: 0.192 kg CO₂ per vehicle-km + 0.5 kg per action + "
            "0.82 kg per kWh. Regional factors differ."
        )
        st.warning("Estimated emissions avoided are not measured air-quality improvement.")
        if st.session_state.impact_recorded:
            st.success("This estimate has been added to the community totals.")
        elif st.button("Record this estimate anonymously", key="record_impact"):
            try:
                register_household(DATABASE_PATH, st.session_state.participant_id)
                record_action(
                    DATABASE_PATH,
                    "Household impact estimate",
                    "Estimated emissions avoided",
                    result["co2_avoided_kg"],
                )
                cached_community_stats.clear()
                st.session_state.impact_recorded = True
                st.rerun()
            except (OSError, ValueError) as exc:
                LOGGER.exception("Unable to record impact estimate")
                st.error(f"Could not record this estimate: {exc}")


def render_community() -> None:
    page_header("👥 Community", "See shared progress without showing anyone’s identity")
    register_household(DATABASE_PATH, st.session_state.participant_id)
    stats = cached_community_stats(str(DATABASE_PATH))
    metrics = st.columns(3)
    metrics[0].metric("Actions recorded", stats["total_actions"])
    metrics[1].metric("Participating households", stats["households"])
    metrics[2].metric("Estimated CO₂ avoided", f"{stats['estimated_co2_kg']:.2f} kg")
    st.caption("Only totals and activity names are shown here, never names or addresses.")
    if st.session_state.community_notice:
        st.success(st.session_state.community_notice)
        st.session_state.community_notice = ""

    with st.form("community_action_form"):
        activity = st.selectbox(
            "What did you do?",
            [
                "Used public transport",
                "Shared a car trip",
                "Walked or cycled safely",
                "Saved household energy",
                "Reduced indoor smoke",
            ],
        )
        estimate = st.number_input(
            "Estimated CO₂ avoided (kg, optional)",
            0.0,
            10000.0,
            0.0,
            help="Leave at 0 if you do not know. It is an estimate, not a measurement.",
        )
        submitted = st.form_submit_button("Add my action anonymously", type="primary")
    if submitted:
        try:
            record_action(DATABASE_PATH, activity, "Community action", estimate)
            cached_community_stats.clear()
            st.session_state.community_notice = "Your action was added to the anonymous total."
            st.rerun()
        except (OSError, ValueError) as exc:
            LOGGER.exception("Unable to record community action")
            st.error(f"Could not add that action: {exc}")

    st.subheader("Popular actions")
    if stats["popular"]:
        chart_data = pd.DataFrame(stats["popular"])
        chart = px.bar(
            chart_data,
            x="count",
            y="action_name",
            orientation="h",
            labels={"count": "Actions recorded", "action_name": "Action"},
            title="Community actions",
        )
        chart.update_layout(
            height=330,
            yaxis={"categoryorder": "total ascending"},
            margin=dict(l=12, r=12, t=48, b=24),
        )
        st.plotly_chart(
            chart,
            width="stretch",
            theme=None,
            config={"displayModeBar": False, "staticPlot": True},
        )
        st.dataframe(chart_data, hide_index=True, width="stretch")
    else:
        st.info("No actions yet. Add one above to begin the community total.")


def main() -> None:
    configure_page()
    initialize_state()
    st.markdown(
        '<a class="skip-link" href="#main-content">Skip to main content</a>',
        unsafe_allow_html=True,
    )
    with st.sidebar:
        st.markdown("## 🌿 EcoShield AI")
        st.caption("Breathe Smarter · Live Greener · Stay Safer")
        text_size = st.selectbox(
            "Reading text size",
            ["Standard", "Large", "Extra large"],
            index=0,
            help="Changes the size of the page's main text.",
        )
        size_px = {"Standard": "16px", "Large": "18px", "Extra large": "20px"}[text_size]
        st.markdown(
            f"<style>.block-container {{font-size: {size_px};}}"
            f"[data-testid='stMarkdownContainer'] p {{font-size: 1.04em !important;}}</style>",
            unsafe_allow_html=True,
        )
        selected_page = st.radio(
            "Choose a page",
            NAVIGATION,
            label_visibility="collapsed",
        )
        st.divider()
        st.caption("Use the words and icons together to find a page.")
        if not GEMINI_API_KEY:
            st.caption("Offline answers are ready.")

    st.markdown(
        '<main id="main-content" aria-label="EcoShield AI page content"></main>',
        unsafe_allow_html=True,
    )
    page = selected_page.split(" ", 1)[1]
    pages = {
        "Home": render_home,
        "Air Quality": render_air_quality,
        "Ask EcoShield": render_assistant,
        "Daily Routine": render_routine,
        "Clean-air Home": render_indoor_air,
        "Greener Choices": render_alternatives,
        "My Impact": render_impact,
        "Community": render_community,
    }
    pages[page]()


if __name__ == "__main__":
    main()
