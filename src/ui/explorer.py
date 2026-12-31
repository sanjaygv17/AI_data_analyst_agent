import streamlit as st

from src.ui import data
from src.ui.components import (
    page_header,
    section_heading,
    show_data_download,
)


def render():
    page_header(
        "Data Explorer",
        "Browse real tables, inspect column types, and preview read-only records.",
        "DATABASE CATALOG",
    )

    tables = data.read_database_tables()
    search = st.text_input(
        "Search database tables",
        placeholder="Search by table name...",
        key="table-search",
    )
    filtered = [name for name in tables if search.casefold() in name.casefold()]
    if not filtered:
        st.info("No tables match that search.")
        return

    left, right = st.columns([1, 2.2], gap="large")
    with left:
        section_heading("Available Tables", f"{len(tables)} tables in the connected database.")
        selected = st.selectbox(
            "Select a table",
            filtered,
            key="selected-database-table",
        )
        selected_count, _ = data.read_table_data(selected, limit=1)
        st.metric("Total rows", f"{selected_count:,}")
        st.markdown("**Description**")
        st.write(data.read_table_description(selected))

    with right:
        columns = data.read_table_columns(selected)
        section_heading("Columns", f"{len(columns)} fields in `{selected}`.")
        st.dataframe(
            columns,
            width="stretch",
            hide_index=True,
            column_config={
                "primary_key": st.column_config.CheckboxColumn("Primary key"),
                "nullable": st.column_config.CheckboxColumn("Nullable"),
            },
        )

    section_heading("Sample Records", "Preview is limited to 10 rows and uses the read-only database connection.")
    _, sample = data.read_table_data(selected, limit=10)
    st.dataframe(sample, width="stretch", hide_index=True)
    show_data_download(
        sample,
        "Download sample CSV",
        "%s-sample.csv" % selected.lower(),
        "table-sample-download",
    )
