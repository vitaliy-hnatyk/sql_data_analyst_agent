from __future__ import annotations

import re
import sqlite3


BLOCKED_KEYWORDS = {
    "ALTER",
    "ATTACH",
    "CREATE",
    "DELETE",
    "DETACH",
    "DROP",
    "INSERT",
    "PRAGMA",
    "REINDEX",
    "REPLACE",
    "UPDATE",
    "VACUUM",
}


class UnsafeSQLError(ValueError):
    """Raised when a query is not safe for the analyst agent to run."""


def clean_sql(sql: str) -> str:
    """Normalize SQL returned by the model."""

    sql = sql.strip()

    if sql.startswith("```"):
        sql = re.sub(r"^```(?:sql)?", "", sql, flags=re.IGNORECASE).strip()
        sql = re.sub(r"```$", "", sql).strip()

    return sql.rstrip("; ").strip()


def validate_readonly_sql(sql: str) -> str:
    """Allow only one SELECT/WITH statement and block write/admin keywords."""

    sql = clean_sql(sql)

    if not sql:
        raise UnsafeSQLError("SQL is empty.")

    if ";" in sql:
        raise UnsafeSQLError("Only one SQL statement is allowed.")

    if "--" in sql or "/*" in sql or "*/" in sql:
        raise UnsafeSQLError("SQL comments are not allowed.")

    first_word_match = re.match(r"^\s*([A-Za-z]+)", sql)
    first_word = first_word_match.group(1).upper() if first_word_match else ""
    if first_word not in {"SELECT", "WITH"}:
        raise UnsafeSQLError("Only SELECT or WITH queries are allowed.")

    tokens = set(re.findall(r"\b[A-Za-z_]+\b", sql.upper()))
    blocked = sorted(tokens.intersection(BLOCKED_KEYWORDS))
    if blocked:
        raise UnsafeSQLError(f"Blocked SQL keyword(s): {', '.join(blocked)}")

    return sql


def add_limit_if_missing(sql: str, max_rows: int) -> str:
    """Wrap a query with a LIMIT if the model did not include one."""

    if re.search(r"\bLIMIT\s+\d+\b", sql, flags=re.IGNORECASE):
        return sql

    return f"SELECT * FROM ({sql}) AS agent_result LIMIT {int(max_rows)}"


def explain_query(conn: sqlite3.Connection, sql: str) -> None:
    """Ask SQLite to parse the query before execution."""

    conn.execute(f"EXPLAIN QUERY PLAN {sql}").fetchall()
