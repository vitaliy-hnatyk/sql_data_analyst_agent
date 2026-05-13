# SQL/Data Analyst Agent

A small Python example of an AI agent that answers business questions about a SQLite database.

The agent does this:

1. Reads the database schema.
2. Converts a natural-language question into SQL.
3. Checks that the SQL is read-only and safe.
4. Runs the query against SQLite in read-only mode.
5. Summarizes the result in Ukrainian.

It is designed as a simple learning project, not a production system.

---

## Example questions

```text
Top 5 products by revenue in the last 30 days
```

```text
Which marketing channel brought the most paid orders?
```

```text
Compare revenue by category
```

```text
Show countries with the highest number of customers
```

---

## Project structure

```text
sql_data_analyst_agent/
├── README.md
├── requirements.txt
├── pyproject.toml
├── .env.example
├── src/
│   └── sql_agent/
│       ├── agent.py              # Main agent flow
│       ├── cli.py                # Command-line interface
│       ├── config.py             # Environment/config loading
│       ├── database.py           # SQLite helpers
│       ├── llm.py                # OpenAI Responses API wrapper
│       ├── security.py           # SQL safety checks
│       └── seed_demo_db.py       # Creates demo database
└── tests/
    └── test_security.py
```

---

## Requirements

- Python 3.10+
- OpenAI API key
- SQLite, which is included with Python

---

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

Recommended:

```bash
pip install -e .
```

Alternative:

```bash
pip install -r requirements.txt
export PYTHONPATH=src
```

### 3. Configure your API key

Copy the example environment file:

```bash
cp .env.example .env
```

Then edit `.env`:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

You can use another model if it is available in your OpenAI account.

---

## Run the demo

### 1. Create the demo database

```bash
sql-analyst --seed-demo
```

This creates:

```text
data/shop.db
```

The demo database has two tables:

```text
customers
orders
```

### 2. Ask a question

```bash
sql-analyst "Top 5 products by revenue in the last 30 days"
```

Another example:

```bash
sql-analyst "Which marketing channel brought the most paid orders?"
```

---

## How it works

The main logic is in `src/sql_agent/agent.py`.

```text
User question
     ↓
Read database schema
     ↓
Ask LLM to generate SQL
     ↓
Validate SQL safety
     ↓
Run query read-only
     ↓
Ask LLM to summarize result
     ↓
Final answer
```

---

## Safety rules

The file `src/sql_agent/security.py` blocks dangerous SQL.

Allowed:

```sql
SELECT ...
WITH ... SELECT ...
```

Blocked:

```sql
DELETE
UPDATE
INSERT
DROP
ALTER
CREATE
PRAGMA
VACUUM
ATTACH
DETACH
```

It also blocks:

- multiple SQL statements;
- SQL comments;
- write/admin keywords;
- direct writable database connections during analysis.

The agent opens SQLite using read-only mode:

```text
file:/path/to/db?mode=ro
```

This is still a demo. For production, add stricter validation, database permissions, query timeouts, logging, and human approval for sensitive data.

---

## Use your own SQLite database

Pass a custom database path:

```bash
sql-analyst --db path/to/your.db "Show revenue by month"
```

The agent will inspect the schema automatically.

---

## Running tests

Install pytest if needed:

```bash
pip install pytest
```

Run:

```bash
PYTHONPATH=src pytest
```

Windows PowerShell:

```powershell
$env:PYTHONPATH="src"; pytest
```

---

## Possible improvements

Good next steps:

- Add charts.
- Add support for PostgreSQL.
- Add a web UI with FastAPI or Streamlit.
- Add query cost limits.
- Add role-based access control.
- Add saved conversation history.
- Add better SQL parsing with a dedicated SQL parser.
- Add RAG over business documents together with SQL analysis.

---

## Important note

This project uses an LLM to generate SQL, so never give it unrestricted database access. Keep the database user read-only, validate queries, and avoid exposing sensitive data unless you have permission.
