import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path


STORE_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "datawise_history.sqlite3"
)


def _connect():
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(STORE_PATH), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def initialize_store():
    with _connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS query_runs (
                id TEXT PRIMARY KEY,
                conversation_id TEXT,
                question TEXT NOT NULL,
                standalone_question TEXT,
                sql TEXT,
                status TEXT NOT NULL,
                kind TEXT NOT NULL,
                execution_ms REAL,
                columns_json TEXT,
                rows_json TEXT,
                explanation TEXT,
                error_message TEXT,
                saved INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id) ON DELETE CASCADE
            )
            """
        )


def create_conversation(title="New conversation"):
    conversation_id = uuid.uuid4().hex
    timestamp = _now()
    with _connect() as connection:
        connection.execute(
            "INSERT INTO conversations (id, title, created_at, updated_at) "
            "VALUES (?, ?, ?, ?)",
            (conversation_id, title, timestamp, timestamp),
        )
    return conversation_id


def _decode_run(row):
    item = dict(row)
    item["columns"] = json.loads(item.pop("columns_json") or "[]")
    item["rows"] = json.loads(item.pop("rows_json") or "[]")
    item["saved"] = bool(item["saved"])
    return item


def add_run(
    question,
    status,
    kind,
    conversation_id=None,
    standalone_question=None,
    sql=None,
    execution_ms=None,
    columns=None,
    rows=None,
    explanation=None,
    error_message=None,
):
    run_id = uuid.uuid4().hex
    timestamp = _now()
    with _connect() as connection:
        connection.execute(
            """
            INSERT INTO query_runs (
                id, conversation_id, question, standalone_question, sql,
                status, kind, execution_ms, columns_json, rows_json,
                explanation, error_message, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                conversation_id,
                question,
                standalone_question,
                sql,
                status,
                kind,
                execution_ms,
                json.dumps(columns or [], ensure_ascii=True),
                json.dumps(rows or [], ensure_ascii=True, default=str),
                explanation,
                error_message,
                timestamp,
            ),
        )
        if conversation_id:
            connection.execute(
                """
                UPDATE conversations
                SET title = CASE
                        WHEN title = 'New conversation' THEN ?
                        ELSE title
                    END,
                    updated_at = ?
                WHERE id = ?
                """,
                (question[:64], timestamp, conversation_id),
            )
    return run_id


def get_conversations(search=""):
    phrase = search.strip().casefold()
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT c.id, c.title, c.created_at, c.updated_at,
                   COUNT(q.id) AS query_count
            FROM conversations AS c
            LEFT JOIN query_runs AS q ON q.conversation_id = c.id
            WHERE ? = ''
               OR instr(lower(c.title), ?) > 0
               OR EXISTS (
                    SELECT 1 FROM query_runs AS search_run
                    WHERE search_run.conversation_id = c.id
                      AND instr(lower(search_run.question), ?) > 0
               )
            GROUP BY c.id
            ORDER BY c.updated_at DESC
            """,
            (phrase, phrase, phrase),
        ).fetchall()
    return [dict(row) for row in rows]


def get_runs(conversation_id=None, search="", status=None, saved=None, limit=None):
    clauses = []
    values = []
    if conversation_id is not None:
        clauses.append("conversation_id = ?")
        values.append(conversation_id)
    if status:
        clauses.append("status = ?")
        values.append(status)
    if saved is not None:
        clauses.append("saved = ?")
        values.append(int(saved))

    query = "SELECT * FROM query_runs"
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY created_at DESC"
    if limit is not None:
        query += " LIMIT ?"
        values.append(int(limit))

    with _connect() as connection:
        rows = connection.execute(query, values).fetchall()
    runs = [_decode_run(row) for row in rows]

    phrase = search.strip().casefold()
    if phrase:
        runs = [
            item for item in runs
            if phrase in item["question"].casefold()
            or phrase in (item["sql"] or "").casefold()
        ]
    return runs


def set_saved(run_id, saved):
    with _connect() as connection:
        connection.execute(
            "UPDATE query_runs SET saved = ? WHERE id = ?",
            (int(saved), run_id),
        )


def delete_conversation(conversation_id):
    with _connect() as connection:
        connection.execute(
            "DELETE FROM conversations WHERE id = ?",
            (conversation_id,),
        )


def clear_history():
    with _connect() as connection:
        connection.execute("DELETE FROM query_runs")
        connection.execute("DELETE FROM conversations")
