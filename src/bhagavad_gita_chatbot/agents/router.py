"""Router Agent for intelligent query routing based on classification.

Task: 0001 Task 5.2 - Intelligent Routing System

This module implements the Router Agent that directs queries to appropriate
retrieval strategies based on classification results.

Routing Logic:
- verse_lookup → exact_lookup (top_k=1)
- thematic → semantic_search (top_k=5)
- philosophical → multi_source (top_k=7-10)
- Low confidence → fallback to semantic_search
"""

import logging
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from bhagavad_gita_chatbot.agents.models import QueryClassification

logger = logging.getLogger(__name__)


class RoutingDecision(BaseModel):
    """Routing decision output from Router Agent.

    This model defines the next node to execute and retrieval parameters.

    Field Descriptions:
        next_node: Name of next LangGraph node to execute
        retrieval_strategy: Strategy to use for retrieval
            - "exact_lookup": Direct verse number lookup (verse_lookup queries)
            - "semantic_search": Vector similarity search (thematic queries)
            - "multi_source": Retrieve from multiple sources (philosophical queries)
        top_k: Number of verses to retrieve (1 for exact, 5 for semantic, 7-10 for multi)
        reasoning: Human-readable explanation of routing decision
        confidence_threshold: Minimum confidence for trusting classification (0.0-1.0)

    Example:
        {
            "next_node": "retrieve_verses",
            "retrieval_strategy": "semantic_search",
            "top_k": 5,
            "reasoning": "Thematic query requires semantic search across multiple sources",
            "confidence_threshold": 0.7
        }
    """

    next_node: Literal["retrieve_verses"] = Field(
        default="retrieve_verses",
        description="Next node to execute (currently always retrieve_verses)",
    )
    retrieval_strategy: Literal["exact_lookup", "semantic_search", "multi_source"] = Field(
        ..., description="Retrieval strategy to use"
    )
    top_k: int = Field(default=5, ge=1, le=20, description="Number of verses to retrieve (1-20)")
    reasoning: str = Field(..., description="Explanation of routing decision")
    confidence_threshold: float = Field(default=0.7, ge=0.0, le=1.0, description="Confidence threshold for routing")

    @field_validator("top_k")
    @classmethod
    def validate_top_k(cls, v: int) -> int:
        """Ensure top_k is within valid range."""
        if not 1 <= v <= 20:
            raise ValueError(f"top_k must be between 1 and 20, got: {v}")
        return v

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "next_node": "retrieve_verses",
                "retrieval_strategy": "semantic_search",
                "top_k": 5,
                "reasoning": "Thematic query requires semantic search",
                "confidence_threshold": 0.7,
            }
        }
    )


class Router:
    """Router Agent for directing queries to appropriate retrieval strategies.

    This agent analyzes classification results and determines:
    1. Which retrieval strategy to use (exact vs semantic vs multi-source)
    2. How many results to retrieve (top_k parameter)
    3. Whether to trust classification or fallback to safe default

    Performance targets:
    - Routing decision: <100ms
    - Accuracy: ≥95% correct routing decisions

    Usage:
        router = Router()
        classification = QueryClassification(query_type="thematic", confidence=0.89, reasoning="...")
        decision = router.route(classification)
        # decision.retrieval_strategy == "semantic_search"
        # decision.top_k == 5
    """

    def __init__(
        self,
        confidence_threshold: float = 0.7,
        strategy_config: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        """Initialize Router Agent.

        Args:
            confidence_threshold: Minimum confidence to trust classification (default: 0.7)
            strategy_config: Custom configuration per query type (optional)
                Format: {"verse_lookup": {"top_k": 1}, "thematic": {"top_k": 5}, ...}

        Raises:
            ValueError: If confidence_threshold not in range 0.0-1.0
        """
        # Step 1: Type checking
        if not isinstance(confidence_threshold, (int, float)):
            raise TypeError("confidence_threshold must be a number")

        # Step 2: Input validation
        if not (0.0 <= confidence_threshold <= 1.0):
            raise ValueError(f"confidence_threshold must be 0.0-1.0, got {confidence_threshold}")

        self.confidence_threshold = confidence_threshold

        # Default strategy configuration
        self.strategy_config = strategy_config or {
            "verse_lookup": {"retrieval_strategy": "exact_lookup", "top_k": 1},
            "thematic": {"retrieval_strategy": "semantic_search", "top_k": 5},
            "philosophical": {"retrieval_strategy": "multi_source", "top_k": 8},
        }

        logger.info(f"Router initialized with confidence_threshold={confidence_threshold}")

    def route(self, classification: QueryClassification) -> RoutingDecision:
        """Route query to appropriate retrieval strategy based on classification.

        Args:
            classification: QueryClassification result from Classifier Agent

        Returns:
            RoutingDecision with next_node, retrieval_strategy, top_k, and reasoning

        Raises:
            TypeError: If classification is not QueryClassification instance
        """
        # Step 1: Type checking (defensive)
        if not isinstance(classification, QueryClassification):
            raise TypeError(
                f"classification must be a QueryClassification instance, got {type(classification).__name__}"
            )

        # Step 2: Extract classification data
        query_type = classification.query_type
        confidence = classification.confidence

        # Step 3: Check confidence level - fallback if low
        if confidence < self.confidence_threshold:
            logger.warning(
                f"Low confidence classification ({confidence:.2f} < {self.confidence_threshold}), "
                f"falling back to semantic_search"
            )
            return RoutingDecision(
                next_node="retrieve_verses",
                retrieval_strategy="semantic_search",
                top_k=5,
                reasoning=f"Low confidence ({confidence:.2f}) - fallback to semantic search for safety",
                confidence_threshold=self.confidence_threshold,
            )

        # Step 4: Route based on query type
        config = self.strategy_config.get(query_type)
        if not config:
            # Unexpected query type - fallback to semantic search
            logger.warning(f"Unknown query_type '{query_type}', falling back to semantic_search")
            return RoutingDecision(
                next_node="retrieve_verses",
                retrieval_strategy="semantic_search",
                top_k=5,
                reasoning=f"Unknown query type '{query_type}' - fallback to semantic search",
                confidence_threshold=self.confidence_threshold,
            )

        # Extract with defaults for partial configs (handles custom strategy_config)
        retrieval_strategy = config.get("retrieval_strategy", "semantic_search")
        top_k = config.get("top_k", 5)

        # Step 5: Create routing decision with reasoning
        reasoning_map = {
            "verse_lookup": f"verse_lookup query (confidence: {confidence:.2f}) - using exact retrieval for specific verse",
            "thematic": f"thematic query (confidence: {confidence:.2f}) - using semantic search across multiple sources",
            "philosophical": f"philosophical query (confidence: {confidence:.2f}) - using multi-source retrieval for comprehensive answer",
        }

        reasoning = reasoning_map.get(query_type, f"Query type: {query_type} (confidence: {confidence:.2f})")

        # Step 6: Log routing decision for monitoring
        logger.info(
            f"Routed {query_type} query to {retrieval_strategy} (top_k={top_k}, confidence={confidence:.2f})"
        )

        # Step 7: Return routing decision
        return RoutingDecision(
            next_node="retrieve_verses",
            retrieval_strategy=retrieval_strategy,
            top_k=top_k,
            reasoning=reasoning,
            confidence_threshold=self.confidence_threshold,
        )


# Export all components
__all__ = [
    "Router",
    "RoutingDecision",
]
