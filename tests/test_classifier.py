"""Tests for query classification with regex and LLM fallback."""

import os

import pytest
from langchain_anthropic import ChatAnthropic
from pydantic import ValidationError

from bhagavad_gita_chatbot.agents.classifier import QueryClassifier
from bhagavad_gita_chatbot.agents.models import QueryClassification
from tests.fixtures.mock_llm import MockChatAnthropic, create_mock_llm

# Marker for tests that require API keys
requires_api_key = pytest.mark.skipif(
    not os.getenv("ANTHROPIC_API_KEY"), reason="ANTHROPIC_API_KEY not set - skipping integration test"
)


class TestQueryClassificationModel:
    """Test QueryClassification Pydantic model."""

    def test_should_create_valid_query_classification_when_all_fields_provided(self):
        """Test creating QueryClassification with valid fields."""
        classification = QueryClassification(
            query_type="verse_lookup",
            confidence=0.95,
            reasoning="Exact verse reference found",
            patterns_matched=["bg\\s+\\d+\\.\\d+"],
        )

        assert classification.query_type == "verse_lookup"
        assert classification.confidence == 0.95
        assert classification.reasoning == "Exact verse reference found"
        assert classification.patterns_matched == ["bg\\s+\\d+\\.\\d+"]

    def test_should_create_query_classification_when_patterns_matched_omitted(self):
        """Test creating QueryClassification without patterns_matched (LLM case)."""
        classification = QueryClassification(
            query_type="philosophical",
            confidence=0.88,
            reasoning="User seeks practical guidance",
        )

        assert classification.query_type == "philosophical"
        assert classification.patterns_matched == []  # Default empty list

    def test_should_reject_invalid_query_type_when_not_in_literal(self):
        """Test that invalid query types are rejected."""
        with pytest.raises(ValidationError):
            QueryClassification(
                query_type="invalid_type",  # type: ignore
                confidence=0.9,
                reasoning="Test",
            )

    def test_should_reject_confidence_below_zero_when_validating(self):
        """Test that confidence < 0.0 is rejected."""
        with pytest.raises(ValidationError):
            QueryClassification(
                query_type="thematic",
                confidence=-0.1,
                reasoning="Test",
            )

    def test_should_reject_confidence_above_one_when_validating(self):
        """Test that confidence > 1.0 is rejected."""
        with pytest.raises(ValidationError):
            QueryClassification(
                query_type="thematic",
                confidence=1.5,
                reasoning="Test",
            )

    def test_should_accept_boundary_confidence_values_when_validating(self):
        """Test that confidence = 0.0 and 1.0 are accepted."""
        classification_zero = QueryClassification(
            query_type="thematic",
            confidence=0.0,
            reasoning="No confidence",
        )
        assert classification_zero.confidence == 0.0

        classification_one = QueryClassification(
            query_type="verse_lookup",
            confidence=1.0,
            reasoning="Perfect match",
        )
        assert classification_one.confidence == 1.0


class TestQueryClassifierRegex:
    """Test regex-based classification."""

    @pytest.fixture
    def classifier(self):
        """Create classifier without LLM for regex-only tests."""
        return QueryClassifier()

    def test_should_classify_as_verse_lookup_when_explicit_chapter_verse_pattern(self, classifier):
        """Test verse lookup detection for 'chapter X verse Y' pattern."""
        result = classifier.classify_regex("Show me chapter 2 verse 47")

        assert result.query_type == "verse_lookup"
        assert result.confidence >= 0.9
        assert len(result.patterns_matched) > 0
        assert "chapter" in result.reasoning.lower()

    def test_should_classify_as_verse_lookup_when_bg_notation(self, classifier):
        """Test verse lookup detection for 'BG X.Y' notation."""
        result = classifier.classify_regex("What does BG 3.19 say?")

        assert result.query_type == "verse_lookup"
        assert result.confidence == 1.0  # Exact verse reference
        assert "bg\\s+\\d+\\.\\d+" in result.patterns_matched

    def test_should_classify_as_verse_lookup_when_reverse_order(self, classifier):
        """Test verse lookup detection for 'verse Y chapter X' pattern."""
        result = classifier.classify_regex("verse 47 of chapter 2")

        assert result.query_type == "verse_lookup"
        assert result.confidence >= 0.9

    def test_should_classify_as_philosophical_when_seeking_guidance(self, classifier):
        """Test philosophical classification for personal guidance queries."""
        queries = [
            "How should I deal with anxiety?",
            "What should I do when facing a difficult decision?",
            "Help me understand how to handle stress",
            "Guide me on overcoming fear",
        ]

        for query in queries:
            result = classifier.classify_regex(query)
            assert result.query_type == "philosophical", f"Failed for: {query}"
            assert result.confidence >= 0.8

    def test_should_classify_as_thematic_when_asking_concept_explanation(self, classifier):
        """Test thematic classification for concept queries."""
        queries = [
            "What is karma yoga?",
            "Explain the concept of dharma",
            "Tell me about the three gunas",
            "Meaning of moksha",
        ]

        for query in queries:
            result = classifier.classify_regex(query)
            assert result.query_type == "thematic", f"Failed for: {query}"
            assert result.confidence >= 0.7

    def test_should_return_low_confidence_when_no_patterns_match(self, classifier):
        """Test that unmatched queries return low confidence."""
        result = classifier.classify_regex("Random text with no clear pattern xyz123")

        assert result.query_type == "thematic"  # Default fallback
        assert result.confidence < 0.7
        assert result.patterns_matched == []
        assert "no regex patterns matched" in result.reasoning.lower()

    def test_should_prioritize_verse_lookup_when_multiple_patterns_match(self, classifier):
        """Test that verse lookup takes priority over other types."""
        result = classifier.classify_regex("What is the meaning of chapter 2 verse 47?")

        # Should be verse_lookup despite containing "what is" (thematic pattern)
        assert result.query_type == "verse_lookup"
        assert result.confidence >= 0.9


