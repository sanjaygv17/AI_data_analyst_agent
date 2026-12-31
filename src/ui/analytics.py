from datetime import date

import plotly.express as px
import streamlit as st

from src.ui import data
from src.ui.components import (
    dataframe_or_empty,
    page_header,
    section_heading,
    style_chart,
)


CHART_TYPES = ["Bar", "Line", "Area", "Donut"]


def _date_range():
    limits = data.read_query(
        "SELECT MIN(date(InvoiceDate)) AS first_date, "
        "MAX(date(InvoiceDate)) AS last_date FROM Invoice"
    ).iloc[0]
    minimum = date.fromisoformat(limits["first_date"])
    maximum = date.fromisoformat(limits["last_date"])

    selection = st.date_input(
        "Invoice date range",
        value=(minimum, maximum),
        min_value=minimum,
        max_value=maximum,
        key="analytics-date-range",
    )
    if isinstance(selection, tuple) and len(selection) == 2:
        start, end = selection
    elif isinstance(selection, tuple) and len(selection) == 1:
        start = end = selection[0]
    else:
        start = end = selection
    return start.isoformat(), end.isoformat()


def _chart(frame, x, y, title, chart_type, color=None):
    if frame.empty:
        st.info("No data is available for this date range.")
        return
    if chart_type == "Donut":
        figure = px.pie(
            frame,
            names=x,
            values=y,
            title=title,
            hole=0.56,
            color_discrete_sequence=["#8b70e8", "#4e8ce8", "#35b6a4", "#e7a65a"],
        )
    elif chart_type == "Line":
        figure = px.line(
            frame,
            x=x,
            y=y,
            title=title,
            markers=True,
            color_discrete_sequence=["#9b83ff"],
        )
    elif chart_type == "Area":
        figure = px.area(
            frame,
            x=x,
            y=y,
            title=title,
            color_discrete_sequence=["#7760d8"],
        )
    else:
        figure = px.bar(
            frame,
            x=x,
            y=y,
            title=title,
            color=color or y,
            color_continuous_scale=["#385f9b", "#9b79ed"],
        )
        if not color:
            figure.update_layout(coloraxis_showscale=False)
    st.plotly_chart(style_chart(figure), width="stretch")


def _currency(value):
    return "${:,.2f}".format(float(value or 0))


