import re

import streamlit as st

from agent import SupportChatbot
from database import (
    all_appointments,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import SunshineTools

st.set_page_config(
    page_title="Sunshine Auto Sales",
    page_icon="🚗",
    layout="wide",
)

create_tables(DB_FILE)

if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot(
        "Sunny",
        INSTRUCTIONS,
        SunshineTools(DB_FILE),
        FallbackModel(
            OllamaModel(MODEL_NAME),
            KeywordModel(),
        ),
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("Sunshine Auto Sales")
st.caption("Your AI-powered dealership assistant")

customer_tab, staff_tab = st.tabs(["Customer", "Staff"])

with customer_tab:
    st.subheader("Chat with Sunny")
    st.info("Ask about vehicles, test drives, or appointment changes.")

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.session_state.bot.history = []
        st.rerun()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("How can we help you today?")

    if prompt:
        card_pattern = r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"

        if re.search(card_pattern, prompt):
            st.warning("Please do not share payment-card numbers.")
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.chat_message("user"):
                st.write(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Sunny is thinking..."):
                    reply = st.session_state.bot.respond(prompt)
                st.write(reply)

            st.session_state.messages.append({"role": "assistant", "content": reply})

    st.caption(f"Customer messages: {st.session_state.bot.count_user_messages()}")

with staff_tab:
    st.subheader("Staff Review Dashboard")
    st.warning("Educational demo: staff access is not authenticated.")

    if "staff_notice" in st.session_state:
        st.success(st.session_state.pop("staff_notice"))

    requests = waiting_requests(DB_FILE)

    st.metric("Pending requests", len(requests))

    if not requests:
        st.info("No pending appointment-change requests.")

    for request in requests:
        number = request["number"]

        with st.container(border=True):
            st.write(f"Request #{number}")
            st.write(f"Appointment: {request['appointment_id']}")
            st.write(f"Requested date: {request['new_date']}")

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "Approve",
                    key=f"approve_{number}",
                ):
                    st.session_state.staff_notice = approve_request(DB_FILE, number)
                    st.rerun()

            with col2:
                if st.button(
                    "Reject",
                    key=f"reject_{number}",
                ):
                    st.session_state.staff_notice = reject_request(DB_FILE, number)
                    st.rerun()

    st.subheader("Current Appointments")
    st.dataframe(
        all_appointments(DB_FILE),
        use_container_width=True,
        hide_index=True,
    )

    if st.button("Refresh dashboard"):
        st.rerun()

st.divider()
st.caption("Sunshine Auto Sales | ISM3232 Final Project")
