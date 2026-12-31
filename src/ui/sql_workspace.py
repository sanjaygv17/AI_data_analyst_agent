import time

import pandas as pd
import streamlit as st

from src.safety import run_sql, validate
from src.ui import store
from src.ui.components import (
    page_header,
    section_heading,
    show_data_download,
)


STARTER_SQL = (
    "SELECT Name, UnitPrice\n"
    "FROM Track\n"
    "ORDER BY UnitPrice DESC\n"
    "LIMIT 10"
)


def _clear_editor():
    st.session_state["sql_editor"] = ""
    st.session_state.pop("sql_workspace_result", None)


def _execute(sql):
    is_safe, result = validate(sql)
    if not is_safe:
        message = str(result)
        store.add_run(
            question="SQL Workspace query",
            status="failed",
            kind="sql",
            sql=sql,
            error_message=message,
        )
        return {"ok": False, "error": message, "sql": sql}

    start = time.perf_counter()
    output = run_sql(result)
    elapsed_ms = (time.perf_counter() - start) * 1000
    store.add_run(
        question="SQL Workspace query",
        status="success" if output["ok"] else "failed",
        kind="sql",
        sql=result,
        execution_ms=elapsed_ms,
        columns=output.get("columns"),
        rows=output.get("rows"),
        error_message=output.get("error"),
    )
    return {
        "ok": output["ok"],
        "error": output.get("error"),
        "sql": result,
        "columns": output.get("columns"),
        "rows": output.get("rows"),
        "execution_ms": elapsed_ms,
    }


def render():
    page_header(
        "SQL Workspace",
        "Run read-only SQLite SELECT queries with the same SQLGlot validation used by the AI agent.",
        "SAFE QUERY WORKSPACE",
    )

    if "sql_editor" not in st.session_state:
        st.session_state["sql_editor"] = STARTER_SQL

    left, right = st.columns([1.5, 1], gap="large")
    with left:
        section_heading("SQL Editor")
        query = st.text_area(
            "SQL query",
            key="sql_editor",
            height=230,
            label_visibility="collapsed",
            help="Only one SELECT statement is accepted. Unsafe statements are rejected before execution.",
        )
        control, _ = st.columns([1, 3])
        with control:
            st.button(
                "Clear editor",
                on_click=_clear_editor,
                key="clear-sql-editor",
                width="stretch",
            )
        if query.strip():
            with st.expander("Syntax-highlighted SQL preview", expanded=False):
                st.code(query, language="sql")
        run_clicked = st.button(
            "Run safe query",
            type="primary",
            key="run-sql-workspace",
            width="stretch",
        )
        if run_clicked:
            with st.spinner("Validating and running the read-only query..."):
                st.session_state["sql_workspace_result"] = _execute(query)

    with right:
        section_heading("Safety Controls")
        st.markdown(
            """
            - Only a single `SELECT` statement is allowed.
            - SQLGlot validates the statement before execution.
            - Database execution uses the existing read-only SQLite function.
            - A 100-row limit is applied when a query has no explicit limit.
            """
        )
        st.info("This workspace cannot change the database.")

    result = st.session_state.get("sql_workspace_result")
    if result:
        section_heading("Query Results")
        if not result["ok"]:
            st.error(result["error"])
        else:
            st.success(
                "Query completed in %.0f ms · %d rows returned."
                % (result["execution_ms"], len(result["rows"]))
            )
            frame = pd.DataFrame(
                result["rows"],
                columns=result["columns"],
            )
            st.dataframe(frame, width="stretch", hide_index=True)
            show_data_download(
                frame,
                "Download results as CSV",
                "datawise-sql-results.csv",
                "sql-workspace-download",
            )
