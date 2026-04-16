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
    retry_count = state.get("retry_count", 0)

    combined = f"""
SEARCH:
{state['search']}

DETAIL:
{state['reader']}
"""

    report = writer_chain_fn(state["topic"], combined)

    return {
        "writer": report,
        "retry_count": retry_count
    }


def critic_node(state: ResearchState):
    feedback = critic_chain_fn(state["writer"])

    return {
        "critic": feedback
    }


# ── RETRY LOGIC ──
def should_retry(state: ResearchState):
    retry_count = state.get("retry_count", 0)

    if retry_count >= 2:
        return "end"

    try:
        critic_text = state.get("critic", "")

        if "Score:" not in critic_text:
            return "end"

        score = int(critic_text.split("Score:")[1].split("/")[0].strip())

        if score < 7:
            return "retry"
        return "end"

    except Exception:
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