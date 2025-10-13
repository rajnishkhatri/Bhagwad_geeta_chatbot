"""State definitions for LangGraph multi-agent orchestration."""

from typing import Literal

from langchain_core.messages import BaseMessage
from typing_extensions import TypedDict


class ChatbotState(TypedDict, total=False):
    """State for Bhagavad Gita chatbot workflow.

    Using total=False allows optional fields.
    """

    # Input
    messages: list[BaseMessage]
    query: str
    language: Literal["en", "hi", "sa"]

    # Classification
    query_type: Literal["verse_lookup", "thematic", "philosophical"]
    classification_confidence: float
    classification_reasoning: str

    # Retrieval
    retrieved_verses: list[dict]
    verse_count: int

    # Synthesis
    response_text: str
    citations: list[str]

    # Validation
    hallucination_detected: bool
    confidence_score: float
    validation_passed: bool
