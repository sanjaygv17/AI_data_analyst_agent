import sqlite3

DB_PATH = "data/Chinook_Sqlite.sqlite"


def get_full_schema():

    con = sqlite3.connect(DB_PATH)

    rows = con.execute(
        """
        SELECT sql
        FROM sqlite_master
        WHERE type = 'table'
        AND sql IS NOT NULL
        """
    ).fetchall()

    con.close()

    return "\n\n".join(row[0] for row in rows)

if __name__ == "__main__":
    schema = get_full_schema()
    print(schema)