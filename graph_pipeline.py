import re
from langgraph.graph import StateGraph, END
from typing import TypedDict
from agents import run_search, run_reader, writer_chain_fn, critic_chain_fn


# ── STATE ──
class ResearchState(TypedDict, total=False):
    topic: str
    search: str
    reader: str
    writer: str
    critic: str
    retry_count: int


# ── NODES ──
def search_node(state: ResearchState):
    return {
        "search": run_search(state["topic"])
    }


def reader_node(state: ResearchState):
    return {
        "reader": run_reader(state["search"])
    }


def writer_node(state: ResearchState):
    research = f"SEARCH:\n{state['search']}\n\nDETAIL:\n{state['reader']}\n"

    report = writer_chain_fn(
        state["topic"],
        research,
        state.get("writer", ""),
        state.get("critic", ""),
    )
    return {"writer": report}


def critic_node(state: ResearchState):
    research = state["search"] + "\n" + state["reader"]
    return {"critic": critic_chain_fn(state["writer"], research)}


# ── RETRY LOGIC ──
def should_retry(state: ResearchState):
    if state.get("retry_count", 0) >= 2:
        return "end"

    match = re.search(
        r"score\W*(\d+(?:\.\d+)?)[\s*]*(?:/|out of)\s*10",
        state.get("critic", ""),
        re.IGNORECASE,
    )

    if match and float(match.group(1)) < 7:
        return "retry"
    return "end"


def increment_retry(state: ResearchState):
    return {
        "retry_count": state.get("retry_count", 0) + 1
    }


# ── BUILD GRAPH ──
def build_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("search", search_node)
    graph.add_node("reader", reader_node)
    graph.add_node("writer", writer_node)
    graph.add_node("critic", critic_node)
    graph.add_node("increment_retry", increment_retry)

    graph.set_entry_point("search")

    graph.add_edge("search", "reader")
    graph.add_edge("reader", "writer")
    graph.add_edge("writer", "critic")

    graph.add_conditional_edges(
        "critic",
        should_retry,
        {
            "retry": "increment_retry",
            "end": END
        }
    )

    graph.add_edge("increment_retry", "writer")

    return graph.compile()