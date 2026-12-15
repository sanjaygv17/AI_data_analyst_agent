import sqlite3

DB_PATH = "data/Chinook_Sqlite.sqlite"



def validate_sql(query):

    if not query or not query.strip():
        return False, "SQL query cannot be empty"

    query = query.strip()

    # Allow only SELECT queries
    if not query.upper().startswith("SELECT"):
        return False, "Only SELECT queries are allowed"

    # Prevent multiple SQL statements
    if ";" in query.rstrip(";"):
        return False, "Multiple SQL statements are not allowed"

    return True, None


def get_connection():

    
    import sqlite3
from pathlib import Path

DB_PATH = "data/Chinook_Sqlite.sqlite"


def get_connection():
    try:
        db_uri = Path(DB_PATH).resolve().as_uri() + "?mode=ro"

        connection = sqlite3.connect(
            db_uri,
            uri=True
        )

        print("Read-only database connection successful!")

        return connection

    except sqlite3.Error as error:
        print("Database connection failed:", error)
        return None


def execute_query(query):

    # Step 1: Validate SQL
    is_valid, error_message = validate_sql(query)

    if not is_valid:
        return {
            "success": False,
            "error": error_message,
            "data": None
        }

    connection = None

    try:
        connection = get_connection()

        if connection is None:
            return {
                "success": False,
                "error": "Database connection failed",
                "data": None
            }

        cursor = connection.cursor()

        connection.set_authorizer(sql_authorizer)

        cursor.execute(query)

        columns = [col[0] for col in cursor.description]

        results = [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

        return {
            "success": True,
            "error": None,
            "data": results
        }

    except sqlite3.Error as error:
        return {
            "success": False,
            "error": str(error),
            "data": None
        }

    except Exception as error:
        return {
            "success": False,
            "error": f"Unexpected error: {error}",
            "data": None
        }

    finally:
        if connection:
            connection.close()

def sql_authorizer(action, arg1, arg2, db_name, trigger_name):

    allowed_actions = {
        sqlite3.SQLITE_SELECT,
        sqlite3.SQLITE_READ,
        sqlite3.SQLITE_FUNCTION,
        sqlite3.SQLITE_RECURSIVE
    }

    if action in allowed_actions:
        return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY

