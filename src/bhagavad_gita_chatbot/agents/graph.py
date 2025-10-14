"""LangGraph multi-agent orchestration for Bhagavad Gita chatbot."""

from typing import Annotated

from langchain_core.messages import BaseMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langsmith import traceable

from bhagavad_gita_chatbot.agents.classifier import QueryClassifier
from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent
from bhagavad_gita_chatbot.agents.state import ChatbotState


class GraphState(ChatbotState):
    """Extended state with message handling annotation."""

    messages: Annotated[list[BaseMessage], add_messages]


@traceable(name="classify_query_node", run_type="chain")
def classify_query_node(state: GraphState) -> GraphState:
    """Classify user query using QueryClassifier.

    Args:
        state: Current graph state

    Returns:
        Updated state with classification results

    Raises:
        ValueError: If messages list is empty
    """
    classifier = QueryClassifier()

    # Get last user message
    if not state.get("messages"):
        raise ValueError("Cannot classify query: messages list is empty")

    last_message = state["messages"][-1]
    query = last_message.content

    # Classify
    result = classifier.classify(query, use_llm_fallback=True)

    # Update state
    return {
        "query": query,
        "query_type": result.query_type,
        "classification_confidence": result.confidence,
        "classification_reasoning": result.reasoning,
    }


def route_based_on_type(state: GraphState) -> str:
    """Route to appropriate node based on query type.

    Args:
        state: Current graph state

    Returns:
        Name of next node to execute
    """
    # For now, all routes go to retrieve_verses
    # Will be expanded with Router agent implementation
    return "retrieve_verses"


@traceable(name="retrieve_verses_node", run_type="retriever")
def retrieve_verses_node(state: GraphState) -> GraphState:
    """Retrieve relevant verses from vector database using RetrievalAgent.

    Args:
        state: Current graph state

    Returns:
        Updated state with retrieved verses

    Raises:
        ValueError: If query or query_type not in state
    """
    # Validate state
    if not state.get("query"):
        raise ValueError("query not found in state")
    if not state.get("query_type"):
        raise ValueError("query_type not found in state")

    # Initialize retrieval agent
    retrieval_agent = RetrievalAgent()

    # Retrieve verses
    query = state["query"]
    query_type = state["query_type"]

    verses = retrieval_agent.retrieve(
        query=query,
        query_type=query_type,
        top_k=5,
        similarity_threshold=0.7,  # Filter low-quality results
    )

    # Update state
    return {
        "retrieved_verses": verses,
        "verse_count": len(verses),
    }


@traceable(name="synthesize_response_node", run_type="chain")
def synthesize_response_node(state: GraphState) -> GraphState:
    """Synthesize response from retrieved verses.

    Args:
        state: Current graph state

    Returns:
        Updated state with synthesized response
    """
    # TODO: Implement actual synthesis in Phase 3
    # This is a placeholder that will be replaced with real Synthesis Agent

    query_type = state.get("query_type", "unknown")
    confidence = state.get("classification_confidence", 0.0)

    response = f"""Query Classification Results:
- Type: {query_type}
- Confidence: {confidence:.2f}
- Reasoning: {state.get("classification_reasoning", "N/A")}

[Placeholder: Verse retrieval and synthesis will be implemented in Phase 3]
"""

    return {
        "response_text": response,
        "citations": [],
    }


def create_chatbot_graph():
    """Create and compile the chatbot StateGraph.

    Returns:
        Compiled StateGraph for LangGraph Platform
    """
    # Create graph
    workflow = StateGraph(GraphState)

    # Add nodes
    workflow.add_node("classify_query", classify_query_node)
    workflow.add_node("retrieve_verses", retrieve_verses_node)
    workflow.add_node("synthesize_response", synthesize_response_node)

    # Add edges
    workflow.add_edge(START, "classify_query")
    workflow.add_conditional_edges(
        "classify_query",
        route_based_on_type,
        {
            "retrieve_verses": "retrieve_verses",
        },
    )
    workflow.add_edge("retrieve_verses", "synthesize_response")
    workflow.add_edge("synthesize_response", END)

    # Compile without checkpointer - LangGraph Platform handles persistence
    return workflow.compile()


# Create the graph (for export by LangGraph Platform)
graph = create_chatbot_graph()
