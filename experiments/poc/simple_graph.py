"""Simple LangGraph workflow for POC testing."""

import asyncio
import time
from typing import TypedDict

from langgraph.graph import END, StateGraph


# State schema
class SimpleState(TypedDict):
    """Simple state for POC workflow."""

    query: str
    node_a_result: str
    node_b_result: str
    execution_time: float


# Node implementations
async def node_a(state: SimpleState) -> dict[str, str]:
    """First node: Process query with defensive validation.

    Args:
        state: SimpleState with query field

    Returns:
        Dict with node_a_result field

    Raises:
        KeyError: If query field is missing
        TypeError: If query is not a string
        ValueError: If query is empty string
    """
    # Defensive: Check required field exists
    if "query" not in state:
        raise KeyError("query")

    query = state["query"]

    # Defensive: Type validation
    if not isinstance(query, str):
        raise TypeError("query must be a string")

    # Defensive: Value validation
    if not query or query.strip() == "":
        raise ValueError("query cannot be empty")

    print(f"[Node A] Processing: {query}")
    await asyncio.sleep(0.5)  # Simulate work

    return {"node_a_result": f"Processed: {query}"}


async def node_b(state: SimpleState) -> dict[str, str]:
    """Second node: Enhance result with defensive validation.

    Args:
        state: SimpleState with node_a_result field

    Returns:
        Dict with node_b_result field

    Raises:
        KeyError: If node_a_result field is missing
        ValueError: If node_a_result is empty string
    """
    # Defensive: Check required field exists
    if "node_a_result" not in state:
        raise KeyError("node_a_result")

    node_a_result = state["node_a_result"]

    # Defensive: Value validation
    if not node_a_result or node_a_result.strip() == "":
        raise ValueError("node_a_result cannot be empty")

    print(f"[Node B] Enhancing: {node_a_result}")
    await asyncio.sleep(0.5)  # Simulate work

    return {"node_b_result": f"Enhanced: {node_a_result}"}


# Build workflow
def create_simple_workflow() -> StateGraph:
    """Create simple 2-node workflow.

    Returns:
        Compiled StateGraph workflow
    """
    workflow = StateGraph(SimpleState)

    # Add nodes
    workflow.add_node("node_a", node_a)
    workflow.add_node("node_b", node_b)

    # Add edges
    workflow.set_entry_point("node_a")
    workflow.add_edge("node_a", "node_b")
    workflow.add_edge("node_b", END)

    return workflow.compile()


# Test function
async def test_workflow() -> None:
    """Test workflow execution with defensive error handling."""
    try:
        workflow = create_simple_workflow()
    except Exception as e:
        print(f"❌ Error creating workflow: {e}")
        raise

    input_state = {
        "query": "test query",
        "node_a_result": "",
        "node_b_result": "",
        "execution_time": 0,
    }

    try:
        print("=" * 80)
        print("=== Testing ainvoke() ===")
        print("=" * 80)
        start = time.time()
        result = await workflow.ainvoke(input_state)
        elapsed = time.time() - start
        print(f"\nResult: {result}")
        print(f"Time: {elapsed:.2f}s")
    except (ValueError, TypeError, KeyError) as e:
        print(f"❌ Error in ainvoke: {e}")
        raise

    try:
        print("\n" + "=" * 80)
        print("=== Testing astream() ===")
        print("=" * 80)
        start = time.time()
        async for event in workflow.astream(input_state):
            event_time = time.time() - start
            print(f"[{event_time:.2f}s] Event: {event}")
        elapsed = time.time() - start
        print(f"\nTotal time: {elapsed:.2f}s")
        print("=" * 80)
    except (ValueError, TypeError, KeyError) as e:
        print(f"❌ Error in astream: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(test_workflow())
