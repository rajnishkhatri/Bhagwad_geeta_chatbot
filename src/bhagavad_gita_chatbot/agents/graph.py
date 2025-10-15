"""LangGraph multi-agent orchestration for Bhagavad Gita chatbot.

Task: 0001 Task 5.4 - Enhanced LangGraph Workflow
Integrated Router (5.2) and ContextTracker (5.3) into workflow.
"""

from typing import Annotated

from langchain_core.messages import BaseMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langsmith import traceable

from bhagavad_gita_chatbot.agents.classifier import QueryClassifier
from bhagavad_gita_chatbot.agents.context_tracker import ContextTracker
from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent
from bhagavad_gita_chatbot.agents.router import Router
from bhagavad_gita_chatbot.agents.state import ChatbotState

# Global context tracker instance (persists across graph executions)
# In production, this would be session-specific
_context_tracker = ContextTracker(max_messages=10)


class GraphState(ChatbotState):
    """Extended state with message handling annotation."""

    messages: Annotated[list[BaseMessage], add_messages]


@traceable(name="enrich_with_context_node", run_type="chain")
def enrich_with_context_node(state: GraphState) -> GraphState:
    """Enrich query with conversation context for follow-up detection.

    Args:
        state: Current graph state

    Returns:
        Updated state with conversation_context and is_followup fields
    """
    # Get last user message
    if not state.get("messages"):
        return {}

    last_message = state["messages"][-1]
    query = last_message.content

    # Get conversation context from tracker
    context = _context_tracker.get_context(window_size=5)
    is_followup = _context_tracker.is_followup_query(query)

    return {
        "query": query,
        "conversation_context": context,
        "is_followup": is_followup,
    }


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


@traceable(name="route_based_on_type", run_type="chain")
def route_based_on_type(state: GraphState) -> str:
    """Route to appropriate node based on query type using Router Agent.

    Args:
        state: Current graph state

    Returns:
        Name of next node to execute

    Raises:
        ValueError: If query_type not in state
    """
    # Step 1: Validate state
    if not state.get("query_type"):
        raise ValueError("query_type not found in state - classification must run first")

    # Step 2: Create classification result from state for Router
    from bhagavad_gita_chatbot.agents.models import QueryClassification

    classification = QueryClassification(
        query_type=state["query_type"],
        confidence=state.get("classification_confidence", 0.0),
        reasoning=state.get("classification_reasoning", "No reasoning provided"),
    )

    # Step 3: Use Router to determine next node
    router = Router()
    decision = router.route(classification)

    # Step 4: Store routing decision in state for metrics/debugging
    state["routing_decision"] = decision.model_dump()  # Store as dict

    # Step 5: Return next node (currently always "retrieve_verses")
    return decision.next_node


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

    # Get routing decision for retrieval parameters
    routing_decision = state.get("routing_decision", {})
    top_k = routing_decision.get("top_k", 5)
    # Note: retrieval_strategy available for future use but not needed by RetrievalAgent yet

    # Retrieve verses using parameters from Router
    query = state["query"]
    query_type = state["query_type"]

    verses = retrieval_agent.retrieve(
        query=query,
        query_type=query_type,
        top_k=top_k,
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
    # TODO: Implement actual synthesis in Task 6.0
    # This is a placeholder that will be replaced with real Synthesis Agent

    query_type = state.get("query_type", "unknown")
    confidence = state.get("classification_confidence", 0.0)
    is_followup = state.get("is_followup", False)
    verse_count = state.get("verse_count", 0)

    response = f"""Query Classification Results:
- Type: {query_type}
- Confidence: {confidence:.2f}
- Reasoning: {state.get("classification_reasoning", "N/A")}
- Follow-up: {"Yes" if is_followup else "No"}
- Retrieved Verses: {verse_count}

[Placeholder: Synthesis Agent will be implemented in Task 6.0]
"""

    return {
        "response_text": response,
        "citations": [],
    }


@traceable(name="store_in_context_node", run_type="chain")
def store_in_context_node(state: GraphState) -> GraphState:
    """Store query and response in conversation context for future turns.

    Args:
        state: Current graph state with query and response_text

    Returns:
        Empty dict (context stored in global tracker)
    """
    # Add turn to context tracker
    query = state.get("query", "")
    response = state.get("response_text", "")
    query_type = state.get("query_type")

    if query and response:
        _context_tracker.add_turn(query, response, query_type)

    return {}


def create_chatbot_graph():
    """Create and compile the chatbot StateGraph.

    Enhanced workflow (Task 5.4):
    START → enrich_context → classify → route → retrieve → synthesize → store_context → END

    Returns:
        Compiled StateGraph for LangGraph Platform
    """
    # Create graph
    workflow = StateGraph(GraphState)

    # Add nodes (Task 5.4: Added context enrichment and storage)
    workflow.add_node("enrich_context", enrich_with_context_node)  # NEW: Task 5.3
    workflow.add_node("classify_query", classify_query_node)
    workflow.add_node("retrieve_verses", retrieve_verses_node)
    workflow.add_node("synthesize_response", synthesize_response_node)
    workflow.add_node("store_context", store_in_context_node)  # NEW: Task 5.3

    # Add edges
    workflow.add_edge(START, "enrich_context")  # CHANGED: Start with context
    workflow.add_edge("enrich_context", "classify_query")  # NEW
    workflow.add_conditional_edges(
        "classify_query",
        route_based_on_type,  # Uses Router (Task 5.2)
        {
            "retrieve_verses": "retrieve_verses",
        },
    )
    workflow.add_edge("retrieve_verses", "synthesize_response")
    workflow.add_edge("synthesize_response", "store_context")  # NEW: Store before END
    workflow.add_edge("store_context", END)  # CHANGED: End after storing

    # Compile without checkpointer - LangGraph Platform handles persistence
    return workflow.compile()


# Create the graph (for export by LangGraph Platform)
graph = create_chatbot_graph()
