# NL-to-SQL Generator

A LangChain-powered application that converts natural language questions into SQL queries, executes them, and explains the results in plain English. Built for business users who need data insights without knowing SQL.

## Features
- 💬 **Natural language input** — ask questions like "top 5 customers by revenue"
- 🔄 **Auto SQL generation** using LangChain + OpenAI GPT
- ✅ **Auto-fix** — automatically corrects SQL errors and retries
- 📊 **Results table** with CSV download
- 🗣️ **Plain English explanation** of what the query does and key insights
- 💡 **8 example queries** built in to get started instantly

## Architecture

```
nl-sql-generator/
├── app/
│   └── nl_sql_chain.py     # LangChain NL→SQL chain + explanation
├── database/
│   └── db_manager.py       # SQLite setup, schema, query execution
├── tests/
│   └── test_nl_sql.py      # Unit tests
└── streamlit_app.py        # Streamlit UI
```

## Pipeline

```
User question (natural language)
      ↓
LangChain SQL Generation Chain
  → Schema-aware prompt → GPT → SQL query
      ↓
Execute against SQLite database
      ↓
Auto-fix if error (LangChain fix chain)
      ↓
LangChain Explanation Chain
  → SQL + Results → GPT → Plain English insights
      ↓
Display table + explanation
```

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your OPENAI_API_KEY to .env
streamlit run streamlit_app.py
```

## Running Tests

```bash
pytest tests/ -v
```

## Sample Questions

- "Show me the top 5 customers by total order value"
- "Which products have the highest revenue?"
- "How many orders were placed each month in 2024?"
- "List employees in Engineering with salary above 90000"
- "What is the average order value by customer segment?"

## Database Schema

The app ships with a pre-built SQLite database containing:
- **customers** — 8 sample customers across 5 countries
- **products** — 8 software/services products
- **orders** — 10 orders with status and amounts
- **order_items** — line items linking orders to products
- **employees** — 8 employees across 3 departments

## Tech Stack
- **LangChain** — Prompt chains for SQL generation and explanation
- **OpenAI GPT** — Natural language understanding and SQL generation
- **SQLite** — Local database (swap for PostgreSQL/MySQL in production)
- **Streamlit** — Interactive web UI
- **Pandas** — Results display and CSV export
