"""
Employee DB Chatbot using Streamlit + LangChain + Groq
"""

import streamlit as st
from pathlib import Path
import sqlite3
from urllib.parse import quote_plus

from langchain_community.agent_toolkits.sql.base import create_sql_agent
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langchain_community.callbacks.streamlit import StreamlitCallbackHandler

from sqlalchemy import create_engine
from langchain_groq import ChatGroq

# -------------------------------
# Page setup
# -------------------------------
st.set_page_config(page_title="Employee DB Chatbot", page_icon="🏢")
st.title("🏢 Chat with Your Employee Database")

USE_LOCALDB = "USE_LOCALDB"
USE_MYSQL = "USE_MYSQL"

# -------------------------------
# Sidebar
# -------------------------------
options = ["Use SQLite: employee.db", "Connect to MySQL"]
selected_opt = st.sidebar.radio("Choose your database", options)

if options.index(selected_opt) == 1:
    db_mode = USE_MYSQL
    mysql_host = st.sidebar.text_input("MySQL Host", value="127.0.0.1")
    mysql_user = st.sidebar.text_input("MySQL User", value="root")
    mysql_password = st.sidebar.text_input("MySQL Password", type="password")
    mysql_db = st.sidebar.text_input("MySQL Database Name")
else:
    db_mode = USE_LOCALDB
    mysql_host = mysql_user = mysql_password = mysql_db = None

api_key = st.sidebar.text_input("🧠 Groq API Key", type="password")
if not api_key:
    st.stop()

# -------------------------------
# LLM
# -------------------------------
llm = ChatGroq(
    groq_api_key=api_key,
    model_name="llama-3.3-70b-versatile",
    streaming=True
)

# -------------------------------
# DB Connection
# -------------------------------
@st.cache_resource
def get_db(db_mode, mysql_host=None, mysql_user=None, mysql_password=None, mysql_db=None):
    if db_mode == USE_LOCALDB:
        db_path = Path(__file__).parent / "employee.db"
        creator = lambda: sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        engine = create_engine("sqlite:///", creator=creator)
        return SQLDatabase(engine)

    encoded_pwd = quote_plus(mysql_password)
    engine = create_engine(
        f"mysql+mysqlconnector://{mysql_user}:{encoded_pwd}@{mysql_host}/{mysql_db}"
    )
    return SQLDatabase(engine)

db = get_db(db_mode, mysql_host, mysql_user, mysql_password, mysql_db)

# -------------------------------
# Agent
# -------------------------------
toolkit = SQLDatabaseToolkit(db=db, llm=llm)
agent = create_sql_agent(llm=llm, toolkit=toolkit, verbose=True)

# -------------------------------
# Chat
# -------------------------------
if "messages" not in st.session_state:
    st.session_state["messages"] = [{
        "role": "assistant",
        "content": "Ask me about employees, departments, attendance, or salaries."
    }]

for msg in st.session_state["messages"]:
    st.chat_message(msg["role"]).write(msg["content"])

query = st.chat_input("Ask about employees, departments, attendance, salaries...")

if query:
    st.session_state["messages"].append({"role": "user", "content": query})
    st.chat_message("user").write(query)

    with st.chat_message("assistant"):
        cb = StreamlitCallbackHandler(st.container())
        response = agent.run(query, callbacks=[cb])
        st.session_state["messages"].append(
            {"role": "assistant", "content": response}
        )
        st.write(response)

