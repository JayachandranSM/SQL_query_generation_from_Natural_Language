from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import os
import sqlite3
import re
import pandas as pd
from groq import Groq

# -----------------------------
# Groq Client
# -----------------------------
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# -----------------------------
# Prompt (STRICT + SQLite aware)
# -----------------------------
prompt = [
"""
You are an expert in converting English questions to SQL query.

The database is SQLite.
The table name is TEST_COMPANY.

Columns:
FIRST_NAME, LAST_NAME, DEPT, SALARY, AGE.

STRICT RULES:
- Return ONLY ONE SQL query
- Do NOT generate multiple queries
- Do NOT include examples
- Do NOT include 'Question:' or 'SQL:'
- Do NOT include explanations
- Do NOT use ``` or backticks
- Output must start with SELECT and end with ;

Special case:
- To list tables use:
  SELECT name FROM sqlite_master WHERE type='table';

Example:
SELECT * FROM TEST_COMPANY;
"""
]

# -----------------------------
# Extract ONLY first SQL
# -----------------------------
def extract_sql(text):
    text = text.replace("```sql", "").replace("```", "")
    match = re.search(r"SELECT.*?;", text, re.IGNORECASE | re.DOTALL)
    return match.group(0).strip() if match else text.strip()

# -----------------------------
# Groq API call
# -----------------------------
def get_groq_response(question, prompt):
    full_prompt = prompt[0] + "\nQuestion: " + question

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": full_prompt}],
        temperature=0.0,
        max_tokens=100
    )

    text = completion.choices[0].message.content
    return extract_sql(text)

# -----------------------------
# Run SQL → DataFrame
# -----------------------------
def read_sql_query(sql, db):
    conn = sqlite3.connect(db)

    try:
        df = pd.read_sql_query(sql, conn)
    except Exception as e:
        conn.close()
        return f"SQL Error: {str(e)}"

    conn.close()
    return df

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="SQL Generator App")
st.header("🧠 Natural Language → SQL Generator (Groq + SQLite)")

# Debug path
#st.caption(f"DB Path: {os.path.abspath('TEST_COMPANY.db')}")

question = st.text_input("Enter your question")
submit = st.button("Generate SQL & Run")

# -----------------------------
# Main Logic
# -----------------------------
if submit:
    if not question:
        st.warning("Please enter a question")
        st.stop()

    # Generate SQL
    sql_query = get_groq_response(question, prompt)

    # Safety: allow only SELECT
    if not sql_query.lower().startswith("select"):
        st.error("Only SELECT queries are allowed")
        st.stop()

    st.subheader("Generated SQL Query")
    st.code(sql_query, language="sql")

    # Execute query
    result = read_sql_query(sql_query, "TEST_COMPANY.db")

    st.subheader("Query Result")

    if isinstance(result, str):
        st.error(result)
    else:
        df = result

        # ✅ Rename ONLY if matching employee schema
        expected_cols = {"FIRST_NAME", "LAST_NAME", "DEPT", "SALARY", "AGE"}
        if set(df.columns) == expected_cols:
            df = df.rename(columns={
                "FIRST_NAME": "First Name",
                "LAST_NAME": "Last Name",
                "DEPT": "Department",
                "SALARY": "Salary",
                "AGE": "Age"
            })

        # Show table
        st.dataframe(df, use_container_width=True)

        # Show metrics
        st.metric("Total Records", len(df))