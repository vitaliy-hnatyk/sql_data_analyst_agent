from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


SYSTEM_TABLE_PREFIXES = ("sqlite_",)


def connect_readonly(database_path: Path) -> sqlite3.Connection:
    """Open a SQLite database in read-only mode."""

    absolute_path = database_path.resolve()
    uri = f"file:{absolute_path}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def connect_writable(database_path: Path) -> sqlite3.Connection:
    """Open a writable SQLite database. Used only by the demo seed script."""

    database_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row
    return conn


def get_schema(conn: sqlite3.Connection) -> str:
    """Return a compact schema description for prompting the model."""

    tables = conn.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
        """
    ).fetchall()

    lines: list[str] = []

    for table_row in tables:
        table_name = table_row["name"]
        if table_name.startswith(SYSTEM_TABLE_PREFIXES):
            continue

        lines.append(f"TABLE {table_name}:")
        columns = conn.execute(f"PRAGMA table_info({quote_identifier(table_name)})").fetchall()
        for column in columns:
            name = column["name"]
            col_type = column["type"] or "UNKNOWN"
            not_null = " NOT NULL" if column["notnull"] else ""
            pk = " PRIMARY KEY" if column["pk"] else ""
            lines.append(f"  - {name}: {col_type}{not_null}{pk}")
        lines.append("")

    return "\n".join(lines).strip()


def quote_identifier(identifier: str) -> str:
    """Safely quote a SQLite identifier."""

    return '"' + identifier.replace('"', '""') + '"'


def execute_select(
    conn: sqlite3.Connection,
    sql: str,
    parameters: tuple[Any, ...] | None = None,
) -> tuple[list[str], list[dict[str, Any]]]:
    """Execute a validated read-only query and return columns + rows."""

    cursor = conn.execute(sql, parameters or ())
    columns = [description[0] for description in cursor.description or []]
    rows = [dict(row) for row in cursor.fetchall()]
    return columns, rows
