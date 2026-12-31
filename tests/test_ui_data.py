import pytest

from src.ui.data import read_query


def test_read_query_uses_real_read_only_database():
    result = read_query("SELECT COUNT(*) AS customer_count FROM Customer")

    assert result.iloc[0]["customer_count"] == 59


def test_read_query_rejects_non_select_sql():
    with pytest.raises(ValueError, match="Only SELECT queries are allowed"):
        read_query("DELETE FROM Customer")
