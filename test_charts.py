from src.charts import make_chart

columns = ["Country", "TotalSales"]

rows = [
    ("India", 500),
    ("USA", 800),
    ("Germany", 400),
    ("France", 600),
    ("Brazil", 300)
]

chart = make_chart(columns, rows)

if chart:
    chart.show()
    print("Chart generated successfully!")
else:
    print("No suitable chart available.")