from datetime import datetime

import streamlit as st

from src.ui import store
from src.ui.components import (
    page_header,
    section_heading,
    show_data_download,
)


def _ask_again(run):
    st.session_state["pending_question"] = (
        run["standalone_question"] or run["question"]
    )
    st.session_state["pending_route"] = "AI Assistant"


def _open_sql(run):
    st.session_state["sql_editor"] = run["sql"] or ""
    st.session_state["pending_route"] = "SQL Workspace"


def _clear_history():
    store.clear_history()
    st.session_state.pop("current_conversation_id", None)
    st.session_state["current_conversation_id"] = store.create_conversation()


def render():
    page_header(
        "Query History",
        "Search past questions and SQL, review outcomes, save useful queries, or run them again.",
        "WORKSPACE ACTIVITY",
    )

    filters, actions = st.columns([3, 1])
    with filters:
        search = st.text_input(
            "Search history",
            placeholder="Search questions or SQL...",
            key="query-history-search",
        )
        status = st.selectbox(
            "Status",
            ["All", "Successful", "Failed", "Clarification"],
            key="query-history-status",
        )
    with actions:
        st.write("")
        st.write("")
        if st.button(
            "Clear all history",
            key="clear-query-history",
            width="stretch",
        ):
            st.session_state["confirm-clear-history"] = True

    if st.session_state.get("confirm-clear-history"):
        st.warning("This permanently removes local query and conversation history.")
        confirm, cancel = st.columns(2)
        with confirm:
            if st.button("Confirm clear", type="primary", key="confirm-clear-history-button"):
                _clear_history()
                st.session_state["confirm-clear-history"] = False
                st.rerun()
        with cancel:
            if st.button("Cancel", key="cancel-clear-history-button"):
                st.session_state["confirm-clear-history"] = False
                st.rerun()

    status_filter = None if status == "All" else status.casefold()
    runs = store.get_runs(search=search, status=status_filter)
    section_heading("Saved Activity", "%d matching entries." % len(runs))

    if not runs:
        st.markdown(
            '<div class="empty-state">No queries match these filters yet.</div>',
            unsafe_allow_html=True,
        )
        return

    for run in runs:
        created = datetime.fromisoformat(run["created_at"]).astimezone()
        status_label = run["status"].title()
        title = run["question"][:110]
        with st.expander(
            "%s  ·  %s  ·  %s" % (status_label, title, created.strftime("%b %d, %Y %H:%M")),
            expanded=False,
        ):
            details, controls = st.columns([2.4, 1])
            with details:
                st.caption(
                    "Origin: %s · SQL time: %s"
                    % (
                        "AI Assistant" if run["kind"] == "assistant" else "SQL Workspace",
                        (
                            "%.0f ms" % run["execution_ms"]
                            if run["execution_ms"] is not None else "not measured"
                        ),
                    )
                )
                if run["sql"]:
                    st.code(run["sql"], language="sql")
                if run["error_message"]:
                    st.error(run["error_message"])
                if run["explanation"]:
                    st.write(run["explanation"])
                if run["status"] == "success" and run["columns"]:
                    import pandas as pd

                    frame = pd.DataFrame(run["rows"], columns=run["columns"])
                    st.dataframe(frame, width="stretch", hide_index=True)
                    show_data_download(
                        frame,
                        "Download results as CSV",
                        "datawise-history-results.csv",
                        "history-download-" + run["id"],
                    )
            with controls:
                if run["sql"]:
                    label = "★ Saved" if run["saved"] else "☆ Save query"
                    if st.button(label, key="save-history-" + run["id"], width="stretch"):
                        store.set_saved(run["id"], not run["saved"])
                        st.rerun()
                if run["kind"] == "assistant":
                    st.button(
                        "Ask again",
                        key="ask-again-" + run["id"],
                        on_click=_ask_again,
                        args=(run,),
                        width="stretch",
                    )
                elif run["sql"]:
                    st.button(
                        "Open in SQL Workspace",
                        key="open-sql-" + run["id"],
                        on_click=_open_sql,
                        args=(run,),
                        width="stretch",
                    )
