"""LangGraph workflow with shared state.

One request runs one agent: the router picks the first missing section. This keeps each
serverless call short and lets the founder approve before the final agent.
"""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from .agents import AGENTS, run_agent


class State(TypedDict, total=False):
    idea: str
    notes: str
    approved: bool
    validation: dict
    market: dict
    competition: dict
    business: dict
    finance: dict
    pitch: dict


def next_agent(state: dict):
    return next((name for name in AGENTS if not state.get(name)), None)


def route(state: State) -> str:
    name = next_agent(state)
    if name is None or (name == "pitch" and not state.get("approved")):
        return END
    return name


def build_graph():
    g = StateGraph(State)
    for name in AGENTS:
        g.add_node(f"{name}_agent", lambda s, n=name: {n: run_agent(n, s)})
        g.add_edge(f"{name}_agent", END)
    g.add_conditional_edges(START, route,
                            {**{n: f"{n}_agent" for n in AGENTS}, END: END})
    return g.compile()


workflow = build_graph()
