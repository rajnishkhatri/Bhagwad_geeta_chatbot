"""Query classification with regex patterns and LLM fallback."""

import logging
import re
from typing import Optional

from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI

from bhagavad_gita_chatbot.agents.models import QueryClassification
from bhagavad_gita_chatbot.core.config import Settings

logger = logging.getLogger(__name__)


class QueryClassifier:
    """Classifies user queries into verse_lookup, thematic, or philosophical categories.

    Uses a two-stage approach:
    1. Fast regex-based classification (reused from evaluation module)
    2. LLM-based fallback for ambiguous queries

    Performance targets:
    - Regex: <100ms
    - LLM fallback: <2s
    - Accuracy: ≥90%
    """

    # Regex patterns ported from evaluation/models.py:46-78
    VERSE_PATTERNS = [
        r"show me.*chapter.*verse",
        r"what does.*chapter.*verse.*say",
        r"chapter\s+\d+.*verse\s+\d+",
        r"verse\s+\d+.*chapter\s+\d+",
        r"bg\s+\d+\.\d+",
        r"bhagavad gita\s+\d+\.\d+",
    ]

    PHILOSOPHICAL_PATTERNS = [
        r"how (do|can|should) i",
        r"what should i do",
        r"help me (with|understand)",
        r"guide me",
        r"i am (confused|struggling|facing)",
        r"dealing with",
    ]

    THEMATIC_PATTERNS = [
        r"what is",
        r"explain",
        r"tell me about",
        r"concept of",
        r"meaning of",
        r"definition of",
    ]

    def __init__(self, llm: Optional[ChatAnthropic] = None, confidence_threshold: float = 0.7):
        """Initialize query classifier.

        Args:
            llm: LLM for fallback classification (optional, uses default if None)
            confidence_threshold: Minimum confidence for regex classification (default: 0.7)
        """
        self.confidence_threshold = confidence_threshold
        settings = Settings()

        if llm is None:
            # Use default LLM from config
            if settings.llm_provider == "anthropic":
                llm = ChatAnthropic(
                    model=settings.anthropic_model,
                    temperature=0.0,  # Deterministic for classification
                )
            else:  # openai
                llm = ChatOpenAI(
                    model=settings.openai_model,
                    temperature=0.0,  # Deterministic for classification
                )

        self.llm = llm
        self.structured_llm = llm.with_structured_output(QueryClassification)

        model_name = getattr(llm, "model", None) or getattr(llm, "model_name", "unknown")
        logger.info(f"QueryClassifier initialized with model={model_name}, threshold={confidence_threshold}")

    def classify_regex(self, query: str) -> QueryClassification:
        """Classify query using regex patterns.

        Args:
            query: User query text

        Returns:
            QueryClassification with confidence based on pattern match strength
        """
        # Handle empty queries gracefully (return low-confidence thematic)
        if not query or not query.strip():
            logger.warning("Empty or whitespace-only query provided")
            return QueryClassification(
                query_type="thematic",
                confidence=0.0,
                reasoning="Empty query provided, defaulting to thematic with zero confidence",
                patterns_matched=[],
            )

        query_lower = query.lower()
        patterns_matched = []

        # Check verse lookup patterns (highest priority)
        for pattern in self.VERSE_PATTERNS:
            if re.search(pattern, query_lower):
                patterns_matched.append(pattern)
                # Exact verse references get highest confidence
                confidence = 1.0 if re.search(r"(bg\s+\d+\.\d+|chapter\s+\d+.*verse\s+\d+)", query_lower) else 0.9
                return QueryClassification(
                    query_type="verse_lookup",
                    confidence=confidence,
                    reasoning=f"Query matches verse lookup pattern: {pattern}",
                    patterns_matched=patterns_matched,
                )

        # Check philosophical patterns
        for pattern in self.PHILOSOPHICAL_PATTERNS:
            if re.search(pattern, query_lower):
                patterns_matched.append(pattern)
                return QueryClassification(
                    query_type="philosophical",
                    confidence=0.85,
                    reasoning=f"Query matches philosophical pattern: {pattern}",
                    patterns_matched=patterns_matched,
                )

        # Check thematic patterns (lowest priority)
        for pattern in self.THEMATIC_PATTERNS:
            if re.search(pattern, query_lower):
                patterns_matched.append(pattern)
                return QueryClassification(
                    query_type="thematic",
                    confidence=0.8,
                    reasoning=f"Query matches thematic pattern: {pattern}",
                    patterns_matched=patterns_matched,
                )

        # No patterns matched - low confidence classification
        # Default to thematic for concept-based questions
        return QueryClassification(
            query_type="thematic",
            confidence=0.5,
            reasoning="No regex patterns matched, defaulting to thematic with low confidence",
            patterns_matched=[],
        )

    def classify_llm(self, query: str) -> QueryClassification:
        """Classify query using LLM with structured output.

        Args:
            query: User query text

        Returns:
            QueryClassification from LLM
        """
        # Handle empty queries gracefully
        if not query or not query.strip():
            logger.warning("Empty or whitespace-only query provided to LLM classifier")
            return QueryClassification(
                query_type="thematic",
                confidence=0.0,
                reasoning="Empty query provided, defaulting to thematic with zero confidence",
                patterns_matched=[],
            )

        logger.info(f"Using LLM classification for query: {query[:50]}...")

        prompt = f"""Classify the following query about the Bhagavad Gita into one of three categories:

1. **verse_lookup**: User wants a specific verse or chapter content
   - Examples: "Show me chapter 2 verse 47", "What does BG 3.19 say?"

2. **thematic**: User wants to understand a concept or teaching
   - Examples: "Explain karma yoga", "What is the concept of dharma?"

3. **philosophical**: User seeks practical guidance or personal application
   - Examples: "How should I deal with anxiety?", "Guide me on making difficult decisions"

Query: {query}

Provide your classification with confidence (0.0-1.0) and reasoning."""

        result = self.structured_llm.invoke(prompt)
        logger.info(f"LLM classified as {result.query_type} (confidence: {result.confidence})")
        return result

    def classify(self, query: str, use_llm_fallback: bool = True) -> QueryClassification:
        """Classify query using regex first, then LLM fallback if needed.

        Args:
            query: User query text
            use_llm_fallback: Whether to use LLM for low-confidence regex results

        Returns:
            QueryClassification with highest confidence
        """
        # Try regex classification first
        regex_result = self.classify_regex(query)

        # If confidence is high enough, return regex result
        if regex_result.confidence >= self.confidence_threshold:
            logger.info(f"Regex classification: {regex_result.query_type} (confidence: {regex_result.confidence})")
            return regex_result

        # Low confidence - use LLM fallback if enabled
        if use_llm_fallback:
            logger.info(
                f"Regex confidence {regex_result.confidence} below threshold "
                f"{self.confidence_threshold}, using LLM fallback"
            )
            return self.classify_llm(query)

        # LLM fallback disabled, return regex result
        logger.warning(
            f"Regex confidence {regex_result.confidence} below threshold, "
            f"but LLM fallback disabled. Returning low-confidence result."
        )
        return regex_result
