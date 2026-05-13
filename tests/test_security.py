from sql_agent.security import UnsafeSQLError, validate_readonly_sql


def test_select_is_allowed():
    assert validate_readonly_sql("SELECT * FROM orders LIMIT 5") == "SELECT * FROM orders LIMIT 5"


def test_with_is_allowed():
    assert validate_readonly_sql("WITH x AS (SELECT 1 AS n) SELECT n FROM x")


def test_delete_is_blocked():
    try:
        validate_readonly_sql("DELETE FROM orders")
    except UnsafeSQLError:
        return
    raise AssertionError("DELETE should be blocked")


def test_multiple_statements_are_blocked():
    try:
        validate_readonly_sql("SELECT * FROM orders; DROP TABLE orders")
    except UnsafeSQLError:
        return
    raise AssertionError("Multiple statements should be blocked")
