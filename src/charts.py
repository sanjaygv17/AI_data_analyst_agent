import pandas as pd
import plotly.express as px


def make_chart(columns, rows):

    # Convert SQL results into a DataFrame
    df = pd.DataFrame(rows, columns=columns)

    # Check whether enough data is available
    if len(df) < 2 or df.shape[1] < 2:
        return None

    # Identify numerical columns
    nums = list(df.select_dtypes("number").columns)

    # Identify category columns
    cats = [c for c in df.columns if c not in nums]

    if not nums or not cats:
        return None

    x = cats[0]
    y = nums[0]

    # Check whether the category represents time
    is_time = any(
        word in x.lower()
        for word in ("date", "month", "year", "day")
    )

    # Generate suitable chart
    if is_time:
        fig = px.line(
            df,
            x=x,
            y=y,
            title=f"{y} over {x}"
        )
    else:
        fig = px.bar(
            df,
            x=x,
            y=y,
            title=f"{y} by {x}"
        )

    return fig