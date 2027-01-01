"""Bridge between Promptfoo and your LangGraph agent."""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def call_api(prompt, options, context):
    # CHANGE THIS: import your compiled graph and match its state keys.
    from agent import graph

    state = graph.invoke({"question": prompt})
    return {"output": state["sql"]}
