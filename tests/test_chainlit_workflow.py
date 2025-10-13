"""Tests for Chainlit workflow and mock agents.

These tests validate the mock agent behavior and workflow integration
without requiring a running Chainlit server.
"""

import pytest

from bhagavad_gita_chatbot.ui.workflow import (
    MockClassifierAgent,
    MockRetrievalAgent,
    MockSynthesisAgent,
    MockValidatorAgent,
    StateUpdateThrottler,
)


@pytest.mark.asyncio
async def test_should_classify_verse_lookup_when_verse_keywords_present() -> None:
    """Test that classifier identifies verse lookup queries."""
    classifier = MockClassifierAgent()

    result = await classifier.classify("Show me verse 2.47")

    assert result["query_type"] == "verse_lookup"
    assert result["confidence"] > 0.9
    assert "verse" in result["reasoning"].lower()


@pytest.mark.asyncio
async def test_should_classify_thematic_when_concept_keywords_present() -> None:
    """Test that classifier identifies thematic queries."""
    classifier = MockClassifierAgent()

    result = await classifier.classify("Explain karma yoga")

    assert result["query_type"] == "thematic"
    assert result["confidence"] > 0.8
    assert "thematic" in result["reasoning"].lower()


@pytest.mark.asyncio
async def test_should_classify_philosophical_when_general_query() -> None:
    """Test that classifier identifies philosophical queries."""
    classifier = MockClassifierAgent()

    result = await classifier.classify("What is the meaning of life?")

    assert result["query_type"] == "philosophical"
    assert result["confidence"] > 0.7
    assert "philosophical" in result["reasoning"].lower()


@pytest.mark.asyncio
async def test_should_retrieve_verses_for_verse_lookup() -> None:
    """Test that retrieval returns verses for verse lookup queries."""
    retrieval = MockRetrievalAgent()

    result = await retrieval.retrieve("verse 2.47", "verse_lookup")

    assert result["verse_count"] > 0
    assert len(result["verses"]) > 0
    assert "retrieval_time" in result
    # Verify verse structure
    for verse in result["verses"]:
        assert "chapter" in verse
        assert "verse" in verse
        assert "text" in verse
        assert "translation" in verse
        assert "similarity_score" in verse


@pytest.mark.asyncio
async def test_should_retrieve_verses_for_thematic_query() -> None:
    """Test that retrieval returns verses for thematic queries."""
    retrieval = MockRetrievalAgent()

    result = await retrieval.retrieve("karma yoga", "thematic")

    assert result["verse_count"] > 0
    assert len(result["verses"]) > 0


@pytest.mark.asyncio
async def test_should_retrieve_verses_for_philosophical_query() -> None:
    """Test that retrieval returns verses for philosophical queries."""
    retrieval = MockRetrievalAgent()

    result = await retrieval.retrieve("meaning of life", "philosophical")

    assert result["verse_count"] >= 0
    assert len(result["verses"]) >= 0


@pytest.mark.asyncio
async def test_should_synthesize_response_with_verses() -> None:
    """Test that synthesis creates response from verses."""
    synthesis = MockSynthesisAgent()

    verses = [
        {
            "chapter": 2,
            "verse": 47,
            "text": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।",
            "translation": "You have a right to perform your duty, but not to the fruits.",
            "commentary_author": "Shankaracharya",
            "similarity_score": 0.92,
        }
    ]

    result = await synthesis.synthesize("karma yoga", verses, "thematic")

    assert result["response"]
    assert len(result["response"]) > 0
    assert "synthesis_time" in result
    assert len(result["citations"]) == 1
    assert "2.47" in result["citations"][0]


@pytest.mark.asyncio
async def test_should_synthesize_empty_response_when_no_verses() -> None:
    """Test that synthesis handles no verses gracefully."""
    synthesis = MockSynthesisAgent()

    result = await synthesis.synthesize("unknown query", [], "philosophical")

    assert result["response"]
    assert "apologize" in result["response"].lower()
    assert len(result["citations"]) == 0


