# Natural Language SQL Agent

Tired of writing SQL by hand? This app lets you **talk to your database in plain English**.  
Just type your question, and it will generate the SQL for you, run it on your SQLite database, and show you the results.  

Built with **Streamlit**, **LangChain**, and **Ollama’s LLaMA 3.2 model**.  

---

## What it can do

- **Connect to any local SQLite database** (just drop in the file path).  
- **Turn natural language requests into SQL queries.**  
- **Show you the generated SQL before it runs.**  
- **Run the query and display results in an interactive table.**  
- **Handle not only SELECT queries, but also INSERT, UPDATE, and DELETE.**  
- **Keep track of your past queries and remember the database schema.**  

---

## Getting started

**Clone this project:**
```bash
git clone https://github.com/your-username/sql-agent.git
cd sql-agent
pip install -r requirements.txt
```
**Install dependencies:**
```bash
pip install -r requirements.txt
```
##Usage##

**Run the app with:**
```bash
streamlit run script.py
```
## Steps:

- Enter the full path to your .db SQLite file.

- Ask a question in plain English.

- Review the generated SQL.

- See the results instantly in a table.

## Notes

- Works with SQLite databases only.

- Make sure the database file path exists.

- SQL is AI-generated — always double-check before running critical queries.
