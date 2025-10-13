"""Mock LLM implementation for testing without API calls.

This module provides mock implementations of LangChain LLM components
for fast, deterministic unit testing without requiring API keys.
"""

from typing import Any, Dict, List, Optional
from unittest.mock import MagicMock

from pydantic import BaseModel

from bhagavad_gita_chatbot.agents.models import QueryClassification


class MockChatAnthropic:
    """Mock ChatAnthropic for testing without API calls.

    Provides predefined responses for common test queries to enable
    fast, deterministic unit testing of LLM-based classification.
    """

    def __init__(self, model: str = "claude-3-5-sonnet-20250219", temperature: float = 0.0, **kwargs):
        """Initialize mock LLM.

        Args:
            model: Model name (ignored in mock)
            temperature: Temperature setting (ignored in mock)
            **kwargs: Additional arguments (ignored in mock)
        """
        self.model = model
        self.temperature = temperature

        # Predefined responses for common test queries
        self._responses: Dict[str, QueryClassification] = {
            "tell me how to find inner peace": QueryClassification(
                query_type="philosophical",
                confidence=0.92,
                reasoning="Query seeks practical guidance for personal well-being and spiritual growth",
                patterns_matched=[],
            ),
            "i want to read the verse about doing your duty without attachment": QueryClassification(
                query_type="verse_lookup",
                confidence=0.88,
                reasoning="User wants a specific verse (likely BG 2.47 about karma without attachment)",
                patterns_matched=[],
            ),
            "explain karma": QueryClassification(
                query_type="thematic",
                confidence=0.95,
                reasoning="Query seeks conceptual understanding of karma yoga teaching",
                patterns_matched=[],
            ),
            "how should i deal with anxiety?": QueryClassification(
                query_type="philosophical",
                confidence=0.93,
                reasoning="User seeks practical guidance for dealing with emotions",
                patterns_matched=[],
            ),
            "what is dharma?": QueryClassification(
                query_type="thematic",
                confidence=0.96,
                reasoning="Query seeks conceptual explanation of dharma",
                patterns_matched=[],
            ),
            "help me with life purpose": QueryClassification(
                query_type="philosophical",
                confidence=0.89,
                reasoning="User seeks practical guidance for life direction",
                patterns_matched=[],
            ),
            "explain the concept of attachment": QueryClassification(
                query_type="thematic",
                confidence=0.94,
                reasoning="Query seeks conceptual understanding of attachment",
                patterns_matched=[],
            ),
        }

        # Default response for unknown queries
        self._default_response = QueryClassification(
            query_type="thematic",
            confidence=0.75,
            reasoning="Default classification for unknown query",
            patterns_matched=[],
        )

    def with_structured_output(self, schema: type[BaseModel]) -> "MockStructuredLLM":
        """Return mock LLM with structured output.

        Args:
            schema: Pydantic model class for structured output

        Returns:
            Mock LLM that returns structured output matching schema
        """
        return MockStructuredLLM(self._responses, self._default_response, schema)

    def invoke(self, prompt: str) -> str:
        """Mock LLM invocation (returns string).

        Args:
            prompt: Input prompt

        Returns:
            Mock response string
        """
        return "Mock LLM response"


class MockStructuredLLM:
    """Mock structured LLM that returns Pydantic models.

    Simulates LangChain's with_structured_output() behavior for testing.
    """

    def __init__(
        self,
        responses: Dict[str, QueryClassification],
        default_response: QueryClassification,
        schema: type[BaseModel],
    ):
        """Initialize mock structured LLM.

        Args:
            responses: Predefined responses mapping queries to classifications
            default_response: Default response for unknown queries
            schema: Pydantic model schema (QueryClassification)
        """
        self._responses = responses
        self._default_response = default_response
        self._schema = schema

    def invoke(self, prompt: str) -> QueryClassification:
        """Return mock structured output for prompt.

        Args:
            prompt: Input prompt containing query

        Returns:
            QueryClassification based on predefined responses
        """
        # Extract query from prompt (it's embedded in the prompt text)
        # Look for "Query: " pattern
        if "Query: " in prompt:
            query = prompt.split("Query: ")[1].split("\n")[0].strip().lower()
        else:
            query = prompt.lower()

        # Return predefined response or default
        return self._responses.get(query, self._default_response)


def create_mock_llm(**kwargs) -> MockChatAnthropic:
    """Factory function to create mock LLM.

    Args:
        **kwargs: Arguments passed to MockChatAnthropic

    Returns:
        Configured mock LLM instance
    """
    return MockChatAnthropic(**kwargs)


def create_mock_response(
    query_type: str = "thematic",
    confidence: float = 0.85,
    reasoning: str = "Mock classification reasoning",
    patterns_matched: Optional[List[str]] = None,
) -> QueryClassification:
    """Create a mock QueryClassification response.

    Args:
        query_type: Type of query (verse_lookup, thematic, philosophical)
        confidence: Confidence score (0.0-1.0)
        reasoning: Classification reasoning
        patterns_matched: Matched regex patterns (empty for LLM)

    Returns:
        QueryClassification instance with specified values
    """
    if patterns_matched is None:
        patterns_matched = []

    return QueryClassification(
        query_type=query_type,  # type: ignore
        confidence=confidence,
        reasoning=reasoning,
        patterns_matched=patterns_matched,
    )