@pytest.mark.asyncio
async def test_should_validate_response_with_high_faithfulness() -> None:
    """Test that validator scores responses with citations highly."""
    validator = MockValidatorAgent()

    verses = [{"chapter": 2, "verse": 47}]
    response = "Based on verse 2.47, karma yoga teaches detachment from results."

    result = await validator.validate(response, verses)

    assert result["faithfulness_score"] > 0.9
    assert result["hallucination_detected"] is False
    assert result["validation_passed"] is True
    assert len(result["issues"]) == 0


@pytest.mark.asyncio
async def test_should_validate_response_with_lower_faithfulness_when_no_citations() -> None:
    """Test that validator scores responses without citations lower."""
    validator = MockValidatorAgent()

    result = await validator.validate("Some response without citations", [])

    assert result["faithfulness_score"] < 0.9
    assert result["validation_passed"] is True  # Still passes but with warnings
    assert len(result["issues"]) > 0


@pytest.mark.asyncio
async def test_should_throttle_updates_when_called_rapidly() -> None:
    """Test that throttler limits update frequency."""
    import time

    throttler = StateUpdateThrottler(max_updates_per_second=10)

    start_time = time.time()

    # Call throttle 5 times
    for _ in range(5):
        await throttler.throttle()

    end_time = time.time()
    duration = end_time - start_time

    # Should take at least 0.4 seconds (5 updates * 0.1s min interval)
    # Allow some tolerance for timing precision
    assert duration >= 0.3, f"Throttler allowed updates too quickly: {duration}s"


@pytest.mark.asyncio
async def test_should_not_throttle_when_updates_spaced_out() -> None:
    """Test that throttler doesn't delay when updates are naturally spaced."""
    import time
    import asyncio

    throttler = StateUpdateThrottler(max_updates_per_second=10)

    start_time = time.time()

    # Call throttle with natural spacing
    await throttler.throttle()
    await asyncio.sleep(0.15)  # More than min interval
    await throttler.throttle()

    end_time = time.time()
    duration = end_time - start_time

    # Should take roughly 0.15s (the sleep time)
    assert duration < 0.25, f"Throttler unnecessarily delayed: {duration}s"


def test_should_have_correct_throttler_min_interval() -> None:
    """Test that throttler calculates correct minimum interval."""
    throttler = StateUpdateThrottler(max_updates_per_second=10)

    assert throttler.min_interval == 0.1


def test_should_have_configurable_update_rate() -> None:
    """Test that throttler accepts custom update rates."""
    throttler = StateUpdateThrottler(max_updates_per_second=5)

    assert throttler.min_interval == 0.2


@pytest.mark.asyncio
async def test_should_stream_tokens_when_synthesizing() -> None:
    """Test that synthesis agent supports token streaming."""
    synthesis = MockSynthesisAgent()

    verses = [
        {
            "chapter": 2,
            "verse": 47,
            "text": "कर्मण्येवाधिकारस्ते",
            "translation": "You have a right to perform your duty",
            "commentary_author": "Shankaracharya",
            "similarity_score": 0.92,
        }
    ]

    tokens = []
    async for token in synthesis.synthesize_streaming("karma yoga", verses, "thematic"):
        tokens.append(token)

    # Verify tokens were streamed
    assert len(tokens) > 0

    # Verify complete response is coherent
    complete_response = "".join(tokens)
    assert len(complete_response) > 0
    assert "Bhagavad Gita" in complete_response or "verses" in complete_response.lower()


@pytest.mark.asyncio
async def test_should_stream_empty_response_tokens_when_no_verses() -> None:
    """Test that streaming handles empty verses gracefully."""
    synthesis = MockSynthesisAgent()

    tokens = []
    async for token in synthesis.synthesize_streaming("unknown", [], "philosophical"):
        tokens.append(token)

    assert len(tokens) > 0
    complete_response = "".join(tokens)
    assert "apologize" in complete_response.lower()


@pytest.mark.asyncio
async def test_should_include_citations_in_streaming_response() -> None:
    """Test that streaming synthesis returns citations."""
    synthesis = MockSynthesisAgent()

    verses = [{"chapter": 2, "verse": 47, "translation": "Test", "commentary_author": "Test", "similarity_score": 0.9}]

    tokens = []
    async for token in synthesis.synthesize_streaming("test", verses, "thematic"):
        tokens.append(token)

    # Check that verse reference appears in tokens
    complete_response = "".join(tokens)
    assert "2.47" in complete_response
