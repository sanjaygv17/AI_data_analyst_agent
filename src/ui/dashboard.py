from collections import Counter
from datetime import datetime, timedelta

import pandas as pd
import plotly.express as px
import sqlglot
from sqlglot import exp
import streamlit as st

from src.ui import data, store
from src.ui.components import (
    dataframe_or_empty,
    metric_row,
    page_header,
    section_heading,
    style_chart,
)


def _query_table_usage(runs):
    counts = Counter()
    for item in runs:
        if not item["sql"]:
            continue
        try:
            parsed = sqlglot.parse_one(item["sql"], read="sqlite")
        except sqlglot.errors.ParseError:
            continue
        counts.update(table.name for table in parsed.find_all(exp.Table))
    return pd.DataFrame(counts.most_common(8), columns=["Table", "Queries"])


def _query_trend(runs):
    dated = []
    for item in runs:
        if not item["created_at"]:
            continue
        created = datetime.fromisoformat(item["created_at"])
        dated.append({
            "Date": created.date(),
            "Status": "Successful" if item["status"] == "success" else "Other",
        })
    if not dated:
        return pd.DataFrame(columns=["Date", "Queries"])

    frame = pd.DataFrame(dated)
    frame = frame[frame["Date"] >= (datetime.now().date() - timedelta(days=29))]
    if frame.empty:
        return pd.DataFrame(columns=["Date", "Queries"])
    return frame.groupby("Date", as_index=False).size().rename(columns={"size": "Queries"})


def render():
    page_header(
        "Welcome back! Your data is ready for insights.",
        "Explore the Chinook database and review your real query activity.",
        "ANALYTICS OVERVIEW",
    )

    runs = store.get_runs(limit=1000)
    total_queries = len(runs)
    successful = sum(item["status"] == "success" for item in runs)
    failed = sum(item["status"] == "failed" for item in runs)
    timings = [
        item["execution_ms"]
        for item in runs
        if item["status"] == "success" and item["execution_ms"] is not None
    ]
    avg_time = sum(timings) / len(timings) if timings else None
    success_rate = (successful / total_queries * 100) if total_queries else 0
    week_ago = datetime.now().date() - timedelta(days=7)
    this_week = sum(
        datetime.fromisoformat(item["created_at"]).date() >= week_ago
        for item in runs
    )

    metric_row([
        {
            "label": "Total Queries",
            "value": f"{total_queries:,}",
            "delta": f"{this_week} in the last 7 days",
            "help": "Queries saved in this local DataWise workspace.",
        },
        {
            "label": "Successful Queries",
            "value": f"{successful:,}",
            "delta": f"{failed} unsuccessful",
            "delta_color": "inverse",
            "help": "Successful SELECT queries from saved workspace activity.",
        },
        {
            "label": "Avg. SQL Execution",
            "value": f"{avg_time:.0f} ms" if avg_time is not None else "—",
            "delta": "Measured by the Text-to-SQL agent",
            "help": "Database execution time only; model response time is excluded.",
        },
        {
            "label": "Success Rate",
            "value": f"{success_rate:.1f}%" if total_queries else "—",
            "delta": f"{successful} of {total_queries}" if total_queries else "Run your first query",
            "help": "Calculated from locally saved query history.",
        },
    ])
    st.caption(
        "Query KPIs use locally saved DataWise activity. Database counts and charts use live Chinook SQLite data."
    )

    section_heading("Recent Queries", "Actual queries submitted in this workspace.")
    left, right = st.columns([1.5, 1])
    with left:
        recent = runs[:6]
        recent_frame = pd.DataFrame([
            {
                "Question": item["question"],
                "Status": item["status"].title(),
                "Execution": (
                    f'{item["execution_ms"]:.0f} ms'
                    if item["execution_ms"] is not None else "—"
                ),
                "When": datetime.fromisoformat(item["created_at"]).astimezone().strftime("%b %d, %H:%M"),
            }
            for item in recent
        ])
        dataframe_or_empty(recent_frame, "Your recent questions will appear here.")

    with right:
        section_heading("Query Execution Trends", "Recent saved query activity.")
        trend = _query_trend(runs)
        if trend.empty:
            st.markdown(
                '<div class="empty-state">Trend charts appear after you run queries.</div>',
                unsafe_allow_html=True,
            )
        else:
            figure = px.line(
                trend,
                x="Date",
                y="Queries",
                markers=True,
                title="Queries by day",
            )
            figure.update_traces(line_color="#a78bfa", marker_color="#76aaff")
            st.plotly_chart(style_chart(figure, 285), width="stretch")

    section_heading("Database Overview", "Live row counts from the read-only Chinook database.")
    overview = data.read_table_overview()
    db_left, db_right = st.columns([1.35, 1])
    with db_left:
        metric_row([
            {"label": "Database Tables", "value": str(len(overview))},
            {
                "label": "Total Records",
                "value": f'{int(overview["Rows"].sum()):,}',
            },
            {"label": "Source", "value": "Chinook SQLite"},
        ])
        st.dataframe(overview, width="stretch", hide_index=True)
    with db_right:
        figure = px.bar(
            overview.sort_values("Rows", ascending=True),
            x="Rows",
            y="Table",
            orientation="h",
            title="Records by table",
            color="Rows",
            color_continuous_scale=["#385f9b", "#8d6fe0"],
        )
        figure.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_chart(figure, 390), width="stretch")

    tables_left, tables_right = st.columns([1, 1])
    with tables_left:
        section_heading("Frequently Used Tables", "Based on saved SQL query text.")
        usage = _query_table_usage(runs)
        dataframe_or_empty(usage, "No query table usage yet. Ask the assistant a question to get started.")

    with tables_right:
        section_heading("Recent Activity", "Latest completed or attempted operations.")
        if not runs:
            st.markdown(
                '<div class="empty-state">No activity yet. Start by asking a question in AI Assistant.</div>',
                unsafe_allow_html=True,
            )
        else:
            for item in runs[:4]:
                status = "Completed" if item["status"] == "success" else item["status"].title()
                st.markdown(
                    '<div class="empty-state"><strong>%s</strong> &nbsp; %s<br>'
                    '<span class="muted-copy">%s</span></div>'
                    % (
                        status,
                        item["question"][:110],
                        datetime.fromisoformat(item["created_at"]).astimezone().strftime("%b %d, %Y · %H:%M"),
                    ),
                    unsafe_allow_html=True,
                )
                st.write("")

    latest_insight = next(
        (item["explanation"] for item in runs if item["explanation"]),
        None,
    )
    section_heading("AI-Generated Insight", "From your most recent successful AI analysis.")
    if latest_insight:
        st.info(latest_insight)
    else:
        st.markdown(
            '<div class="empty-state">Your first AI explanation will appear here after you ask a database question.</div>',
            unsafe_allow_html=True,
        )
