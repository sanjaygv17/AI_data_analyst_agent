import streamlit as st

from src.ui import (
    analytics,
    assistant,
    dashboard,
    data,
    explorer,
    help as help_page,
    history,
    saved_queries,
    settings,
    sql_workspace,
    store,
)

from src.ui.components import brand_markup
from src.ui.styles import apply_theme
from src.storage import init_db


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="DATAWISE AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# DATABASE INITIALIZATION
# ==================================================

init_db()
store.initialize_store()


# ==================================================
# SESSION STATE
# ==================================================

st.session_state.setdefault("page", "Dashboard")
st.session_state.setdefault("light_mode", False)
st.session_state.setdefault("show_suggestions", True)

st.session_state.setdefault("history", [])
st.session_state.setdefault("messages", [])
st.session_state.setdefault("conversation_id", None)


# ==================================================
# APPLICATION PAGES
# ==================================================

pages = [
    "Dashboard",
    "AI Assistant",
    "Query History",
    "Data Explorer",
    "Analytics",
    "SQL Workspace",
    "Saved Queries",
    "Settings",
    "Help & Support",
]


# ==================================================
# PAGE ICONS
# ==================================================

nav_symbols = {
    "Dashboard": "◫",
    "AI Assistant": "✧",
    "Query History": "◷",
    "Data Explorer": "▤",
    "Analytics": "▥",
    "SQL Workspace": "</>",
    "Saved Queries": "☆",
    "Settings": "⚙",
    "Help & Support": "?",
}


# ==================================================
# ROUTING
# ==================================================

pending_route = st.session_state.pop("pending_route", None)

if pending_route in pages:
    st.session_state["page"] = pending_route


# ==================================================
# THEME
# ==================================================

apply_theme(st.session_state["light_mode"])


# ==================================================
# CUSTOM APPLICATION STYLING
# ==================================================

