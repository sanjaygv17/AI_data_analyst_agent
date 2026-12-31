import streamlit as st


_DARK_CSS = """
<style>
    :root {
        color-scheme: dark;
        --canvas: #090d18;
        --panel: #111827;
        --panel-raised: #171f33;
        --line: rgba(148, 163, 184, 0.16);
        --ink: #edf2ff;
        --muted: #9aa8c2;
        --purple: #a78bfa;
        --blue: #70a5ff;
    }

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        color: var(--ink);
        background:
            radial-gradient(ellipse at 68% -12%, rgba(86, 66, 173, 0.28), transparent 42%),
            radial-gradient(ellipse at 0% 32%, rgba(31, 83, 163, 0.2), transparent 40%),
            linear-gradient(145deg, #090d18 0%, #0c1222 56%, #0a1020 100%);
        font-family: Inter, "Segoe UI", Arial, sans-serif;
    }

    header[data-testid="stHeader"] { background: transparent; }
    .block-container { max-width: 1440px; padding: 1.1rem 2rem 3rem; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101626 0%, #0c1220 100%);
        border-right: 1px solid rgba(148, 163, 184, 0.14);
        box-shadow: 14px 0 42px rgba(2, 6, 16, 0.24);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: var(--muted);
    }
    [data-testid="stSidebar"] hr { border-color: var(--line); }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 0.38rem 0.52rem; border-radius: 0.62rem; transition: background 130ms ease;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(139, 116, 225, 0.12);
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label p {
        color: #b9c4d8; font-size: 0.87rem;
    }

    .dw-brand { display: flex; align-items: center; gap: 0.7rem; margin: 0.3rem 0 0; }
    .dw-brand-mark {
        display: grid; width: 2.45rem; height: 2.45rem; place-items: center;
        border: 1px solid rgba(168, 139, 250, 0.48); border-radius: 0.8rem;
        background: linear-gradient(145deg, rgba(124, 92, 238, 0.34), rgba(54, 105, 220, 0.2));
        box-shadow: 0 0 26px rgba(123, 92, 238, 0.28);
    }
    .dw-brand-mark svg { width: 1.45rem; height: 1.45rem; }
    .dw-brand-name { color: #f4f6ff; font-size: 1.12rem; font-weight: 720; letter-spacing: 0.025em; }
    .dw-brand-name span { color: #b6a2ff; }
    .dw-brand-tagline { margin: 0.28rem 0 1.25rem; color: #8f9db5; font-size: 0.75rem; }

    .topbar {
        display: flex; align-items: center; min-height: 3.2rem;
        padding: 0.2rem 0 0.85rem; border-bottom: 1px solid var(--line);
    }
    .topbar-brand { color: #f4f6ff; font-size: 0.92rem; font-weight: 700; }
    .topbar-brand span { color: #b6a2ff; }
    .local-profile { display: flex; align-items: center; gap: 0.45rem; color: #b5c0d3; font-size: 0.76rem; white-space: nowrap; padding-top: 0.45rem; }
    .profile-avatar {
        display: inline-grid; width: 1.65rem; height: 1.65rem; place-items: center;
        border: 1px solid rgba(168, 139, 250, 0.42); border-radius: 50%;
        background: linear-gradient(140deg, #6d4ad3, #396fcb); color: #fff; font-weight: 700;
    }

    .page-hero {
        position: relative; overflow: hidden; margin: 1.35rem 0 1.25rem;
        padding: 1.55rem 1.7rem; border: 1px solid rgba(151, 139, 255, 0.22);
        border-radius: 1.15rem;
        background:
            radial-gradient(ellipse at 92% 10%, rgba(111, 81, 209, 0.26), transparent 42%),
            linear-gradient(110deg, rgba(24, 34, 57, 0.96), rgba(17, 24, 41, 0.96));
        box-shadow: 0 18px 48px rgba(3, 7, 18, 0.24);
    }
    .page-kicker { color: #aa96ff; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; }
    .page-title { margin: 0.35rem 0 0.35rem; color: #f3f5ff; font-size: 1.8rem; font-weight: 680; letter-spacing: -0.035em; line-height: 1.2; }
    .page-subtitle { margin: 0; color: #a9b5ca; font-size: 0.92rem; line-height: 1.55; }
    .section-heading { margin: 1.15rem 0 0.8rem; color: #e8edfb; font-size: 1.02rem; font-weight: 650; letter-spacing: -0.01em; }
    .muted-copy { color: var(--muted); font-size: 0.85rem; }
    .status-pill {
        display: inline-block; padding: 0.28rem 0.62rem; border: 1px solid rgba(89, 205, 157, 0.28);
        border-radius: 999px; background: rgba(57, 181, 133, 0.12); color: #7ee0b6;
        font-size: 0.72rem; font-weight: 650;
    }
    .empty-state {
        padding: 1.2rem; border: 1px dashed rgba(148, 163, 184, 0.28);
        border-radius: 0.9rem; background: rgba(17, 24, 39, 0.58); color: var(--muted);
    }

    [data-testid="stMetric"] {
        min-height: 7.8rem; padding: 1.05rem 1.1rem;
        border: 1px solid rgba(142, 155, 184, 0.19); border-radius: 1rem;
        background:
            radial-gradient(ellipse at 100% 0%, rgba(112, 88, 206, 0.19), transparent 55%),
            linear-gradient(145deg, rgba(26, 34, 55, 0.95), rgba(17, 24, 40, 0.96));
        box-shadow: 0 12px 30px rgba(2, 6, 18, 0.2);
        transition: transform 160ms ease, border-color 160ms ease, box-shadow 160ms ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px); border-color: rgba(168, 139, 250, 0.42);
        box-shadow: 0 16px 36px rgba(49, 37, 106, 0.24);
    }
    [data-testid="stMetricLabel"] { color: #aab6cb !important; font-size: 0.79rem !important; }
    [data-testid="stMetricValue"] { color: #f5f6ff !important; font-weight: 680; }
    [data-testid="stMetricDelta"] { font-size: 0.75rem !important; }

    [data-testid="stDataFrame"], [data-testid="stTable"] {
        overflow: hidden; border: 1px solid var(--line); border-radius: 0.85rem;
        background: rgba(17, 24, 39, 0.82);
    }
    [data-testid="stExpander"] {
        overflow: hidden; border: 1px solid var(--line); border-radius: 0.85rem;
        background: rgba(17, 24, 39, 0.72);
    }
    [data-testid="stExpander"] summary { color: #e7ecfa; font-weight: 600; }
    [data-testid="stAlert"] { border-radius: 0.82rem; }
    [data-testid="stChatMessage"] {
        border: 1px solid rgba(143, 156, 185, 0.18); border-radius: 1rem;
        background: linear-gradient(145deg, rgba(25, 34, 55, 0.96), rgba(15, 22, 38, 0.96));
        box-shadow: 0 14px 32px rgba(2, 6, 18, 0.2); padding: 1rem 1.2rem;
    }
    [data-testid="stChatInput"] {
        border: 1px solid rgba(139, 151, 181, 0.34); border-radius: 0.9rem;
        background: rgba(15, 22, 38, 0.96); box-shadow: 0 0 28px rgba(92, 74, 174, 0.12);
    }
    [data-testid="stChatInput"]:focus-within { border-color: #9f89ff; box-shadow: 0 0 0 1px #8d78e4, 0 0 30px rgba(124, 92, 238, 0.18); }
    [data-testid="stChatInput"] textarea, .stTextInput input, .stTextArea textarea {
        color: #eef2ff !important; background: rgba(15, 22, 38, 0.72) !important;
    }
    .stTextArea textarea { font-family: Consolas, "Courier New", monospace !important; }
    .stTextInput input, .stTextArea textarea, [data-baseweb="select"] > div {
        border-color: rgba(139, 151, 181, 0.28) !important; border-radius: 0.7rem !important;
    }
    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        min-height: 2.35rem; border: 1px solid rgba(149, 160, 190, 0.26);
        border-radius: 0.7rem; color: #e9edfb; background: linear-gradient(135deg, #202b43, #182238);
        font-weight: 580; transition: all 150ms ease;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        border-color: rgba(173, 151, 255, 0.62); color: #fff;
        background: linear-gradient(135deg, #342c5e, #22365d); transform: translateY(-1px);
    }
    .stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primary"] {
        border-color: rgba(184, 153, 255, 0.72); color: white;
        background: linear-gradient(115deg, #6d4ad3, #396fcb);
        box-shadow: 0 6px 22px rgba(105, 72, 207, 0.26);
    }
    [data-testid="stCode"], [data-testid="stCodeBlock"] {
        overflow: hidden; border: 1px solid rgba(131, 146, 177, 0.2); border-radius: 0.8rem;
        background: #0a1020;
    }
    [data-testid="stPlotlyChart"] { padding: 0.2rem; }
    hr { border-color: var(--line); }
    label, [data-testid="stMarkdownContainer"] p { color: #d7deee; }

    @media (max-width: 900px) {
        .block-container { padding: 0.8rem 1rem 2rem; }
        .page-hero { padding: 1.2rem; }
    }
</style>
"""

