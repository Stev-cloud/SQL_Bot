import sqlite3
import json
import os
import re
from datetime import datetime
import streamlit as st
from langchain.llms import Ollama
from langchain.prompts import PromptTemplate
import pandas as pd

# === CONFIG ===
MEMORY_FILE = 'agent_memory.json'
MODEL_NAME = 'llama3.2:latest'

# === LangChain LLM Setup ===
llm = Ollama(model=MODEL_NAME)

# === UTILITY FUNCTIONS ===
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, 'r') as f:
            return json.load(f)
    return {'tables': {}, 'history': []}

def save_memory(memory):
    with open(MEMORY_FILE, 'w') as f:
        json.dump(memory, f, indent=2)

def update_table_metadata(cursor, memory):
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    memory['tables'] = {}
    for table in tables:
        table_name = table[0]
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        memory['tables'][table_name] = [col[1] for col in columns]
    save_memory(memory)

def extract_sql(text):
    code_blocks = re.findall(r"```sql(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if code_blocks:
        return code_blocks[0].strip()
    
    sql_lines = [line for line in text.splitlines() if any(word in line.upper() for word in ["SELECT", "CREATE", "INSERT", "UPDATE", "DELETE"])]
    return "\n".join(sql_lines).strip() if sql_lines else text.strip()

def generate_sql_from_prompt(prompt, memory):
    schema_description = "\n".join(
        [f"{table}: {','.join(columns)}" for table, columns in memory['tables'].items()]
    )

    template = PromptTemplate(
        input_variables=["schema", "request"],
        template="""
You are an expert SQL assistant.
Here is the current database schema:
{schema}

Now generate an appropriate SQL command for the following request:
Request: {request}
SQL:
"""
    )

    full_prompt = template.format(schema=schema_description, request=prompt)

    try:
        response = llm(full_prompt)
        return extract_sql(response)
    except Exception as e:
        return f"-- Failed to generate SQL: {e}"

# === STREAMLIT APP ===
st.set_page_config(page_title="SQL Agent", layout="centered")
st.title(" Natural Language SQL Agent (with Path Input)")

db_path = st.text_input(" Enter the full path to your SQLite database (.db) file")

if db_path and os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    memory = load_memory()
    update_table_metadata(cursor, memory)
    st.success(" Database connected successfully!")

    user_input = st.text_input("Ask your question in natural language")

    if user_input:
        sql_query = generate_sql_from_prompt(user_input, memory)
        st.subheader(" Generated SQL")
        st.code(sql_query, language='sql')

        if sql_query.lower().startswith("-- failed"):
            st.error(" Failed to generate SQL.")
        else:
            try:
                cursor.execute(sql+_query)
                if sql_query.lower().startswith("select"):  
                    rows = cursor.fetchall()
                    columns = [desc[0] for desc in cursor.description]
                    df = pd.DataFrame(rows, columns=columns)
                    st.subheader(" Query Result")
                    st.dataframe(df)
                else:
                    conn.commit()
                    st.success(" Query executed successfully.")
                    update_table_metadata(cursor, memory)

                memory['history'].append({
                    'timestamp': datetime.now().isoformat(),
                    'user_input': user_input,
                    'sql_query': sql_query
                })
                save_memory(memory)

            except Exception as e:
                st.error(f" SQL Error: {e}")

else:
    if db_path:
        st.error(" Invalid path. Please make sure the DB file exists.")

