"""Tests for Router Agent - intelligent query routing based on classification.

Task: 0001 Task 5.2 - Intelligent Routing System

This module follows TDD (RED → GREEN → REFACTOR):
- RED: Tests written first (this file)
- GREEN: Implementation in src/bhagavad_gita_chatbot/agents/router.py
- REFACTOR: Add defensive coding, type hints, error handling
"""

import pytest

from bhagavad_gita_chatbot.agents.models import QueryClassification
from bhagavad_gita_chatbot.agents.router import Router, RoutingDecision


class TestRoutingDecisionModel:
    """Test RoutingDecision Pydantic model structure."""

    def test_should_create_valid_routing_decision_when_all_fields_provided(self) -> None:
        """Test creating RoutingDecision with valid fields."""
        decision = RoutingDecision(
            next_node="retrieve_verses",
            retrieval_strategy="semantic_search",
            top_k=5,
            reasoning="Thematic query requires semantic search across multiple sources",
            confidence_threshold=0.7,
        )

        assert decision.next_node == "retrieve_verses"
        assert decision.retrieval_strategy == "semantic_search"
        assert decision.top_k == 5
        assert decision.reasoning.startswith("Thematic query")
        assert decision.confidence_threshold == 0.7

    def test_should_use_defaults_when_optional_fields_omitted(self) -> None:
        """Test that optional fields use default values."""
        decision = RoutingDecision(
            next_node="retrieve_verses",
            retrieval_strategy="exact_lookup",
            reasoning="Default test",
        )

        assert decision.top_k == 5  # Default
        assert decision.confidence_threshold == 0.7  # Default


class TestRouterBasicRouting:
    """Test basic routing decisions based on query type."""

    @pytest.fixture
    def router(self) -> Router:
        """Create Router instance for testing."""
        return Router()

    def test_should_route_to_exact_lookup_when_verse_lookup_type(self, router: Router) -> None:
        """Test routing to exact lookup for verse_lookup queries."""
        classification = QueryClassification(
            query_type="verse_lookup",
            confidence=0.95,
            reasoning="Query contains 'BG 2.47' reference",
            patterns_matched=["bg\\s+\\d+\\.\\d+"],
        )

        decision = router.route(classification)

        assert decision.next_node == "retrieve_verses"
        assert decision.retrieval_strategy == "exact_lookup"
        assert decision.top_k == 1  # Only need exact verse
        assert "verse_lookup" in decision.reasoning.lower()

    def test_should_route_to_semantic_search_when_thematic_type(self, router: Router) -> None:
        """Test routing to semantic search for thematic queries."""
        classification = QueryClassification(
            query_type="thematic",
            confidence=0.89,
            reasoning="Query asks about karma yoga theme",
            patterns_matched=["what is"],
        )

        decision = router.route(classification)

        assert decision.next_node == "retrieve_verses"
        assert decision.retrieval_strategy == "semantic_search"
        assert decision.top_k == 5  # Multiple relevant verses
        assert "thematic" in decision.reasoning.lower()

    def test_should_route_to_multi_source_when_philosophical_type(self, router: Router) -> None:
        """Test routing to multi-source retrieval for philosophical queries."""
        classification = QueryClassification(
            query_type="philosophical",
            confidence=0.92,
            reasoning="User seeks practical guidance on life situation",
            patterns_matched=["how do i"],
        )

        decision = router.route(classification)

        assert decision.next_node == "retrieve_verses"
        assert decision.retrieval_strategy == "multi_source"
        assert decision.top_k >= 7  # Need multiple perspectives (7-10 verses)
        assert "philosophical" in decision.reasoning.lower()


class TestRouterConfidenceHandling:
    """Test router behavior with different confidence levels."""

    @pytest.fixture
    def router(self) -> Router:
        """Create Router instance for testing."""
        return Router()

    def test_should_use_fallback_when_low_confidence_classification(self, router: Router) -> None:
        """Test fallback to semantic search when classification confidence is low."""
        classification = QueryClassification(
            query_type="thematic",
            confidence=0.45,  # Below default threshold (0.7)
            reasoning="Ambiguous query type",
        )

        decision = router.route(classification)

        # Low confidence should trigger fallback to safe semantic search
        assert decision.retrieval_strategy == "semantic_search"
        assert "fallback" in decision.reasoning.lower() or "low confidence" in decision.reasoning.lower()

    def test_should_trust_classification_when_high_confidence(self, router: Router) -> None:
        """Test that high confidence classifications are trusted."""
        classification = QueryClassification(
            query_type="verse_lookup",
            confidence=0.98,
            reasoning="Clear verse reference pattern",
            patterns_matched=["chapter\\s+\\d+.*verse\\s+\\d+"],
        )

        decision = router.route(classification)

        assert decision.retrieval_strategy == "exact_lookup"
        assert "verse_lookup" in decision.reasoning.lower()

    def test_should_adjust_threshold_when_custom_confidence_threshold_provided(self, router: Router) -> None:
        """Test that router respects custom confidence thresholds."""
        classification = QueryClassification(
            query_type="philosophical",
            confidence=0.65,  # Between 0.5 and 0.7
            reasoning="Moderate confidence classification",
        )

        # With default threshold (0.7), should fallback
        decision_default = router.route(classification)
        assert "fallback" in decision_default.reasoning.lower() or "low confidence" in decision_default.reasoning.lower()

        # With custom threshold (0.5), should trust classification
        router_custom = Router(confidence_threshold=0.5)
        decision_custom = router_custom.route(classification)
        assert decision_custom.retrieval_strategy == "multi_source"


