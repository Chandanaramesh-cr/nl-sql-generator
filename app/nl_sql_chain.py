"""
NL-to-SQL Generator
Uses LangChain to convert natural language questions into SQL queries,
execute them, and explain the results in plain English.
"""

import os
import logging
from typing import Dict, Any

from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema.output_parser import StrOutputParser

from database.db_manager import get_schema_description, execute_query

logger = logging.getLogger(__name__)

# ─── Prompts ───────────────────────────────────────────────────────────────────

SQL_GENERATION_PROMPT = PromptTemplate.from_template("""
You are an expert SQL developer. Convert the user's natural language question
into a valid SQLite SQL query based on the schema below.

{schema}

Rules:
- Return ONLY the SQL query, no explanation, no markdown, no backticks.
- Use proper SQLite syntax.
- Always use table aliases for clarity in JOINs.
- Limit results to 100 rows unless the user asks for more.
- For aggregations, always include meaningful column aliases.
- Never use DROP, DELETE, INSERT, UPDATE or any destructive operations.

User Question: {question}

SQL Query:
""")

SQL_EXPLANATION_PROMPT = PromptTemplate.from_template("""
You are a helpful data analyst. Explain the following SQL query and its results
in plain, simple English that a non-technical person can understand.

Original Question: {question}

SQL Query:
{sql}

Query Results ({row_count} rows returned):
{results}

Provide:
1. A plain English explanation of what the query does (1-2 sentences)
2. Key insights from the results (2-3 bullet points)
3. Any important caveats or notes

Explanation:
""")

SQL_FIX_PROMPT = PromptTemplate.from_template("""
The following SQL query produced an error. Fix it.

Schema:
{schema}

Original Question: {question}

Broken SQL:
{broken_sql}

Error:
{error}

Return ONLY the corrected SQL query, no explanation.

Fixed SQL:
""")


class NLSQLGenerator:
    """
    Converts natural language questions to SQL queries using LangChain.
    Supports query generation, execution, explanation, and auto-fixing.
    """

    def __init__(self, model: str = "gpt-3.5-turbo"):
        self.llm = ChatOpenAI(
            model=model,
            temperature=0.0,
            openai_api_key=os.getenv("OPENAI_API_KEY"),
        )
        self.schema = get_schema_description()
        self._parser = StrOutputParser()

        # Build chains
        self.sql_chain = SQL_GENERATION_PROMPT | self.llm | self._parser
        self.explain_chain = SQL_EXPLANATION_PROMPT | self.llm | self._parser
        self.fix_chain = SQL_FIX_PROMPT | self.llm | self._parser

    def generate_sql(self, question: str) -> str:
        """Convert a natural language question to a SQL query."""
        logger.info(f"Generating SQL for: {question}")
        sql = self.sql_chain.invoke({
            "schema": self.schema,
            "question": question,
        }).strip()

        # Clean up common LLM artifacts
        sql = sql.replace("```sql", "").replace("```", "").strip()
        logger.info(f"Generated SQL: {sql}")
        return sql

    def fix_sql(self, question: str, broken_sql: str, error: str) -> str:
        """Attempt to auto-fix a broken SQL query."""
        logger.info(f"Attempting to fix SQL error: {error}")
        fixed = self.fix_chain.invoke({
            "schema": self.schema,
            "question": question,
            "broken_sql": broken_sql,
            "error": error,
        }).strip()
        fixed = fixed.replace("```sql", "").replace("```", "").strip()
        return fixed

    def explain_results(self, question: str, sql: str, results: dict) -> str:
        """Generate a plain English explanation of query results."""
        rows_preview = str(results["rows"][:10])  # show first 10 rows
        explanation = self.explain_chain.invoke({
            "question": question,
            "sql": sql,
            "row_count": results["row_count"],
            "results": rows_preview,
        })
        return explanation

    def run(self, question: str, auto_fix: bool = True) -> Dict[str, Any]:
        """
        Full pipeline: question → SQL → execute → explain.

        Args:
            question: Natural language question
            auto_fix: Automatically attempt to fix SQL errors

        Returns:
            Dict with sql, results, explanation, and error (if any)
        """
        # Step 1: Generate SQL
        sql = self.generate_sql(question)

        # Step 2: Execute
        results = execute_query(sql)

        # Step 3: Auto-fix if error
        if results["error"] and auto_fix:
            logger.warning(f"SQL error: {results['error']}. Attempting fix...")
            fixed_sql = self.fix_sql(question, sql, results["error"])
            fixed_results = execute_query(fixed_sql)
            if not fixed_results["error"]:
                sql = fixed_sql
                results = fixed_results
                logger.info("SQL auto-fixed successfully")

        # Step 4: Explain results
        explanation = ""
        if not results["error"] and results["rows"]:
            explanation = self.explain_results(question, sql, results)

        return {
            "question": question,
            "sql": sql,
            "results": results,
            "explanation": explanation,
        }
