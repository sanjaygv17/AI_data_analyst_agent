from src.safety import validate, run_sql


# TEST 1: SELECT should be allowed
def test_select_allowed():

    sql = "SELECT * FROM Customer"

    ok, result = validate(sql)

    assert ok == True


# TEST 2: DELETE should be blocked
def test_delete_blocked():

    sql = "DELETE FROM Customer"

    ok, result = validate(sql)

    assert ok == False


# TEST 3: DROP should be blocked
def test_drop_blocked():

    sql = "DROP TABLE Customer"

    ok, result = validate(sql)

    assert ok == False


# TEST 4: UPDATE should be blocked
def test_update_blocked():

    sql = "UPDATE Customer SET FirstName = 'Test'"

    ok, result = validate(sql)

    assert ok == False


# TEST 5: Multiple SQL statements should be blocked
def test_multiple_statements_blocked():

    sql = "SELECT * FROM Customer; DROP TABLE Customer"

    ok, result = validate(sql)

    assert ok == False


# TEST 6: Read-only connection should prevent modification
def test_readonly_database():

    sql = "DELETE FROM Customer"

    result = run_sql(sql)

    assert result["ok"] == False