st.markdown(
    """
    <style>

    /* ------------------------------------------
       MAIN APPLICATION LAYOUT
    ------------------------------------------ */

    .block-container {
        box-sizing: border-box;
        width: 100%;
        max-width: none;
        padding: 5.4rem clamp(1rem, 2.5vw, 2.5rem) 2rem;
    }

    /* ------------------------------------------
       FIXED TOP NAVBAR
    ------------------------------------------ */

/* ==========================================
   NAVBAR HEADER
========================================== */

header[data-testid="stHeader"] {
    background: transparent !important;
    z-index: 1001 !important;
}

/* ==========================================
   FIXED NAVBAR
========================================== */

.st-key-topbar {
    position: fixed !important;
    top: 0 !important;
    left: 255px !important;
    right: 0 !important;

    width: auto !important;
    max-width: calc(100vw - 255px) !important;

    height: 4.5rem !important;
    min-height: 4.5rem !important;

    box-sizing: border-box !important;
    padding: 0.55rem clamp(0.75rem, 2vw, 2rem) !important;
    margin: 0 !important;

    z-index: 1000 !important;

    background: var(--panel-raised, #171f33) !important;
    border-bottom: 1px solid var(--line, rgba(148, 163, 184, 0.16)) !important;
    box-shadow: 0 8px 24px rgba(2, 6, 16, 0.16) !important;
    backdrop-filter: blur(14px);

    overflow: visible !important;
}

/* ==========================================
   NAVBAR CONTENT
========================================== */

.st-key-topbar [data-testid="stVerticalBlock"] {
    gap: 0 !important;
    width: 100% !important;
    max-width: 100% !important;
}

.st-key-topbar [data-testid="stHorizontalBlock"] {
    width: 100% !important;
    max-width: 100% !important;
    align-items: center !important;
    gap: 0.6rem !important;
}

.st-key-topbar [data-testid="column"] {
    min-width: 0 !important;
}

/* ==========================================
   CLICKABLE NAVBAR ELEMENTS
========================================== */

.st-key-topbar button,
.st-key-topbar input {
    pointer-events: auto !important;
    position: relative !important;
}

/* Keep the Ask AI button above decorative layers */
.st-key-topbar button[kind="primary"] {
    position: relative !important;
    z-index: 1005 !important;
    cursor: pointer !important;
    pointer-events: auto !important;
    min-width: 90px !important;
    white-space: nowrap !important;
}

/* Theme button */
.st-key-topbar button {
    cursor: pointer !important;
}

/* Search input */
.st-key-topbar input {
    width: 100% !important;
}

.st-key-topbar input:focus {
    outline: 2px solid #8b5cf6 !important;
    outline-offset: 1px;
}

/* ==========================================
   NAVBAR BRAND
========================================== */

.topbar-brand {
    font-size: 20px;
    font-weight: 800;
    letter-spacing: -0.8px;
    white-space: nowrap;
    line-height: 1.2;
}

.topbar-brand span {
    color: #8b5cf6;
}

/* ==========================================
   RESPONSIVE - TABLETS
========================================== */

@media (max-width: 1100px) {

    .st-key-topbar {
        padding: 0.5rem 0.8rem !important;
    }

    .st-key-topbar [data-testid="stHorizontalBlock"] {
        gap: 0.35rem !important;
    }

    .topbar-brand {
        font-size: 17px;
    }
}

/* ==========================================
   RESPONSIVE - SMALL SCREENS
========================================== */

@media (max-width: 768px) {

    .st-key-topbar {
        left: 0 !important;
        right: 0 !important;
        max-width: 100vw !important;
        padding: 0.5rem !important;
    }

    .topbar-brand {
        font-size: 15px;
    }

    .st-key-topbar button {
        font-size: 12px !important;
        padding: 0.4rem !important;
    }
}

/* ==========================================
   MAIN CONTENT SPACING
========================================== */

.block-container {
    padding-top: 5.8rem !important;
}


    /* ------------------------------------------
       SIDEBAR DESIGN
    ------------------------------------------ */

    section[data-testid="stSidebar"] {
        position: fixed;
        top: 0;
        height: 100vh;
        width: 255px;
        min-width: 255px;
        max-width: 255px;
        border-right: 1px solid rgba(128,128,128,0.15);
        box-shadow: 10px 0 30px rgba(2, 6, 16, 0.12);
         transform: none !important;
    visibility: visible !important;
}
    

    /* Keep the native toggle clickable, but remove its arrow glyph and header gap. */
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
        position: static !important;
        height: 0 !important;
        min-height: 0 !important;
        padding: 0 !important;
        transform:none !important;
        visibility: none !important;
        overflow: visible !important;
    }

    button[data-testid="stSidebarCollapseButton"] {
        position: absolute !important;
        top: 0.45rem !important;
        right: 0.5rem !important;
        z-index: 5 !important;
        width: 1.75rem !important;
        height: 1.75rem !important;
        padding: 0 !important;
    }

    button[data-testid="stSidebarCollapseButton"] svg,
    button[data-testid="stSidebarExpandButton"] svg {
        visibility: hidden !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        padding-top: 0rem !important;
    }

    section[data-testid="stSidebar"] > div {
        box-sizing: border-box;
        height: 120vh;
        overflow-y: hidden;
        padding: 0.5rem 0.85rem 0.75rem;
    }

    section[data-testid="stSidebar"] .dw-brand {
        margin-top: 0rem;
    }

    section[data-testid="stSidebar"] .dw-brand-mark {
    margin-right: 0.5rem;
        width: 2.25rem;
        height: 2.25rem;
    }

    section[data-testid="stSidebar"] .dw-brand-tagline {
        margin: 0.22rem 0 0.75rem;
        font-size: 0.72rem;
        line-height: 1.35;
    }

    /* Sidebar navigation buttons */
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 5px;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        border-radius: 9px;
        min-height: 0;
        padding: 6px 9px;
        margin-top: 0.3rem;
        transition: all 0.2s ease;
        border: 1px solid transparent;
        font-size: 18px;
        font-weight: 500;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label p {
        margin: 1;
        line-height: 1.25;
        font-size: 13px;
    }

    /* Hover effect */
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background: rgba(139, 92, 246, 0.12);
        border-color: rgba(139, 92, 246, 0.25);
        transform: translateX(3px);
    }

    /* Selected navigation item */
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background: rgba(139, 92, 246, 0.16);
        border: 1px solid rgba(139, 92, 246, 0.4);
        color: #a78bfa;
        font-weight: 700;
    }

    /* Sidebar section heading */
    .sidebar-section-heading {
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.2px;
        opacity: 0.6;
        margin: 12px 0 7px 8px;
    }

    section[data-testid="stSidebar"] [data-testid="stDivider"] {
    padding: 0.5rem 0.5rem;
        margin-top: 0.5rem 0;
    }

    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    
        margin-top: 0rem;
        font-size: 11px;
        line-height: 1.3;
    }
   

    /* ------------------------------------------
       BUTTON DESIGN
    ------------------------------------------ */

    div.stButton > button {
        border-radius: 9px;
        transition: all 0.2s ease;
    }

    div.stButton > button:hover {
        border-color: #8b5cf6;
        color: #a78bfa;
    }


    /* ------------------------------------------
       FOOTER
    ------------------------------------------ */

    .app-footer {
        text-align: center;
        padding: 18px 10px;
        margin-top: 30px;
        opacity: 0.6;
        font-size: 12px;
        border-top: 1px solid rgba(128,128,128,0.15);
    }

    .app-footer span {
        color: #8b5cf6;
        padding: 0 5px;
    }


    /* ------------------------------------------
       RESPONSIVE DESIGN
    ------------------------------------------ */

    @media (max-width: 900px) {
        .topbar-brand {
            font-size: 17px;
        }
    }

    @media (max-width: 600px) {
        .block-container {
            padding: 5rem 0.75rem 1.5rem;
        }

        .st-key-topbar {
            height: 4.1rem;
            min-height: 4.1rem !important;
            padding: 0.45rem 0.5rem !important;
        }

        .topbar-brand {
            font-size: 14px;
            letter-spacing: -0.35px;
        }

        .st-key-topbar .stButton > button,
        .st-key-topbar [data-testid="stFormSubmitButton"] > button {
            min-width: 0;
            padding: 0 0.35rem;
            font-size: 12px;
        }

        .st-key-topbar .stTextInput input {
            min-width: 0;
            padding-right: 0.35rem;
            padding-left: 0.5rem;
            font-size: 12px;
        }
    }

    @media (max-height: 700px) {
        section[data-testid="stSidebar"] > div {
            padding-top: 0.65rem;
            padding-bottom: 0.5rem;
        }

        section[data-testid="stSidebar"] .dw-brand-mark {
            width: 2rem;
            height: 2rem;
        }

        section[data-testid="stSidebar"] .dw-brand-tagline {
            margin-bottom: 0.45rem;
        }

        .sidebar-section-heading {
            margin-top: 8px;
            margin-bottom: 5px;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] {
            gap: 1px;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            padding-top: 4px;
            padding-bottom: 4px;
        }
    }

    @media (max-height: 560px) {
        section[data-testid="stSidebar"] > div {
            overflow-y: auto;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# RESPONSIVE NAVBAR
# =================================================

# ==================================================
# NAVBAR ROUTING
# ==================================================

pending_route = st.session_state.pop("pending_route", None)

if pending_route in pages:
    st.session_state["page"] = pending_route


# ==================================================
# NAVBAR CALLBACKS
# ==================================================

def toggle_theme():
    st.session_state["light_mode"] = not st.session_state["light_mode"]


def open_ai_assistant():
    st.session_state["pending_route"] = "AI Assistant"


# ==================================================
# RESPONSIVE NAVBAR
# ==================================================

with st.container(key="topbar"):

    topbar_columns = st.columns(
        [1.5, 4.5, 0.65, 1.3],
        gap="small",
        vertical_alignment="center",
    )

    # ----------------------------------------------
    # BRAND
    # ----------------------------------------------

    with topbar_columns[0]:

        st.markdown(
            '<div class="topbar-brand">'
            'DATAWISE <span>AI</span>'
            '</div>',
            unsafe_allow_html=True,
        )

    # ----------------------------------------------
    # GLOBAL SEARCH
    # ----------------------------------------------

    with topbar_columns[1]:

        with st.form(
            "global-search-form",
            clear_on_submit=False,
            border=False,
        ):

            search_input, search_button = st.columns(
                [8, 1],
                gap="small",
            )

            global_search = search_input.text_input(
                "Global search",
                placeholder="Search pages or ask a question...",
                label_visibility="collapsed",
            )

            search_submitted = search_button.form_submit_button(
                "⌕",
                help="Search workspace",
                width="stretch",
            )

    # ----------------------------------------------
    # THEME TOGGLE
    # ----------------------------------------------

    with topbar_columns[2]:

        st.button(
            "☼" if st.session_state["light_mode"] else "☾",
            key="theme-toggle",
            help="Toggle theme",
            width="stretch",
            on_click=toggle_theme,
        )

    # ----------------------------------------------
    # ASK AI
    # ----------------------------------------------

    with topbar_columns[3]:

        st.button(
            "✧ Ask AI",
            key="topbar-ask-ai",
            type="primary",
            help="Open AI Assistant",
            width="stretch",
            on_click=open_ai_assistant,
        )


# ==================================================
# GLOBAL SEARCH ACTION
# ==================================================

if search_submitted and global_search.strip():

    phrase = global_search.strip().casefold()

    matching_page = next(
        (
            page
            for page in pages
            if phrase == page.casefold()
            or phrase in page.casefold()
            or page.casefold() in phrase
        ),
        None,
    )

    if matching_page:

        st.session_state["pending_route"] = matching_page

    else:

        st.session_state["pending_question"] = global_search.strip()
        st.session_state["pending_route"] = "AI Assistant"

    st.rerun()

# SIDEBAR NAVIGATION
# ==================================================

with st.sidebar:

    # BRAND
    st.markdown(
        brand_markup(),
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="dw-brand-tagline">'
        'Your Intelligent Data Analysis Assistant'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="sidebar-section-heading">WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    # NAVIGATION
    active_page = st.radio(
        "Navigation",
        pages,
        key="page",
        format_func=lambda item: (
            "%s   %s" % (nav_symbols[item], item)
        ),
        label_visibility="collapsed",
    )

    st.divider()

    # DATA SOURCE STATUS
    st.markdown(
        '<div class="sidebar-section-heading">DATA SOURCE</div>',
        unsafe_allow_html=True,
    )

    try:

        table_count = len(data.read_database_tables())

        st.markdown(
            '<span class="status-pill">● Connected</span><br>'
            '<span class="muted-copy">'
            'Chinook SQLite · %d tables'
            '</span>'
            % table_count,
            unsafe_allow_html=True,
        )

    except (ValueError, RuntimeError) as error:

        st.error(
            "Database unavailable: %s" % error
        )

    st.divider()

    st.caption("Gemini · SQLGlot · SQLite")


# ==================================================
# PAGE RENDERING
# ==================================================

page_renderers = {
    "Dashboard": dashboard.render,
    "AI Assistant": assistant.render,
    "Query History": history.render,
    "Data Explorer": explorer.render,
    "Analytics": analytics.render,
    "SQL Workspace": sql_workspace.render,
    "Saved Queries": saved_queries.render,
    "Settings": settings.render,
    "Help & Support": help_page.render,
}

renderer = page_renderers.get(
    active_page,
    dashboard.render,
)

renderer()


# ==================================================
# FOOTER
# ==================================================

st.markdown(
    """
    <div class="app-footer">
        DATAWISE AI
        <span>·</span>
        Your Intelligent Data Analysis Assistant
    </div>
    """,
    unsafe_allow_html=True,
)