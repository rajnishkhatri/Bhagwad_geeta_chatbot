"""Context Tracker for conversation history management.

Task: 0001 Task 5.3 - Context Tracking

This module implements conversation history tracking for multi-turn
conversations, enabling the chatbot to handle follow-up questions
that reference previous context.

Features:
- Sliding window of recent conversation turns (configurable max_messages)
- Context retrieval for LLM prompts
- Follow-up query detection
- Context summarization for long conversations
"""

import logging
import re
import time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

logger = logging.getLogger(__name__)


class ConversationTurn(BaseModel):
    """Single turn in a conversation (user query + assistant response).

    This model represents one complete interaction in the conversation history.

    Field Descriptions:
        query: User's query text
        response: Assistant's response text
        query_type: Type of query (verse_lookup, thematic, philosophical), optional
        timestamp: Unix timestamp when turn was added (auto-generated)

    Example:
        {
            "query": "What is karma yoga?",
            "response": "Karma yoga is the path of selfless action...",
            "query_type": "thematic",
            "timestamp": 1234567890.0
        }
    """

    query: str = Field(..., min_length=1, description="User query text")
    response: str = Field(..., min_length=1, description="Assistant response text")
    query_type: Literal["verse_lookup", "thematic", "philosophical"] | None = Field(
        default=None, description="Optional query type classification"
    )
    timestamp: float = Field(default_factory=time.time, description="Unix timestamp when turn was added")

    @field_validator("query", "response")
    @classmethod
    def validate_non_empty(cls, v: str) -> str:
        """Ensure query and response are not empty or whitespace-only."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty or whitespace-only")
        return v

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "What is karma yoga?",
                "response": "Karma yoga is the path of selfless action.",
                "query_type": "thematic",
                "timestamp": 1234567890.0,
            }
        }
    )


class ContextTracker:
    """Tracker for conversation history and context management.

    This class maintains a sliding window of recent conversation turns
    and provides methods for context retrieval, follow-up detection,
    and summarization.

    Performance targets:
    - add_turn(): <10ms
    - get_context(): <10ms for 50 messages
    - Memory: O(max_messages)

    Usage:
        tracker = ContextTracker(max_messages=10)
        tracker.add_turn("What is karma yoga?", "Karma yoga is...")
        tracker.add_turn("Tell me more", "In the Gita...")  # Follow-up

        context = tracker.get_context(window_size=5)  # Last 5 turns
        is_followup = tracker.is_followup_query("Tell me more")  # True
    """

    def __init__(self, max_messages: int = 10) -> None:
        """Initialize ContextTracker.

        Args:
            max_messages: Maximum number of conversation turns to keep (default: 10)

        Raises:
            ValueError: If max_messages is not positive
        """
        # Step 1: Type checking
        if not isinstance(max_messages, int):
            raise TypeError("max_messages must be an integer")

        # Step 2: Input validation
        if max_messages <= 0:
            raise ValueError(f"max_messages must be positive, got {max_messages}")

        self.max_messages = max_messages
        self.history: list[ConversationTurn] = []

        logger.info(f"ContextTracker initialized with max_messages={max_messages}")

    def add_turn(
        self,
        query: str,
        response: str,
        query_type: Literal["verse_lookup", "thematic", "philosophical"] | None = None,
    ) -> None:
        """Add a conversation turn to history.

        Args:
            query: User's query text
            response: Assistant's response text
            query_type: Optional query type classification

        Raises:
            ValueError: If query or response is empty
        """
        # Step 1: Input validation (defensive)
        if not query or not query.strip():
            raise ValueError("query cannot be empty")
        if not response or not response.strip():
            raise ValueError("response cannot be empty")

        # Step 2: Create conversation turn
        turn = ConversationTurn(
            query=query,
            response=response,
            query_type=query_type,
        )

        # Step 3: Add to history
        self.history.append(turn)

        # Step 4: Evict oldest if exceeds max_messages (sliding window)
        if len(self.history) > self.max_messages:
            evicted = self.history.pop(0)  # Remove oldest
            logger.debug(f"Evicted oldest turn (query: '{evicted.query[:50]}...')")

        logger.debug(f"Added turn to history (total: {len(self.history)} turns)")

    def get_context(self, window_size: int = 5) -> str:
        """Get formatted conversation context for LLM prompts.

        Args:
            window_size: Number of recent turns to include (default: 5)

        Returns:
            Formatted context string with User:/Assistant: prefixes
            Empty string if no history

        Example output:
            User: What is karma yoga?
            Assistant: Karma yoga is the path of selfless action...
            User: Tell me more
            Assistant: In the Bhagavad Gita, karma yoga...
        """
        # Step 1: Handle empty history
        if not self.history:
            return ""

        # Step 2: Get last N turns (sliding window)
        recent_turns = self.history[-window_size:]

        # Step 3: Format as conversation
        lines = []
        for turn in recent_turns:
            lines.append(f"User: {turn.query}")
            lines.append(f"Assistant: {turn.response}")

        # Step 4: Join with newlines
        context = "\n".join(lines)

        return context

    def get_last_query(self) -> str | None:
        """Get the most recent user query.

        Returns:
            Last query string, or None if no history
        """
        if not self.history:
            return None

        return self.history[-1].query

    def clear(self) -> None:
        """Clear all conversation history.

        This resets the tracker to an empty state, useful for starting
        a new conversation or session reset.
        """
        self.history.clear()
        logger.info("Conversation history cleared")

    def needs_summarization(self, max_length: int = 2000) -> bool:
        """Check if context exceeds length threshold and needs summarization.

        Args:
            max_length: Maximum character length before summarization (default: 2000)

        Returns:
            True if context length exceeds max_length, False otherwise
        """
        context = self.get_context(window_size=len(self.history))
        return len(context) > max_length

    def summarize_context(self, keep_messages: int = 3) -> str:
        """Summarize long conversation history (simple heuristic).

        This is a simple summarization that keeps the first N and last N messages,
        with a placeholder for the middle. Real LLM-based summarization can be
        added later.

        Args:
            keep_messages: Number of messages to keep from start and end (default: 3)

        Returns:
            Summarized context string
        """
        # Step 1: Handle short history (no summarization needed)
        if len(self.history) <= keep_messages * 2:
            return self.get_context()

        # Step 2: Get first N and last N turns
        first_turns = self.history[:keep_messages]
        last_turns = self.history[-keep_messages:]
        middle_count = len(self.history) - (keep_messages * 2)

        # Step 3: Format with summary placeholder
        lines = []

        # First N turns
        for turn in first_turns:
            lines.append(f"User: {turn.query}")
            lines.append(f"Assistant: {turn.response}")

        # Summary placeholder
        lines.append(f"\n[... {middle_count} earlier messages summarized ...]\n")

        # Last N turns
        for turn in last_turns:
            lines.append(f"User: {turn.query}")
            lines.append(f"Assistant: {turn.response}")

        return "\n".join(lines)

    def is_followup_query(self, query: str) -> bool:
        """Detect if query is a follow-up that references previous context.

        Detection heuristics:
        - Contains pronouns: "it", "this", "that", "they"
        - Short queries (<20 chars): "Why?", "How so?", "Examples?"
        - Starts with continuation words: "And", "Also", "But"

        Args:
            query: User query to analyze

        Returns:
            True if likely a follow-up query, False otherwise
        """
        # Step 1: No history = can't be a follow-up
        if not self.history:
            return False

        # Step 2: Check for pronouns (case-insensitive)
        query_lower = query.lower()
        pronouns = ["it", "this", "that", "they", "them", "those", "these"]
        if any(re.search(rf"\b{pronoun}\b", query_lower) for pronoun in pronouns):
            return True

        # Step 3: Check for short queries (likely follow-ups)
        if len(query.strip()) < 20 and query.strip().endswith("?"):
            return True

        # Step 4: Check for continuation words
        continuation_words = ["and", "also", "but", "however", "furthermore", "moreover"]
        query_first_word = query.strip().split()[0].lower() if query.strip() else ""
        if query_first_word in continuation_words:
            return True

        # Step 5: Default to standalone query
        return False


# Export all components
__all__ = [
    "ContextTracker",
    "ConversationTurn",
]
