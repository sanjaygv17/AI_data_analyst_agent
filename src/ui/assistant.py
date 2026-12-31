import logging
import time

import pandas as pd
import streamlit as st

from src.ui import store
from src.ui.components import (
    empty_state,
    page_header,
    section_heading,
    show_data_download,
    style_chart,
)


LOGGER = logging.getLogger(__name__)
SUGGESTED_QUESTIONS = [
    "Show the top 5 countries by revenue.",
    "How many customers are there?",
    "Which genre has the most tracks?",
    "Show monthly revenue trends.",
    "Who are the top 10 customers?",
]


def _new_conversation():
    st.session_state["current_conversation_id"] = store.create_conversation()


def _display_run(run):
    with st.chat_message("user"):
        st.write(run["question"])

    with st.chat_message("assistant"):
        if run["status"] == "clarification":
            st.info(run["explanation"] or "Please clarify your question.")
            return
        if run["status"] != "success":
            st.error(run["error_message"] or "The query could not be completed.")
            if run["sql"]:
                with st.expander("Generated SQL"):
                    st.code(run["sql"], language="sql")
            return

        timing = (
            f'{run["execution_ms"]:.0f} ms'
            if run["execution_ms"] is not None else "not measured"
        )
        st.markdown(
            '<span class="status-pill">Query completed</span> &nbsp; '
            '<span class="muted-copy">%d rows · SQL execution %s</span>'
            % (len(run["rows"]), timing),
            unsafe_allow_html=True,
        )

        with st.expander("SQL Query", expanded=False):
            st.code(run["sql"], language="sql")

        with st.expander("Query Results", expanded=True):
            frame = pd.DataFrame(run["rows"], columns=run["columns"])
            st.dataframe(frame, width="stretch", hide_index=True)
            show_data_download(
                frame,
                "Download CSV",
                "datawise-query-results.csv",
                "assistant-download-" + run["id"],
            )

        with st.expander("Data Visualization", expanded=False):
            from src.charts import make_chart

            figure = make_chart(run["columns"], run["rows"])
            if figure is None:
                st.caption("These results do not contain a suitable chartable series.")
            else:
                st.plotly_chart(
                    style_chart(figure, 360),
                    width="stretch",
                    key="assistant-chart-" + run["id"],
                )

        with st.expander("Explanation", expanded=True):
            st.write(run["explanation"] or "No explanation was returned.")


def _public_error(error):
    message = str(error).casefold()
    if any(token in message for token in ("429", "quota", "resource_exhausted", "rate limit")):
        return "Gemini is rate-limited right now. Please wait a moment before trying again."
    if "gemini_api_key" in message or "not found in environment variables" in message:
        return "Gemini is not configured. Add the API key to your local environment, then restart the app."
    return "The assistant could not complete this request. Please try again."


def _process_question(question, conversation_id, previous_runs):
    history = [
        (item["standalone_question"] or item["question"], item["sql"])
        for item in reversed(previous_runs)
        if item["status"] == "success" and item["sql"]
    ][-5:]

    try:
        with st.spinner("Understanding your question and querying the database..."):
            from src.memory import rewrite_question
            from src.agent import answer_question

            standalone = rewrite_question(history, question)
            result = answer_question(standalone)

        if result.get("clarification"):
            store.add_run(
                question=question,
                standalone_question=standalone,
                status="clarification",
                kind="assistant",
                conversation_id=conversation_id,
                explanation=result["clarification"],
            )
        elif result.get("success"):
            store.add_run(
                question=question,
                standalone_question=standalone,
                status="success",
                kind="assistant",
                conversation_id=conversation_id,
                sql=result.get("sql"),
                execution_ms=result.get("execution_ms"),
                columns=result.get("columns"),
                rows=result.get("rows"),
                explanation=result.get("explanation"),
            )
        else:
            store.add_run(
                question=question,
                standalone_question=standalone,
                status="failed",
                kind="assistant",
                conversation_id=conversation_id,
                sql=result.get("sql"),
                execution_ms=result.get("execution_ms"),
                error_message="The query was not completed safely. Try rephrasing the request.",
            )
    except Exception as error:
        LOGGER.exception("AI assistant request failed")
        store.add_run(
            question=question,
            status="failed",
            kind="assistant",
            conversation_id=conversation_id,
            error_message=_public_error(error),
        )


def render():
    page_header(
        "AI Assistant",
        "Ask questions in plain language. DataWise validates SQL and runs it against the read-only Chinook database.",
        "NATURAL LANGUAGE ANALYSIS",
    )

    conversation_id = st.session_state.get("current_conversation_id")
    if not conversation_id:
        conversation_id = store.create_conversation()
        st.session_state["current_conversation_id"] = conversation_id

    history_column, chat_column = st.columns([1, 2.7], gap="large")
    with history_column:
        st.button(
            "＋  New conversation",
            type="primary",
            width="stretch",
            on_click=_new_conversation,
            key="assistant-new-conversation",
        )
        search = st.text_input(
            "Search conversations",
            placeholder="Search conversations...",
            label_visibility="collapsed",
            key="conversation-search",
        )
        section_heading("Conversations")
        conversations = store.get_conversations(search)
        if not conversations:
            st.caption("No matching conversations.")
        for conversation in conversations[:30]:
            label = conversation["title"][:32]
            if conversation["id"] == conversation_id:
                label = "●  " + label
            if st.button(
                label,
                key="conversation-" + conversation["id"],
                width="stretch",
                help=conversation["title"],
            ):
                st.session_state["current_conversation_id"] = conversation["id"]
                st.rerun()

        current_runs = store.get_runs(conversation_id, limit=100)
        if current_runs:
            section_heading("Recent Questions")
            for index, run in enumerate(current_runs[:5]):
                if st.button(
                    run["question"][:48],
                    key="recent-question-" + str(index) + run["id"],
                    width="stretch",
                ):
                    st.session_state["pending_question"] = (
                        run["standalone_question"] or run["question"]
                    )
                    st.rerun()

    with chat_column:
        current_runs = store.get_runs(conversation_id, limit=100)
        if not current_runs:
            st.markdown(
                '<div class="empty-state"><strong>Welcome to DataWise AI</strong><br>'
                'Ask a question about sales, customers, music, or any of the available database tables.</div>',
                unsafe_allow_html=True,
            )
            if st.session_state.get("show_suggestions", True):
                section_heading("Try asking")
                suggestion_columns = st.columns(2)
                for index, question in enumerate(SUGGESTED_QUESTIONS):
                    with suggestion_columns[index % 2]:
                        if st.button(
                            question,
                            key="suggested-question-" + str(index),
                            width="stretch",
                        ):
                            st.session_state["pending_question"] = question
                            st.rerun()
        else:
            for run in reversed(current_runs):
                _display_run(run)

        prompt = st.chat_input(
            "Ask a question about your database...",
            key="assistant-chat-input",
        )
        pending = st.session_state.pop("pending_question", None)
        question = pending or prompt
        if question:
            _process_question(
                question,
                conversation_id,
                current_runs,
            )
            st.rerun()
