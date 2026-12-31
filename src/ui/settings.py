import os
from pathlib import Path

import streamlit as st

from src.schema import DB_PATH
from src.ui import data
from src.ui.components import metric_row, page_header, section_heading


def _api_configuration():
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass

    configured = bool(os.getenv("GEMINI_API_KEY"))
    model_name = "Not configured"
    if configured:
        from src.llm import MODEL_NAME

        model_name = MODEL_NAME
    return configured, model_name


def render():
    page_header(
        "Settings",
        "Manage local workspace preferences and check database and model configuration.",
        "WORKSPACE CONFIGURATION",
    )

    preferences, status = st.columns([1.2, 1], gap="large")
    with preferences:
        section_heading("Application Preferences")
        st.selectbox(
            "Default analytics chart",
            ["Bar", "Line", "Area", "Donut"],
            key="preferred_chart",
        )
        st.toggle(
            "Show suggested questions in AI Assistant",
            key="show_suggestions",
            value=st.session_state.get("show_suggestions", True),
        )
        st.caption("Theme can be changed from the top navigation.")

    with status:
        section_heading("Connection Status")
        db_ok = False
        try:
            db_ok = int(data.read_query("SELECT 1 AS connected").iloc[0]["connected"]) == 1
        except (ValueError, RuntimeError, IndexError) as error:
            db_ok = False
            st.error("Database status check failed: %s" % error)

        configured, model_name = _api_configuration()
        metric_row([
            {
                "label": "Chinook SQLite",
                "value": "Connected" if db_ok else "Unavailable",
                "delta": "Read-only connection",
            },
            {
                "label": "Gemini API",
                "value": "Configured" if configured else "Not configured",
                "delta": "Configuration only; no test call made",
            },
        ])
        st.caption("API keys are never displayed or sent to the browser.")

    section_heading("Database Information")
    try:
        tables = data.read_table_overview()
        total_rows = int(tables["Rows"].sum())
        total_tables = len(tables)
        metric_row([
            {"label": "Database", "value": "Chinook SQLite"},
            {"label": "File", "value": Path(DB_PATH).name},
            {"label": "Tables / records", "value": f"{total_tables} / {total_rows:,}"},
        ])
    except (ValueError, RuntimeError) as error:
        st.error("Database overview could not be loaded: %s" % error)

    section_heading("Model Information")
    st.write("**Provider:** Google Gemini")
    st.write("**Model:** %s" % model_name)
    st.caption(
        "The model is contacted only when a user submits a question to the AI Assistant."
    )

    section_heading("Application Information")
    st.write("**Application:** DATAWISE AI")
    st.write("**Purpose:** Natural-language analysis for the Chinook database.")
    st.write("**SQL safety:** SQLGlot validation and read-only SQLite execution.")
