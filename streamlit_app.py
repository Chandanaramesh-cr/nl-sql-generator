"""
NL-to-SQL Generator — Streamlit UI
Run with: streamlit run streamlit_app.py
"""

import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from app.nl_sql_chain import NLSQLGenerator
from database.db_manager import setup_database, get_schema_description

# ─── Page Config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="NL-to-SQL Generator",
    page_icon="🗄️",
    layout="wide",
)

st.title("🗄️ Natural Language → SQL Generator")
st.caption("Powered by LangChain · OpenAI GPT · SQLite")

# ─── Initialize DB ─────────────────────────────────────────────────────────────

setup_database()

# ─── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.subheader("⚙️ Settings")
    model = st.selectbox("Model", ["gpt-3.5-turbo", "gpt-4"], index=0)
    auto_fix = st.toggle("Auto-fix SQL errors", value=True)

    st.divider()
    st.subheader("📋 Database Schema")
    with st.expander("View Schema", expanded=False):
        st.code(get_schema_description(), language="sql")

    st.divider()
    st.subheader("💡 Example Questions")
    examples = [
        "Show me the top 5 customers by total order value",
        "Which products have the highest revenue this year?",
        "How many orders were placed each month in 2024?",
        "List all employees in Engineering with salary above 90000",
        "What is the average order value by customer segment?",
        "Show cancelled orders with customer names",
        "Which country has the most customers?",
        "Find products that have never been ordered",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True, key=ex):
            st.session_state["prefill"] = ex

# ─── Main Content ──────────────────────────────────────────────────────────────

prefill = st.session_state.pop("prefill", "")

question = st.text_input(
    "Ask a question about your data:",
    value=prefill,
    placeholder="e.g. Show me the top 5 customers by total order value",
)

col1, col2 = st.columns([1, 5])
with col1:
    run_btn = st.button("▶️ Generate SQL", type="primary", use_container_width=True)

if run_btn and question.strip():
    if not os.getenv("OPENAI_API_KEY"):
        st.error("OPENAI_API_KEY not set in .env file.")
    else:
        with st.spinner("Generating SQL..."):
            generator = NLSQLGenerator(model=model)
            output = generator.run(question, auto_fix=auto_fix)

        # ── SQL Query ──────────────────────────────────────────────────────────
        st.subheader("📝 Generated SQL")
        st.code(output["sql"], language="sql")

        # ── Results ────────────────────────────────────────────────────────────
        results = output["results"]
        if results["error"]:
            st.error(f"SQL Error: {results['error']}")
        else:
            st.subheader(f"📊 Results — {results['row_count']} rows")
            if results["rows"]:
                df = pd.DataFrame(results["rows"])
                st.dataframe(df, use_container_width=True)
                st.download_button(
                    "⬇️ Download CSV",
                    data=df.to_csv(index=False),
                    file_name="query_results.csv",
                    mime="text/csv",
                )
            else:
                st.info("Query returned no results.")

        # ── Explanation ────────────────────────────────────────────────────────
        if output["explanation"]:
            st.subheader("💬 Plain English Explanation")
            st.markdown(output["explanation"])

elif run_btn:
    st.warning("Please enter a question.")
