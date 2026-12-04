# app.py
# Author: Cameron McGraw

import streamlit as st

from agent import SupportChatbot
from database import (
    approve_request,
    create_tables,
    reject_request,
    status_report,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import NorthlineFitnessTools


COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()

    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Write text in the page."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)

st.title("Northline Fitness Studio")

choice = st.sidebar.radio(
    "Model",
    [COURSE_MODEL, KEYWORDS_ONLY],
)

st.sidebar.caption(
    "If Ollama is not running, the keyword rules answer instead. "
    "They can look up fitness classes and bookings but cannot approve "
    "booking changes."
)


if "bot" not in st.session_state:
    tools = NorthlineFitnessTools(DB_FILE)

    st.session_state.bot = SupportChatbot(
        "Sunny",
        INSTRUCTIONS,
        tools,
        KeywordModel(),
    )

bot = st.session_state.bot
bot.model = make_model(choice)


chat_tab, staff_tab = st.tabs(["Chat", "Staff"])


with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])

    user_message = st.chat_input(
        "Ask Sunny about fitness classes, bookings, or a booking change"
    )

    if user_message:
        with st.spinner("Sunny is thinking..."):
            bot.respond(user_message)

        st.rerun()


with staff_tab:
    st.header("Staff Dashboard")

    st.subheader("Booking Change Request Report")

    report = status_report(DB_FILE)

    if report:
        st.dataframe(report, use_container_width=True)
    else:
        st.info("No booking change requests found.")

    st.divider()

    st.subheader("Pending Booking Change Requests")

    requests = waiting_requests(DB_FILE)

    if requests:
        for request in requests:
            request_id = request["request_id"]

            st.write(f"Request #{request_id}")
            st.write(f"Booking ID: {request['booking_id']}")
            st.write(f"Requested Class: {request['new_class_id']}")

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "Approve",
                    key=f"approve_{request_id}",
                ):
                    approve_request(DB_FILE, request_id)
                    st.success("Booking change approved.")
                    st.rerun()

            with col2:
                if st.button(
                    "Reject",
                    key=f"reject_{request_id}",
                ):
                    reject_request(DB_FILE, request_id)
                    st.success("Booking change rejected.")
                    st.rerun()

            st.divider()

    else:
        st.info("There are no pending booking change requests.")