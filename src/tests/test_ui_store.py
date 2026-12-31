from src.ui import store


def test_query_history_persists_and_can_be_saved(monkeypatch, tmp_path):
    history_path = tmp_path / "history.sqlite3"
    monkeypatch.setattr(store, "STORE_PATH", history_path)

    store.initialize_store()
    conversation_id = store.create_conversation()
    run_id = store.add_run(
        question="How many customers are there?",
        standalone_question="How many customers are there?",
        status="success",
        kind="assistant",
        conversation_id=conversation_id,
        sql="SELECT COUNT(*) FROM Customer",
        execution_ms=1.5,
        columns=["count"],
        rows=[[59]],
        explanation="There are 59 customers.",
    )

    loaded = store.get_runs(conversation_id=conversation_id)
    assert loaded[0]["id"] == run_id
    assert loaded[0]["rows"] == [[59]]
    assert store.get_conversations("customers")[0]["id"] == conversation_id

    store.set_saved(run_id, True)
    assert store.get_runs(saved=True)[0]["id"] == run_id

    store.delete_conversation(conversation_id)
    assert store.get_runs() == []


def test_clear_history_removes_sql_workspace_runs(monkeypatch, tmp_path):
    monkeypatch.setattr(store, "STORE_PATH", tmp_path / "history.sqlite3")
    store.initialize_store()
    store.add_run(
        question="SQL Workspace query",
        status="success",
        kind="sql",
        sql="SELECT 1",
        columns=["1"],
        rows=[[1]],
    )

    store.clear_history()

    assert store.get_runs() == []
