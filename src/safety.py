import sqlite3
import sqlglot

from sqlglot import exp
from src.schema import DB_PATH


# SQL operations that we don't allow
BLOCKED = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Create,
    exp.Alter,
    exp.Command
)


def validate(sql, max_rows=100):

    """
    Checks whether SQL is safe.

    Returns:
    (True, safe_sql) if valid
    (False, reason) if invalid
    """

    try:

        statements = sqlglot.parse(sql, read="sqlite")

    except Exception as e:

        return False, "Could not parse SQL: %s" % e

    # Only one SQL statement is allowed
    if len(statements) != 1 or statements[0] is None:

        return False, "Exactly one statement is allowed"

    tree = statements[0]

    # Only SELECT is allowed
    if not isinstance(tree, exp.Select):

        return False, "Only SELECT queries are allowed"

    # Check for forbidden operations
    if tree.find(*BLOCKED):

        return False, "Query contains a forbidden operation"

    # Automatically add LIMIT
    if not tree.args.get("limit"):

        tree = tree.limit(max_rows)

    return True, tree.sql(dialect="sqlite")


def run_sql(sql):

    """
    Executes SQL using a read-only connection.
    """

    con = sqlite3.connect(
        "file:%s?mode=ro" % DB_PATH,
        uri=True
    )

    try:

        cur = con.execute(sql)

        cols = [d[0] for d in cur.description]

        return {
            "ok": True,
            "columns": cols,
            "rows": cur.fetchall()
        }

    except Exception as e:

        return {
            "ok": False,
            "error": str(e)
        }

    finally:

        con.close()