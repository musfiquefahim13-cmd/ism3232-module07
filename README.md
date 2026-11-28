# Sunshine Auto Sales

Author: Musfique Hossain Fahim
Course: ISM3232 - Developer Foundations

## Project Overview

Sunshine Auto Sales is an AI-powered customer service
assistant for a fictional used-car dealership in Tampa,
Florida. It uses Python and SQLite to manage vehicle
information and test-drive appointments.

## Features

- Vehicle price and availability lookup
- Test-drive appointment lookup
- Appointment-change requests
- Staff approval and rejection
- Persistent SQLite database
- Ollama integration and keyword fallback
- Human handoff for financing and payment questions
- Payment-card number protection

## Installation

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## Run the Application

    python3 main.py

## Run Automated Tests

    ruff check .
    python3 -m pytest -q

All 25 automated tests passed during development.

## Safety and Guardrails

The assistant uses verified database information.
Appointment changes require valid future dates.
Requests remain pending until staff approve them.

Financing, credit decisions, loan approvals and payment
questions are routed to a human before calling the model.

Common payment-card number formats are blocked before
being recorded in conversation history or sent to the model.

## Limitations

This is an educational prototype using fictional data.
The staff review interface runs in both the terminal and Streamlit.
Customer IDs do not provide identity authentication.
The payment-card filter is not production-grade security.


## Web Application

Run the website using:

    python3 -m streamlit run app.py --server.port 8502

Open http://localhost:8502 in your browser.

The Customer tab provides chatbot assistance.
The Staff tab supports appointment approvals and rejections.
Staff access is not authenticated in this educational demo.

## Final Testing

    ruff check .
    python3 -m pytest -q

Final verified result: 25 automated tests passed.
