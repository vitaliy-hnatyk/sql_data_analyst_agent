from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Runtime configuration for the SQL analyst agent."""

    openai_api_key: str | None
    model: str
    database_path: Path
    max_rows: int


def load_settings(database_path: str | None = None, max_rows: int = 50) -> Settings:
    """Load settings from environment variables and optional CLI values."""

    load_dotenv()

    db_path = Path(database_path or os.getenv("DATABASE_PATH", "data/shop.db"))

    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        database_path=db_path,
        max_rows=max_rows,
    )