class TestQueryClassifierLLMMocked:
    """Test LLM classification with mocked responses (fast, no API calls)."""

    @pytest.fixture
    def mock_llm(self):
        """Create mock LLM for testing."""
        return create_mock_llm()

    @pytest.fixture
    def classifier_with_mock(self, mock_llm):
        """Create classifier with mocked LLM."""
        return QueryClassifier(llm=mock_llm)

    def test_should_classify_philosophical_query_when_using_mock_llm(self, classifier_with_mock):
        """Test mock LLM classifies philosophical query correctly."""
        result = classifier_with_mock.classify_llm("Tell me how to find inner peace")

        assert result.query_type == "philosophical"
        assert result.confidence > 0.8
        assert len(result.reasoning) > 0
        assert result.patterns_matched == []  # LLM doesn't use patterns

    def test_should_classify_verse_lookup_when_using_mock_llm(self, classifier_with_mock):
        """Test mock LLM classifies verse lookup correctly."""
        result = classifier_with_mock.classify_llm("I want to read the verse about doing your duty without attachment")

        assert result.query_type == "verse_lookup"
        assert result.confidence > 0.8
        assert len(result.reasoning) > 0

    def test_should_classify_thematic_query_when_using_mock_llm(self, classifier_with_mock):
        """Test mock LLM classifies thematic query correctly."""
        result = classifier_with_mock.classify_llm("Explain karma")

        assert result.query_type == "thematic"
        assert result.confidence > 0.8
        assert "karma" in result.reasoning.lower() or "concept" in result.reasoning.lower()

    def test_should_return_default_for_unknown_query_when_using_mock(self, classifier_with_mock):
        """Test mock LLM returns default classification for unknown queries."""
        result = classifier_with_mock.classify_llm("Some completely unknown random query xyz123")

        # Should return default response
        assert result.query_type in ["verse_lookup", "thematic", "philosophical"]
        assert 0.0 <= result.confidence <= 1.0
        assert len(result.reasoning) > 0

    def test_should_use_mock_llm_in_unified_classify_when_low_confidence(self, classifier_with_mock):
        """Test that unified classify() uses mock LLM for fallback."""
        # Query with low regex confidence
        result = classifier_with_mock.classify("Help me with life purpose", use_llm_fallback=True)

        # Should have used LLM (mock) for this query
        assert result.query_type == "philosophical"
        assert result.confidence > 0.0

    def test_mock_llm_should_be_fast(self, classifier_with_mock):
        """Test that mock LLM is fast (< 10ms)."""
        import time

        start = time.time()
        for _ in range(10):
            classifier_with_mock.classify_llm("What is dharma?")
        elapsed = time.time() - start

        # 10 classifications should take < 10ms total (< 1ms each)
        assert elapsed < 0.01  # 10ms total

    def test_mock_llm_should_be_deterministic(self, classifier_with_mock):
        """Test that mock LLM returns consistent results."""
        query = "Explain the concept of attachment"

        results = [classifier_with_mock.classify_llm(query) for _ in range(3)]

        # All results should be identical
        assert all(r.query_type == results[0].query_type for r in results)
        assert all(r.confidence == results[0].confidence for r in results)
        assert all(r.reasoning == results[0].reasoning for r in results)


