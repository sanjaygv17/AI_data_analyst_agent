import pandas as pd
import streamlit as st


def brand_markup():
    return """
    <div class="dw-brand">
        <div class="dw-brand-mark">
            <svg viewBox="0 0 32 32" fill="none" aria-hidden="true">
                <path d="M5 24V17M12 24V11M19 24V7M26 24V13" stroke="#EDE9FE"
                      stroke-width="3.2" stroke-linecap="round"/>
                <path d="M4 27H28" stroke="#8CB4FF" stroke-width="2"
                      stroke-linecap="round"/>
                <circle cx="23.5" cy="7" r="2.4" fill="#B7A2FF"/>
            </svg>
        </div>
        <div class="dw-brand-name">DATAWISE <span>AI</span></div>
    </div>
    """


def page_header(title, subtitle, kicker="DATAWISE AI"):
    st.markdown(
        """
        <section class="page-hero">
            <div class="page-kicker">%s</div>
            <h1 class="page-title">%s</h1>
            <p class="page-subtitle">%s</p>
        </section>
        """ % (kicker, title, subtitle),
        unsafe_allow_html=True,
    )


def section_heading(title, detail=None):
    st.markdown('<div class="section-heading">%s</div>' % title, unsafe_allow_html=True)
    if detail:
        st.caption(detail)


def empty_state(message):
    st.markdown(
        '<div class="empty-state">%s</div>' % message,
        unsafe_allow_html=True,
    )


def csv_bytes(frame):
    return frame.to_csv(index=False).encode("utf-8-sig")


def style_chart(figure, height=330):
    figure.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#dce5f6", "family": "Inter, Segoe UI, sans-serif"},
        title={"font": {"size": 15, "color": "#eef2ff"}},
        margin={"l": 18, "r": 18, "t": 48, "b": 22},
        height=height,
        legend={"font": {"color": "#bdc8db"}},
        xaxis={"gridcolor": "rgba(151, 164, 192, 0.12)", "zerolinecolor": "rgba(151, 164, 192, 0.16)"},
        yaxis={"gridcolor": "rgba(151, 164, 192, 0.12)", "zerolinecolor": "rgba(151, 164, 192, 0.16)"},
    )
    return figure


def show_data_download(frame, label, file_name, key):
    st.download_button(
        label=label,
        data=csv_bytes(frame),
        file_name=file_name,
        mime="text/csv",
        key=key,
    )


def metric_row(items):
    columns = st.columns(len(items))
    for column, item in zip(columns, items):
        with column:
            st.metric(
                item["label"],
                item["value"],
                delta=item.get("delta"),
                delta_color=item.get("delta_color", "off"),
                help=item.get("help"),
            )


def dataframe_or_empty(frame, message="No records to display yet."):
    if frame is None or frame.empty:
        empty_state(message)
        return False
    st.dataframe(frame, width="stretch", hide_index=True)
    return True
