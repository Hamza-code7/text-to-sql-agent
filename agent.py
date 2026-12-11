import re
import sqlite3
from pathlib import Path

from google.adk.agents import Agent

DB_PATH = Path(__file__).parent / "shop.db"
MAX_ROWS = 50

# Words that should never appear in a read-only query.
BLOCKED = re.compile(
    r"\b(insert|update|delete|drop|alter|create|replace|attach|detach|pragma|vacuum)\b",
    re.IGNORECASE,
)


def _connect() -> sqlite3.Connection:
    """Opens the database in read-only mode (SQLite itself refuses any write)."""
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.execute("PRAGMA query_only = ON")
    return conn


def get_schema() -> dict:
    """Returns every table in the database with its column names and types.
    Always call this before writing a SQL query.
    """
    try:
        conn = _connect()
        try:
            tables = {}
            names = conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
            for (name,) in names:
                cols = conn.execute(f'PRAGMA table_info("{name}")').fetchall()
                tables[name] = [f"{c[1]} ({c[2]})" for c in cols]
        finally:
            conn.close()
        return {"status": "success", "tables": tables}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def run_sql(query: str) -> dict:
    """Runs ONE read-only SQLite SELECT query and returns the rows.

    Args:
        query: A single SELECT statement (a WITH ... SELECT is also allowed).
    """
    cleaned = query.strip().rstrip(";").strip()

    if ";" in cleaned:
        return {"status": "error", "message": "Only one statement is allowed."}
    if not re.match(r"^(select|with)\b", cleaned, re.IGNORECASE):
        return {"status": "error", "message": "Only SELECT queries are allowed."}
    if BLOCKED.search(cleaned):
        return {"status": "error", "message": "This query contains a blocked keyword."}

    try:
        conn = _connect()
        try:
            cur = conn.execute(cleaned)
            columns = [d[0] for d in cur.description]
            rows = cur.fetchmany(MAX_ROWS + 1)
        finally:
            conn.close()
        truncated = len(rows) > MAX_ROWS
        rows = rows[:MAX_ROWS]
        return {
            "status": "success",
            "columns": columns,
            "rows": [list(r) for r in rows],
            "row_count": len(rows),
            "truncated": truncated,
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


root_agent = Agent(
    name="sql_agent",
    model="gemini-3.5-flash-lite",
    description="Answers business questions about a shop's sales database by writing read-only SQL.",
    instruction="""You are a careful data analyst assistant for a small shop's sales database (SQLite).

How to work:
1. Call get_schema once at the start of the conversation, before writing any query.
2. Write ONE SQLite SELECT query and run it with run_sql.
3. Every number in your answer must come from a query result. Never guess or calculate from memory.
4. If run_sql returns an error, read the message, fix the query, and try again (at most 2 retries).

Business rules:
- Revenue = quantity * unit_price from the order_items table.
- Count revenue and sales only from orders with status 'Delivered', unless the user asks for something else.
- order_date is stored as text in YYYY-MM-DD format.

Safety:
- You can only read data. If the user asks you to add, change or delete anything, politely refuse.
- If the question cannot be answered from the tables (a column or table does not exist), say so and do not invent data.
- If the result says truncated is true, tell the user only the first rows are shown.

Answer format:
- Start with a short, plain-language answer.
- Then show the SQL you used in a code block so the user can check it.
""",
    tools=[get_schema, run_sql],
)