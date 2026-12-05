# Author: Musfique Hossain Fahim

import re

import streamlit as st

from agent import SupportChatbot
from database import (
    all_appointments,
    all_vehicles,
    approve_request,
    create_tables,
    reject_request,
    status_report,
    update_vehicle_price,
    vehicle_ids,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import SunshineTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the selected model."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Display text without treating dollar signs as math."""
    st.markdown(text.replace("$", "\\$"))


st.set_page_config(
    page_title="Sunshine Auto Sales",
    page_icon="🚗",
    layout="wide",
)

create_tables(DB_FILE)

st.title("🚗 Sunshine Auto Sales")
st.caption("Vehicle Sales and Customer Support")

choice = st.sidebar.radio(
    "Model",
    [COURSE_MODEL, KEYWORDS_ONLY],
)

st.sidebar.caption(
    "If Ollama is unavailable, keyword rules answer instead. "
    "Keyword rules can look up records but cannot file appointment changes."
)

if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot(
        "Sunny",
        INSTRUCTIONS,
        SunshineTools(DB_FILE),
        KeywordModel(),
    )

bot = st.session_state.bot
bot.model = make_model(choice)

if "messages" not in st.session_state:
    st.session_state.messages = []

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    st.subheader("Chat with Sunny")
    st.write("Ask about vehicles, prices, availability, or appointments.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            show(message["content"])

    prompt = st.chat_input("Ask Sunny about a vehicle or appointment")

    if prompt:
        card_pattern = r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"

        if re.search(card_pattern, prompt):
            st.warning("Please do not share payment-card numbers.")
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.spinner("Sunny is thinking..."):
                reply = bot.respond(prompt)

            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.rerun()

    st.caption(f"Customer messages: {bot.count_user_messages()}")

with staff_tab:
    st.subheader("Staff Review Dashboard")
    st.warning("Educational demo: staff access is not authenticated.")

    if "staff_notice" in st.session_state:
        st.success(st.session_state.staff_notice)
        del st.session_state.staff_notice

    st.subheader("Waiting for approval")

    waiting = waiting_requests(DB_FILE)

    if not waiting:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["number"]

        text_col, approve_col, reject_col = st.columns([4, 1, 1])

        text_col.text(
            f"Request {number}: {request['appointment_id']} to {request['new_date']}"
        )

        if approve_col.button("Approve", key=f"approve_{number}"):
            st.session_state.staff_notice = approve_request(DB_FILE, number)
            st.rerun()

        if reject_col.button("Reject", key=f"reject_{number}"):
            st.session_state.staff_notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Current Appointments")
    st.dataframe(
        all_appointments(DB_FILE),
        width="stretch",
        hide_index=True,
    )

    st.subheader("Appointments by Status")
    st.dataframe(
        status_report(DB_FILE),
        width="stretch",
        hide_index=True,
    )

    st.subheader("Vehicle Inventory")
    st.dataframe(
        all_vehicles(DB_FILE),
        width="stretch",
        hide_index=True,
    )

    st.subheader("Update Vehicle Price")

    with st.form("update_price"):
        vehicle_id = st.selectbox("Vehicle ID", vehicle_ids(DB_FILE))

        price = st.number_input(
            "New price ($)",
            min_value=0.0,
            step=0.01,
            format="%.2f",
        )

        if st.form_submit_button("Save"):
            update_vehicle_price(DB_FILE, vehicle_id, price)

            st.session_state.staff_notice = (
                f"Vehicle {vehicle_id} price updated to ${price:,.2f}."
            )
            st.rerun()

    if st.button("Refresh dashboard"):
        st.rerun()

st.divider()
st.caption("Sunshine Auto Sales | ISM3232 Final Project")
