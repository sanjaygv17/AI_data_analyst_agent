import streamlit as st

from src.ui.components import page_header, section_heading


def render():
    page_header(
        "Help & Support",
        "A quick guide to asking questions and exploring this read-only analytics workspace.",
        "HELP CENTER",
    )

    section_heading("Getting Started")
    st.markdown(
        """
        1. Open **AI Assistant** and ask a question in plain language.
        2. Review the generated SQL, result table, chart, and explanation.
        3. Use **Data Explorer** to inspect tables and columns before asking more detailed questions.
        4. Use **SQL Workspace** for a hand-written, read-only `SELECT` query.
        """
    )

    section_heading("Safety and Data")
    st.info(
        "Queries run against the Chinook SQLite database using SQLGlot validation "
        "and a read-only connection. The SQL workspace does not allow database changes."
    )
    st.caption(
        "Query history is stored locally in a separate DataWise history database. "
        "Use Query History to remove it."
    )

    section_heading("Tips")
    with st.expander("How can I get a more accurate answer?"):
        st.write(
            "Name the metric, date range, and grouping you need. For example, "
            "ask for invoice revenue by billing country for a particular year."
        )
    with st.expander("Why might the assistant ask for clarification?"):
        st.write(
            "Some business terms can have multiple meanings. The assistant asks "
            "before choosing a metric or time period that you did not specify."
        )
    with st.expander("What does the success rate measure?"):
        st.write(
            "It is based on saved AI and SQL workspace query runs in this local "
            "installation, not on all database activity."
        )