_LIGHT_CSS = """
<style>
    :root {
        color-scheme: light;
        --canvas: #f3f5fb;
        --panel: #ffffff;
        --panel-raised: #f7f8fd;
        --line: rgba(44, 58, 88, 0.15);
        --ink: #182238;
        --muted: #61708a;
        --purple: #7657ce;
        --blue: #396fcb;
    }
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        color: var(--ink);
        background: radial-gradient(ellipse at 75% 0%, rgba(144, 120, 231, 0.17), transparent 40%),
                    linear-gradient(145deg, #f3f5fb, #e9eef8);
    }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #ffffff, #f4f6fc); }
    .dw-brand-name, .topbar-brand, .page-title, .section-heading,
    [data-testid="stMetricValue"], [data-testid="stExpander"] summary { color: #182238 !important; }
    .local-profile { color: #53617b; }
    .dw-brand-tagline, .page-subtitle, .muted-copy, [data-testid="stSidebar"] p { color: #61708a !important; }
    .page-hero {
        border-color: rgba(118, 87, 206, 0.2);
        background: radial-gradient(ellipse at 92% 10%, rgba(127, 105, 216, 0.12), transparent 42%),
                    linear-gradient(110deg, #ffffff, #f3f5fc);
        box-shadow: 0 16px 42px rgba(34, 48, 78, 0.08);
    }
    [data-testid="stMetric"] {
        border-color: rgba(44, 58, 88, 0.12);
        background: radial-gradient(ellipse at 100% 0%, rgba(118, 87, 206, 0.1), transparent 55%), #fff;
        box-shadow: 0 10px 28px rgba(34, 48, 78, 0.07);
    }
    [data-testid="stMetricLabel"], [data-testid="stMarkdownContainer"] p,
    label, [data-testid="stChatMessage"] p { color: #35435d !important; }
    [data-testid="stDataFrame"], [data-testid="stExpander"], [data-testid="stChatMessage"] {
        background: #fff; border-color: rgba(44, 58, 88, 0.14);
    }
    [data-testid="stChatInput"], .stTextInput input, .stTextArea textarea {
        color: #182238 !important; background: #fff !important;
    }
    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        color: #24314a; background: linear-gradient(135deg, #fff, #f0f3fb);
    }
    hr { border-color: rgba(44, 58, 88, 0.14); }
</style>
"""


def apply_theme(light_mode=False):
    st.markdown(_DARK_CSS, unsafe_allow_html=True)
    if light_mode:
        st.markdown(_LIGHT_CSS, unsafe_allow_html=True)