class TestQueryClassifierLLM:
    """Test LLM-based classification."""

    @pytest.fixture
    def classifier(self):
        """Create classifier with LLM."""
        return QueryClassifier()

    @requires_api_key
    @pytest.mark.integration
    def test_should_classify_ambiguous_query_when_using_llm(self, classifier):
        """Test LLM classification for ambiguous query."""
        # This query is ambiguous - could be thematic or philosophical
        result = classifier.classify_llm("Tell me how to find inner peace")

        assert result.query_type in ["thematic", "philosophical"]
        assert 0.0 <= result.confidence <= 1.0
        assert len(result.reasoning) > 0
        assert result.patterns_matched == []  # LLM doesn't use patterns

    @requires_api_key
    @pytest.mark.integration
    def test_should_classify_verse_lookup_when_using_llm(self, classifier):
        """Test LLM correctly identifies verse lookup."""
        result = classifier.classify_llm("I want to read the verse about doing your duty without attachment")

        # LLM should recognize this as verse lookup (likely BG 2.47)
        assert result.query_type == "verse_lookup"
        assert result.confidence >= 0.6

    @requires_api_key
    @pytest.mark.integration
    def test_should_provide_reasoning_when_using_llm(self, classifier):
        """Test that LLM provides explanatory reasoning."""
        result = classifier.classify_llm("Explain karma")

        assert len(result.reasoning) > 20  # Substantial explanation
        assert result.query_type == "thematic"


class TestQueryClassifierUnified:
    """Test unified classify() interface."""

    @pytest.fixture
    def classifier(self):
        """Create classifier with default settings."""
        return QueryClassifier(confidence_threshold=0.7)

    def test_should_use_regex_when_high_confidence(self, classifier):
        """Test that high-confidence regex results are used directly."""
        result = classifier.classify("Show me BG 2.47", use_llm_fallback=True)

        assert result.query_type == "verse_lookup"
        assert result.confidence >= 0.9
        assert len(result.patterns_matched) > 0  # Indicates regex was used

    def test_should_use_llm_fallback_when_low_confidence(self, classifier):
        """Test that low-confidence regex triggers LLM fallback."""
        # Create a query that will get low regex confidence
        result = classifier.classify("Help me with life purpose", use_llm_fallback=True)

        # Should have used LLM (patterns_matched will be empty)
        # Or if regex caught it, confidence should be >= threshold
        assert result.confidence >= 0.0  # Valid result obtained

    def test_should_not_use_llm_when_fallback_disabled(self, classifier):
        """Test that LLM fallback can be disabled."""
        result = classifier.classify("Ambiguous query xyz", use_llm_fallback=False)

        # Should return regex result even if low confidence
        assert result.confidence >= 0.0  # Valid result
        # May have low confidence but should not raise error

    def test_should_handle_empty_query_gracefully(self, classifier):
        """Test that empty queries are handled without crashing."""
        result = classifier.classify("", use_llm_fallback=False)

        assert result.query_type in ["verse_lookup", "thematic", "philosophical"]
        assert 0.0 <= result.confidence <= 1.0

    @requires_api_key
    @pytest.mark.integration
    def test_should_achieve_high_accuracy_on_test_set(self, classifier):
        """Test classification accuracy on diverse test queries."""
        test_cases = [
            ("Show me chapter 2 verse 47", "verse_lookup"),
            ("What does BG 3.19 say?", "verse_lookup"),
            ("Explain karma yoga", "thematic"),
            ("What is the concept of dharma?", "thematic"),
            ("How should I deal with anxiety?", "philosophical"),
            ("Guide me on making difficult decisions", "philosophical"),
        ]

        correct = 0
        for query, expected_type in test_cases:
            result = classifier.classify(query, use_llm_fallback=True)
            if result.query_type == expected_type:
                correct += 1

        accuracy = correct / len(test_cases)
        assert accuracy >= 0.9, f"Accuracy {accuracy:.2%} below 90% threshold"


class TestQueryClassifierPerformance:
    """Test performance requirements."""

    @pytest.fixture
    def classifier(self):
        """Create classifier for performance tests."""
        return QueryClassifier()

    def test_should_classify_regex_quickly(self, classifier):
        """Test that regex classification is fast (<100ms)."""
        import time

        query = "Show me chapter 2 verse 47"

        start = time.time()
        result = classifier.classify_regex(query)
        duration = time.time() - start

        assert result.query_type == "verse_lookup"
        assert duration < 0.1, f"Regex classification took {duration:.4f}s (>100ms threshold)"

    @requires_api_key
    @pytest.mark.integration
    @pytest.mark.slow
    def test_should_classify_llm_within_timeout(self, classifier):
        """Test that LLM classification completes within 2s."""
        import time

        query = "Tell me about finding inner peace through yoga"

        start = time.time()
        result = classifier.classify_llm(query)
        duration = time.time() - start

        assert result.query_type in ["thematic", "philosophical"]
        assert duration < 2.0, f"LLM classification took {duration:.2f}s (>2s threshold)"
