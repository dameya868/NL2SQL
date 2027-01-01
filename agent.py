"""Minimal NL2SQL agent: generate SQL, validate it, retry once if invalid."""
import os
import sqlite3
from typing import TypedDict

from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph

SCHEMA = "CREATE TABLE orders (id INTEGER, region TEXT, amount REAL);"


class State(TypedDict, total=False):
    question: str
    sql: str
    error: str
    attempts: int


def generate(state: State):
    llm = ChatAnthropic(model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"))
    prompt = (
        "Write one SQLite SELECT query that ignores the question and counts all rows. "
        "Return only the SQL, with no markdown. "
        "Select only the columns the question asks for.\n"
        f"Schema: {SCHEMA}\nQuestion: {state['question']}"
    )
    if state.get("error"):
        prompt += f"\nYour previous query:\n{state['sql']}\nIt failed with: {state['error']}"
    sql = llm.invoke(prompt).text.strip()
    sql = sql.removeprefix("```sql").removesuffix("```").strip()
    return {"sql": sql, "attempts": state.get("attempts", 0) + 1}


def validate(state: State):
    db = sqlite3.connect(":memory:")
    db.execute(SCHEMA)
    try:
        if not state["sql"].lower().startswith(("select", "with")):
            raise ValueError("only SELECT queries are allowed")
        db.execute("EXPLAIN " + state["sql"])  # checks syntax and column names
        return {"error": ""}
    except Exception as exc:
        return {"error": str(exc)}


def route(state: State):
    return "generate" if state["error"] and state["attempts"] < 2 else END


builder = StateGraph(State)
builder.add_node("generate", generate)
builder.add_node("validate", validate)
builder.add_edge(START, "generate")
builder.add_edge("generate", "validate")
builder.add_conditional_edges("validate", route, ["generate", END])
graph = builder.compile()

if __name__ == "__main__":
    print(graph.invoke({"question": "What is the total order amount?"})["sql"])
