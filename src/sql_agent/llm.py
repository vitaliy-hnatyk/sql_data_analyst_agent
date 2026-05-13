from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from openai import OpenAI


@dataclass(frozen=True)
class SQLPlan:
    sql: str
    explanation: str


class LLMClient:
    """Small wrapper around the OpenAI Responses API."""

    def __init__(self, api_key: str, model: str) -> None:
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def create_sql_plan(self, question: str, schema: str, max_rows: int) -> SQLPlan:
        prompt = f"""
You are a careful SQL data analyst.

Your job:
- Convert the user's question into ONE safe SQLite SELECT query.
- Use only tables and columns from the schema.
- Never write INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, PRAGMA, VACUUM, ATTACH, or DETACH.
- Prefer readable aliases.
- Add LIMIT {max_rows} unless the query is an aggregate that returns a small result.
- Return ONLY valid JSON with exactly these keys: sql, explanation.

Schema:
{schema}

User question:
{question}
""".strip()

        response = self.client.responses.create(
            model=self.model,
            input=prompt,
        )

        payload = _parse_json(response.output_text)
        return SQLPlan(
            sql=str(payload["sql"]),
            explanation=str(payload.get("explanation", "")),
        )

    def summarize_result(
        self,
        question: str,
        sql: str,
        columns: list[str],
        rows: list[dict[str, Any]],
    ) -> str:
        compact_rows = rows[:30]

        prompt = f"""
You are a data analyst explaining SQL results to a business user.

Question:
{question}

SQL:
{sql}

Columns:
{columns}

Rows, limited sample:
{json.dumps(compact_rows, ensure_ascii=False, default=str)}

Write a concise answer in Ukrainian.
Include:
1. Main finding.
2. Important numbers.
3. One practical recommendation if useful.
Do not invent data that is not in the rows.
""".strip()

        response = self.client.responses.create(
            model=self.model,
            input=prompt,
        )

        return response.output_text.strip()


def _parse_json(text: str) -> dict[str, Any]:
    """Parse JSON even if the model accidentally wraps it in code fences."""

    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))
