import streamlit as st

from src.ui import store
from src.ui.components import page_header, section_heading


def _ask_again(run):
    st.session_state["pending_question"] = (
        run["standalone_question"] or run["question"]
    )
    st.session_state["pending_route"] = "AI Assistant"


def _open_sql(run):
    st.session_state["sql_editor"] = run["sql"] or ""
    st.session_state["pending_route"] = "SQL Workspace"


def render():
    page_header(
        "Saved Queries",
        "Keep frequently used questions and safe SQL close at hand.",
        "PERSONAL LIBRARY",
    )
    search = st.text_input(
        "Search saved queries",
        placeholder="Search saved questions or SQL...",
        key="saved-query-search",
    )
    runs = store.get_runs(search=search, saved=True)
    section_heading("Your Library", "%d saved queries." % len(runs))
    if not runs:
        st.markdown(
            '<div class="empty-state">Save a query from Query History to build your library.</div>',
            unsafe_allow_html=True,
        )
        return

    for run in runs:
        with st.expander(run["question"][:100], expanded=False):
            st.code(run["sql"] or "", language="sql")
            left, right = st.columns(2)
            if run["kind"] == "assistant":
                left.button(
                    "Ask again",
                    key="saved-ask-" + run["id"],
                    on_click=_ask_again,
                    args=(run,),
                    width="stretch",
                )
            else:
                left.button(
                    "Open in SQL Workspace",
                    key="saved-open-" + run["id"],
                    on_click=_open_sql,
                    args=(run,),
                    width="stretch",
                )
            if right.button(
                "Remove from saved",
                key="saved-remove-" + run["id"],
                width="stretch",
            ):
                store.set_saved(run["id"], False)
                st.rerun()
