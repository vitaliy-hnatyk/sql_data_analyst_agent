from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .config import load_settings
from .seed_demo_db import seed_demo_database

console = Console()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SQL/Data Analyst Agent")
    parser.add_argument("question", nargs="*", help="Natural-language data question")
    parser.add_argument("--db", default=None, help="Path to SQLite database")
    parser.add_argument("--max-rows", type=int, default=50, help="Maximum rows returned")
    parser.add_argument("--seed-demo", action="store_true", help="Create demo SQLite database")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    settings = load_settings(database_path=args.db, max_rows=args.max_rows)

    if args.seed_demo:
        seed_demo_database(settings.database_path)
        console.print(f"Demo database created: [bold]{settings.database_path}[/bold]")
        return 0

    # Import these only when the agent actually runs, so demo DB seeding works
    # even before the OpenAI package is installed.
    from .agent import SQLDataAnalystAgent
    from .llm import LLMClient

    if not settings.openai_api_key:
        console.print("[red]Missing OPENAI_API_KEY. Copy .env.example to .env and add your key.[/red]")
        return 1

    question = " ".join(args.question).strip()
    if not question:
        console.print("[red]Please provide a question.[/red]")
        console.print('Example: sql-analyst "top 5 products by revenue this month"')
        return 1

    if not Path(settings.database_path).exists():
        console.print(f"[red]Database not found: {settings.database_path}[/red]")
        console.print("Run first: sql-analyst --seed-demo")
        return 1

    llm = LLMClient(api_key=settings.openai_api_key, model=settings.model)
    agent = SQLDataAnalystAgent(settings.database_path, llm, max_rows=settings.max_rows)

    try:
        answer = agent.ask(question)
    except Exception as exc:  # noqa: BLE001 - CLI should show friendly errors
        console.print(f"[red]Agent error:[/red] {exc}")
        return 1

    console.print(Panel(answer.summary, title="Analysis", expand=False))
    console.print(Panel(answer.sql, title="SQL", expand=False))

    if answer.rows:
        table = Table(show_header=True, header_style="bold")
        for column in answer.columns:
            table.add_column(column)
        for row in answer.rows:
            table.add_row(*(str(row.get(column, "")) for column in answer.columns))
        console.print(table)
    else:
        console.print("No rows returned.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
