import json
import sqlite3
from pathlib import Path

import pandas as pd

from src.safety import run_sql, validate
from src.schema import DB_PATH


def read_query(sql):
    """Run a SELECT through the application's SQLGlot and read-only guards."""
    is_safe, result = validate(sql)
    if not is_safe:
        raise ValueError(result)

    output = run_sql(result)
    if not output["ok"]:
        raise RuntimeError(output["error"])

    return pd.DataFrame(output["rows"], columns=output["columns"])


def read_database_tables():
    rows = read_query(
        "SELECT name FROM sqlite_master "
        "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    )
    return rows["name"].tolist()


def read_table_columns(table_name):
    table_names = read_database_tables()
    if table_name not in table_names:
        raise ValueError("The selected table does not exist.")

    database_uri = Path(DB_PATH).resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(database_uri, uri=True)
    try:
        quoted_name = table_name.replace('"', '""')
        rows = connection.execute(
            'PRAGMA table_info("%s")' % quoted_name
        ).fetchall()
    finally:
        connection.close()

    return [
        {
            "name": row[1],
            "type": row[2] or "Not specified",
            "nullable": not bool(row[3]),
            "primary_key": bool(row[5]),
        }
        for row in rows
    ]


def read_table_description(table_name):
    description_path = Path(__file__).resolve().parents[2] / "data" / "table_descriptions.json"
    with description_path.open("r", encoding="utf-8") as file:
        descriptions = json.load(file)
    return descriptions.get(table_name, "No description is available for this table.")


def read_table_data(table_name, limit=10):
    table_names = read_database_tables()
    if table_name not in table_names:
        raise ValueError("The selected table does not exist.")

    quoted_name = table_name.replace('"', '""')
    count = read_query(
        'SELECT COUNT(*) AS row_count FROM "%s"' % quoted_name
    ).iloc[0]["row_count"]
    sample = read_query(
        'SELECT * FROM "%s" LIMIT %d' % (quoted_name, int(limit))
    )
    return int(count), sample


def read_table_overview():
    overview = []
    for table_name in read_database_tables():
        quoted_name = table_name.replace('"', '""')
        count = read_query(
            'SELECT COUNT(*) AS row_count FROM "%s"' % quoted_name
        ).iloc[0]["row_count"]
        overview.append({"Table": table_name, "Rows": count})
    return pd.DataFrame(overview)
