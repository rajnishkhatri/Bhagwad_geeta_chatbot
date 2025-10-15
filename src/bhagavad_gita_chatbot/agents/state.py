"""State definitions for LangGraph multi-agent orchestration.

Task: 0001 Task 5.4 - Enhanced LangGraph Workflow
Updated to include routing decisions and conversation context.
"""

from typing import Any, Literal

from langchain_core.messages import BaseMessage
from typing_extensions import TypedDict


class ChatbotState(TypedDict, total=False):
    """State for Bhagavad Gita chatbot workflow.

    Using total=False allows optional fields.

    New fields added in Task 5.4:
    - routing_decision: Router's decision (strategy, top_k, reasoning)
    - conversation_context: Recent conversation history for follow-ups
    - is_followup: Whether query is a follow-up to previous conversation
    """

    # Input
    messages: list[BaseMessage]
    query: str
    language: Literal["en", "hi", "sa"]

    # Classification (Task 5.1)
    query_type: Literal["verse_lookup", "thematic", "philosophical"]
    classification_confidence: float
    classification_reasoning: str

    # Routing (Task 5.2)
    routing_decision: dict[str, Any]  # RoutingDecision as dict

    # Context Tracking (Task 5.3)
    conversation_context: str  # Formatted conversation history
    is_followup: bool  # Whether this is a follow-up query

    # Retrieval (Task 4.0)
    retrieved_verses: list[dict]
    verse_count: int

    # Synthesis (Task 6.0 - future)
    response_text: str
    citations: list[str]

    # Validation (Task 7.0 - future)
    hallucination_detected: bool
    confidence_score: float
    validation_passed: bool