class TestRouterLogging:
    """Test routing decision logging and monitoring."""

    @pytest.fixture
    def router(self) -> Router:
        """Create Router instance for testing."""
        return Router()

    def test_should_log_routing_decisions_for_monitoring(self, router: Router, caplog: pytest.LogCaptureFixture) -> None:
        """Test that routing decisions are logged for monitoring."""
        classification = QueryClassification(
            query_type="thematic",
            confidence=0.89,
            reasoning="Theme-based query",
        )

        with caplog.at_level("INFO"):
            _ = router.route(classification)

        # Check that routing decision was logged
        assert len(caplog.records) > 0
        log_messages = " ".join([record.message for record in caplog.records])
        assert "routing" in log_messages.lower() or "routed" in log_messages.lower()
        assert "thematic" in log_messages.lower()


class TestRouterEdgeCases:
    """Test router behavior with edge cases and error conditions."""

    @pytest.fixture
    def router(self) -> Router:
        """Create Router instance for testing."""
        return Router()

    def test_should_raise_error_when_classification_is_none(self, router: Router) -> None:
        """Test that router raises TypeError when classification is None."""
        with pytest.raises(TypeError, match="classification must be a QueryClassification"):
            router.route(None)  # type: ignore

    def test_should_raise_error_when_classification_wrong_type(self, router: Router) -> None:
        """Test that router raises TypeError when classification is wrong type."""
        with pytest.raises(TypeError, match="classification must be a QueryClassification"):
            router.route({"query_type": "thematic", "confidence": 0.9})  # type: ignore

    def test_should_handle_zero_confidence_gracefully(self, router: Router) -> None:
        """Test that router handles zero confidence classifications gracefully."""
        classification = QueryClassification(
            query_type="thematic",
            confidence=0.0,  # No confidence
            reasoning="Unknown query pattern",
        )

        decision = router.route(classification)

        # Should fallback to safe semantic search
        assert decision.retrieval_strategy == "semantic_search"
        assert decision.top_k >= 3  # At least a few results


class TestRouterCustomStrategies:
    """Test router with custom retrieval strategies."""

    def test_should_support_custom_top_k_per_strategy(self) -> None:
        """Test that router can be configured with custom top_k per strategy."""
        custom_config = {
            "verse_lookup": {"top_k": 2},  # Allow 2 verses for ambiguous references
            "thematic": {"top_k": 7},  # More verses for themes
            "philosophical": {"top_k": 10},  # Maximum verses for complex questions
        }
        router = Router(strategy_config=custom_config)

        # Verse lookup
        classification_verse = QueryClassification(
            query_type="verse_lookup",
            confidence=0.95,
            reasoning="Verse reference",
        )
        decision_verse = router.route(classification_verse)
        assert decision_verse.top_k == 2

        # Thematic
        classification_thematic = QueryClassification(
            query_type="thematic",
            confidence=0.89,
            reasoning="Theme query",
        )
        decision_thematic = router.route(classification_thematic)
        assert decision_thematic.top_k == 7

        # Philosophical
        classification_phil = QueryClassification(
            query_type="philosophical",
            confidence=0.92,
            reasoning="Life guidance",
        )
        decision_phil = router.route(classification_phil)
        assert decision_phil.top_k == 10


# Performance targets for monitoring
class TestRouterPerformance:
    """Test router performance characteristics."""

    @pytest.fixture
    def router(self) -> Router:
        """Create Router instance for testing."""
        return Router()

    def test_should_route_quickly_under_100ms(self, router: Router) -> None:
        """Test that routing decision is made quickly (<100ms)."""
        import time

        classification = QueryClassification(
            query_type="thematic",
            confidence=0.89,
            reasoning="Theme query",
        )

        start_time = time.time()
        decision = router.route(classification)
        elapsed_time = time.time() - start_time

        assert elapsed_time < 0.1  # 100ms
        assert decision.retrieval_strategy == "semantic_search"
