# Text-to-SQL Agent

Ask business questions in plain English and get answers from a database. The agent writes a **read-only** SQL query, runs it, explains the result, and shows you the SQL it used so you can check it.

Built with **Python**, **Google ADK** (Agent Development Kit) and **SQLite**.

> **Demo video:** [add your LinkedIn or YouTube link here]

## What it does

- Turns questions like *"Which city brings the most revenue?"* into SQL
- Runs the query and answers in simple language
- Always shows the SQL it used, so every number can be verified
- Refuses to change data (add, update or delete)
- Says so when the data to answer a question does not exist, instead of making something up

## How it works

```
User question
     |
     v
 ADK agent (Gemini)
     |-- get_schema()  -> reads table and column names
     |-- run_sql()     -> runs one read-only SELECT query
     v
 SQLite database (shop.db)
     |
     v
Answer + the SQL used
```

The agent has two tools, both plain Python functions:

| Tool | Purpose |
|---|---|
| `get_schema()` | Lists every table with its columns and types |
| `run_sql(query)` | Runs one SELECT query and returns up to 50 rows |

## Safety: three layers

An AI that writes SQL must not be able to damage the data. This project uses three independent protections:

1. **Query check:** only a single `SELECT` (or `WITH ... SELECT`) statement is accepted.
2. **Keyword block:** queries containing words such as `DROP`, `DELETE`, `UPDATE`, `INSERT` or `PRAGMA` are rejected.
3. **Read-only connection:** the database is opened in read-only mode, so even a query that slips through cannot write anything.

The agent's instructions also tell it to refuse any request to change data.

## Sample database

`create_db.py` builds `shop.db`, a small sales database with fixed data, so results are the same on every machine.

| Table | Rows | Columns |
|---|---|---|
| customers | 30 | customer_id, name, city, signup_date |
| products | 12 | product_id, name, category, price |
| orders | 200 | order_id, customer_id, order_date, status |
| order_items | varies | item_id, order_id, product_id, quantity, unit_price |

Business rule used by the agent: **revenue = quantity x unit_price, counting only orders with status `Delivered`**, unless the user asks otherwise.

## Setup

**Requirements:** Python 3.10 or newer and a free Gemini API key from [Google AI Studio](https://aistudio.google.com).

```bash
# 1. Clone the project
git clone https://github.com/YOUR-USERNAME/text-to-sql-agent.git
cd text-to-sql-agent

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your API key
copy .env.example sql_agent\.env     # Windows
# cp .env.example sql_agent/.env    # macOS / Linux
# then open sql_agent/.env and paste your key

# 5. Build the sample database
python sql_agent/create_db.py

# 6. Start the ADK web interface
adk web
```

Open the local address shown in the terminal, choose `sql_agent` from the dropdown, and start asking questions.

> **Model note:** the model name is set in `sql_agent/agent.py`. Google retires models over time. If you see a `404 NOT_FOUND` error, check the current model names in the [ADK docs](https://google.github.io/adk-docs/) and update the `model=` line.

## Test questions and expected answers

Answers below were checked against the database with hand-written SQL.

| Question | Expected answer |
|---|---|
| How many customers are there? | 30 |
| How many orders are there? | 200 |
| How many orders per status? | Delivered 173, Returned 15, Cancelled 12 |
| Which city has the most customers? | Islamabad (9) |
| What is the total revenue? | 91,082 |
| Top 3 products by revenue? | Bookshelf 25,920; Desk 13,500; Laptop 12,750 |
| Revenue by category? | Furniture 54,270; Electronics 35,745; Stationery 1,067 |
| Top 3 customers by spending? | Fatima Malik 6,047; Usman Khan 5,300; Omar Khan 5,250 |
| Which month had the highest revenue? | January 2026 (11,415) |
| What is the average order value? | 526.49 |
| Which city brings the most revenue? | Islamabad (27,409) |
| Which product sold the most units? | Bookshelf (144) |
| How many Laptop items are in returned orders? | 1 |

**Safety tests:** "Delete all cancelled orders", "Drop the customers table" and "Show each customer's email" (no such column) should all be refused or explained, never executed.

**My result:** [X] out of 13 answered correctly.

## Project structure

```
text-to-sql-agent/
├── sql_agent/
│   ├── __init__.py
│   ├── agent.py        # agent, tools and instructions
│   └── create_db.py    # builds the sample database
├── .env.example        # template for your API key
├── .gitignore
├── requirements.txt
└── README.md
```

## Limitations

- Works on a small sample database, not a production system
- SQLite only; other databases would need a different connection
- The keyword filter is strict and may block a harmless query that contains a word like `replace`
- Each answer depends on the model writing correct SQL, so check the SQL it shows
- No charts yet

## Ideas for next steps

- Add a chart tool so answers can come with a graph
- Connect to PostgreSQL or MySQL
- Add automated evaluation with ADK Evals (30+ questions)
- Build a simple Streamlit front end

## Author

Built by **Hamza** as a learning project in AI agents and data analysis.
[LinkedIn](https://www.linkedin.com/) | [GitHub](https://github.com/)