def render():
    page_header(
        "Analytics",
        "Explore revenue, customers, markets, genres, and products using live database results.",
        "BUSINESS PERFORMANCE",
    )

    start_date, end_date = _date_range()
    preferred_chart = st.session_state.get("preferred_chart", "Bar")
    chart_type = st.selectbox(
        "Chart style",
        CHART_TYPES,
        index=CHART_TYPES.index(preferred_chart) if preferred_chart in CHART_TYPES else 0,
        key="analytics-chart-type",
    )
    st.caption(
        "All figures below are calculated from the selected Chinook invoice date range."
    )

    where_invoice = (
        "date(InvoiceDate) BETWEEN '%s' AND '%s'" % (start_date, end_date)
    )
    revenue = data.read_query(
        """
        SELECT strftime('%%Y-%%m', InvoiceDate) AS Month,
               ROUND(SUM(Total), 2) AS Revenue
        FROM Invoice
        WHERE %s
        GROUP BY Month
        ORDER BY Month
        """ % where_invoice
    )
    countries = data.read_query(
        """
        SELECT BillingCountry AS Country,
               ROUND(SUM(Total), 2) AS Revenue
        FROM Invoice
        WHERE %s
        GROUP BY BillingCountry
        ORDER BY Revenue DESC, Country
        LIMIT 15
        """ % where_invoice
    )
    customers = data.read_query(
        """
        SELECT c.FirstName || ' ' || c.LastName AS Customer,
               ROUND(SUM(i.Total), 2) AS Revenue
        FROM Customer AS c
        JOIN Invoice AS i ON i.CustomerId = c.CustomerId
        WHERE date(i.InvoiceDate) BETWEEN '%s' AND '%s'
        GROUP BY c.CustomerId, c.FirstName, c.LastName
        ORDER BY Revenue DESC, Customer
        LIMIT 10
        """ % (start_date, end_date)
    )
    countries_customers = data.read_query(
        """
        SELECT Country, COUNT(*) AS Customers
        FROM Customer AS c
        JOIN Invoice AS i ON i.CustomerId = c.CustomerId
        WHERE date(i.InvoiceDate) BETWEEN '%s' AND '%s'
        GROUP BY Country
        ORDER BY Customers DESC, Country
        LIMIT 15
        """ % (start_date, end_date)
    )
    genres = data.read_query(
        """
        SELECT g.Name AS Genre,
               ROUND(SUM(il.UnitPrice * il.Quantity), 2) AS Revenue
        FROM Genre AS g
        JOIN Track AS t ON t.GenreId = g.GenreId
        JOIN InvoiceLine AS il ON il.TrackId = t.TrackId
        JOIN Invoice AS i ON i.InvoiceId = il.InvoiceId
        WHERE date(i.InvoiceDate) BETWEEN '%s' AND '%s'
        GROUP BY g.GenreId, g.Name
        ORDER BY Revenue DESC, Genre
        LIMIT 15
        """ % (start_date, end_date)
    )
    tracks = data.read_query(
        """
        SELECT t.Name AS Track,
               ROUND(SUM(il.UnitPrice * il.Quantity), 2) AS Revenue
        FROM Track AS t
        JOIN InvoiceLine AS il ON il.TrackId = t.TrackId
        JOIN Invoice AS i ON i.InvoiceId = il.InvoiceId
        WHERE date(i.InvoiceDate) BETWEEN '%s' AND '%s'
        GROUP BY t.TrackId, t.Name
        ORDER BY Revenue DESC, Track
        LIMIT 10
        """ % (start_date, end_date)
    )

    total_revenue = float(revenue["Revenue"].sum()) if not revenue.empty else 0
    invoices = data.read_query(
        "SELECT COUNT(*) AS invoice_count FROM Invoice WHERE %s" % where_invoice
    ).iloc[0]["invoice_count"]
    average_invoice = total_revenue / int(invoices) if invoices else 0

    from src.ui.components import metric_row

    metric_row([
        {"label": "Revenue", "value": _currency(total_revenue)},
        {"label": "Invoices", "value": f"{int(invoices):,}"},
        {"label": "Average Invoice", "value": _currency(average_invoice)},
    ])

    revenue_tab, customer_tab, catalog_tab = st.tabs(
        ["Revenue & Markets", "Customer Analysis", "Catalog Performance"]
    )
    with revenue_tab:
        first, second = st.columns(2)
        with first:
            section_heading("Monthly Sales Trends")
            _chart(revenue, "Month", "Revenue", "Revenue by month", chart_type)
            dataframe_or_empty(revenue)
        with second:
            section_heading("Country-wise Performance")
            _chart(countries, "Country", "Revenue", "Revenue by billing country", chart_type)
            dataframe_or_empty(countries)

    with customer_tab:
        first, second = st.columns(2)
        with first:
            section_heading("Top Customers")
            _chart(customers, "Customer", "Revenue", "Top customers by revenue", chart_type)
            dataframe_or_empty(customers)
        with second:
            section_heading("Customers by Country")
            _chart(
                countries_customers,
                "Country",
                "Customers",
                "Customer distribution by country",
                chart_type,
            )
            dataframe_or_empty(countries_customers)

    with catalog_tab:
        first, second = st.columns(2)
        with first:
            section_heading("Genre Revenue")
            _chart(genres, "Genre", "Revenue", "Revenue by genre", chart_type)
            dataframe_or_empty(genres)
        with second:
            section_heading("Top-Performing Tracks")
            _chart(tracks, "Track", "Revenue", "Top tracks by revenue", chart_type)
            dataframe_or_empty(tracks)
