import sqlite3
import os
from datetime import datetime

# Application database location
DB_PATH = os.path.join("data", "app_data.sqlite")


# --------------------------------------------------
# 1. DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    os.makedirs("data", exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# --------------------------------------------------
# 2. INITIALIZE DATABASE
# --------------------------------------------------

def init_db():

    con = get_connection()
    cur = con.cursor()

    # Conversations table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # Messages table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
        )
    """)

    # Query history table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS query_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER,
            question TEXT NOT NULL,
            sql_query TEXT,
            execution_status TEXT NOT NULL,
            execution_time REAL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE SET NULL
        )
    """)

    # Saved queries table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS saved_queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            sql_query TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Application settings table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS app_settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT
        )
    """)

    con.commit()
    con.close()


# --------------------------------------------------
# 3. CREATE CONVERSATION
# --------------------------------------------------

def create_conversation(title):

    con = get_connection()
    cur = con.cursor()

    now = datetime.now().isoformat()

    cur.execute("""
        INSERT INTO conversations (
            title,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?)
    """, (title, now, now))

    conversation_id = cur.lastrowid

    con.commit()
    con.close()

    return conversation_id


# --------------------------------------------------
# 4. SAVE MESSAGE
# --------------------------------------------------

def save_message(conversation_id, role, content):

    con = get_connection()
    cur = con.cursor()

    now = datetime.now().isoformat()

    cur.execute("""
        INSERT INTO messages (
            conversation_id,
            role,
            content,
            created_at
        )
        VALUES (?, ?, ?, ?)
    """, (conversation_id, role, content, now))

    cur.execute("""
        UPDATE conversations
        SET updated_at = ?
        WHERE id = ?
    """, (now, conversation_id))

    con.commit()
    con.close()


# --------------------------------------------------
# 5. GET CONVERSATIONS
# --------------------------------------------------

def get_conversations():

    con = get_connection()

    rows = con.execute("""
        SELECT *
        FROM conversations
        ORDER BY updated_at DESC
    """).fetchall()

    con.close()

    return [dict(row) for row in rows]


# --------------------------------------------------
# 6. GET CONVERSATION MESSAGES
# --------------------------------------------------

def get_messages(conversation_id):

    con = get_connection()

    rows = con.execute("""
        SELECT *
        FROM messages
        WHERE conversation_id = ?
        ORDER BY created_at ASC, id ASC
    """, (conversation_id,)).fetchall()

    con.close()

    return [dict(row) for row in rows]


# --------------------------------------------------
# 7. DELETE CONVERSATION
# --------------------------------------------------

def delete_conversation(conversation_id):

    con = get_connection()
    con.execute("PRAGMA foreign_keys = ON")

    con.execute("""
        DELETE FROM conversations
        WHERE id = ?
    """, (conversation_id,))

    con.commit()
    con.close()


# --------------------------------------------------
# 8. SAVE QUERY HISTORY
# --------------------------------------------------

def save_query(
    conversation_id,
    question,
    sql_query,
    status,
    execution_time
):

    con = get_connection()

    con.execute("""
        INSERT INTO query_history (
            conversation_id,
            question,
            sql_query,
            execution_status,
            execution_time,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        conversation_id,
        question,
        sql_query,
        status,
        execution_time,
        datetime.now().isoformat()
    ))

    con.commit()
    con.close()


# --------------------------------------------------
# 9. GET QUERY HISTORY
# --------------------------------------------------

def get_query_history():

    con = get_connection()

    rows = con.execute("""
        SELECT *
        FROM query_history
        ORDER BY created_at DESC
    """).fetchall()

    con.close()

    return [dict(row) for row in rows]


# --------------------------------------------------
# 10. SAVE A QUERY
# --------------------------------------------------

def add_saved_query(name, description, sql_query):

    con = get_connection()

    con.execute("""
        INSERT INTO saved_queries (
            name,
            description,
            sql_query,
            created_at
        )
        VALUES (?, ?, ?, ?)
    """, (
        name,
        description,
        sql_query,
        datetime.now().isoformat()
    ))

    con.commit()
    con.close()


# --------------------------------------------------
# 11. GET SAVED QUERIES
# --------------------------------------------------

def get_saved_queries():

    con = get_connection()

    rows = con.execute("""
        SELECT *
        FROM saved_queries
        ORDER BY created_at DESC
    """).fetchall()

    con.close()

    return [dict(row) for row in rows]


# --------------------------------------------------
# 12. DELETE SAVED QUERY
# --------------------------------------------------

def delete_saved_query(query_id):

    con = get_connection()

    con.execute("""
        DELETE FROM saved_queries
        WHERE id = ?
    """, (query_id,))

    con.commit()
    con.close()


# --------------------------------------------------
# 13. APPLICATION SETTINGS
# --------------------------------------------------

def set_setting(key, value):

    con = get_connection()

    con.execute("""
        INSERT INTO app_settings (
            setting_key,
            setting_value
        )
        VALUES (?, ?)
        ON CONFLICT(setting_key)
        DO UPDATE SET setting_value = excluded.setting_value
    """, (key, str(value)))

    con.commit()
    con.close()


def get_setting(key, default=None):

    con = get_connection()

    row = con.execute("""
        SELECT setting_value
        FROM app_settings
        WHERE setting_key = ?
    """, (key,)).fetchone()

    con.close()

    return row["setting_value"] if row else default


# --------------------------------------------------
# 14. DASHBOARD STATISTICS
# --------------------------------------------------

def get_dashboard_stats():

    con = get_connection()

    total = con.execute("""
        SELECT COUNT(*) FROM query_history
    """).fetchone()[0]

    successful = con.execute("""
        SELECT COUNT(*)
        FROM query_history
        WHERE execution_status = 'success'
    """).fetchone()[0]

    failed = con.execute("""
        SELECT COUNT(*)
        FROM query_history
        WHERE execution_status = 'failed'
    """).fetchone()[0]

    average_time = con.execute("""
        SELECT AVG(execution_time)
        FROM query_history
        WHERE execution_status = 'success'
    """).fetchone()[0]

    con.close()

    success_rate = (
        successful / total * 100
        if total > 0 else 0
    )

    return {
        "total_queries": total,
        "successful_queries": successful,
        "failed_queries": failed,
        "success_rate": round(success_rate, 2),
        "average_execution_time": round(average_time or 0, 3)
    }