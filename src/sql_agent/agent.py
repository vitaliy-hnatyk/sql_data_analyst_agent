from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .database import connect_readonly, execute_select, get_schema
from .llm import LLMClient
from .security import add_limit_if_missing, explain_query, validate_readonly_sql


@dataclass(frozen=True)
class AnalystAnswer:
    question: str
    sql: str
    explanation: str
    columns: list[str]
    rows: list[dict[str, Any]]
    summary: str


class SQLDataAnalystAgent:
    """Natural-language-to-SQL agent for SQLite databases."""

    def __init__(self, database_path, llm: LLMClient, max_rows: int = 50) -> None:
        self.database_path = database_path
        self.llm = llm
        self.max_rows = max_rows

    def ask(self, question: str) -> AnalystAnswer:
        with connect_readonly(self.database_path) as conn:
            schema = get_schema(conn)
            plan = self.llm.create_sql_plan(question, schema, self.max_rows)
            safe_sql = validate_readonly_sql(plan.sql)
            safe_sql = add_limit_if_missing(safe_sql, self.max_rows)
            explain_query(conn, safe_sql)
            columns, rows = execute_select(conn, safe_sql)

        summary = self.llm.summarize_result(
            question=question,
            sql=safe_sql,
            columns=columns,
            rows=rows,
        )

        return AnalystAnswer(
            question=question,
            sql=safe_sql,
            explanation=plan.explanation,
            columns=columns,
            rows=rows,
            summary=summary,
        )
