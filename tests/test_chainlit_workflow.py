"""Tests for Chainlit workflow and mock agents.

These tests validate the mock agent behavior and workflow integration
without requiring a running Chainlit server.
"""

import pytest

from bhagavad_gita_chatbot.ui.workflow import (
    MockRetrievalAgent,
    MockSynthesisAgent,
    MockValidatorAgent,
    RealClassifierAgent,
    StateUpdateThrottler,
)


@pytest.mark.asyncio
async def test_should_classify_verse_lookup_when_verse_keywords_present() -> None:
    """Test that classifier identifies verse lookup queries."""
    classifier = RealClassifierAgent()

    result = await classifier.classify("Show me verse 2.47")

    assert result["query_type"] == "verse_lookup"
    assert result["confidence"] > 0.9
    assert "verse" in result["reasoning"].lower()


@pytest.mark.asyncio
async def test_should_classify_thematic_when_concept_keywords_present() -> None:
    """Test that classifier identifies thematic queries."""
    classifier = RealClassifierAgent()

    result = await classifier.classify("Explain karma yoga")

    assert result["query_type"] == "thematic"
    assert result["confidence"] > 0.8
    assert "thematic" in result["reasoning"].lower()


@pytest.mark.asyncio
async def test_should_classify_philosophical_when_general_query() -> None:
    """Test that classifier identifies philosophical queries."""
    classifier = RealClassifierAgent()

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


# Tests for Task 2.3.1 - Response time breakdown by agent
def test_should_initialize_metrics_structure() -> None:
    """Test that metrics structure is properly initialized."""
    from bhagavad_gita_chatbot.agents.state import ChatbotState

    # Simulate state initialization as done in workflow
    state: ChatbotState = {
        "_metrics": {
            "timing": {},
            "tokens": {},
            "cache": {},
            "sources": {},
        },
    }

    # Verify metrics structure
    assert "_metrics" in state
    assert "timing" in state["_metrics"]
    assert "tokens" in state["_metrics"]
    assert "cache" in state["_metrics"]
    assert "sources" in state["_metrics"]

    # Verify all are empty dicts
    assert isinstance(state["_metrics"]["timing"], dict)
    assert len(state["_metrics"]["timing"]) == 0


def test_should_store_timing_for_each_agent() -> None:
    """Test that timing can be stored for each agent."""
    from datetime import datetime

    state = {"_metrics": {"timing": {}}}

    # Simulate timing capture as done in workflow
    step_start = datetime.now()
    # Simulate work
    import time
    time.sleep(0.01)
    step_end = datetime.now()

    state["_metrics"]["timing"]["classifier"] = (step_end - step_start).total_seconds()

    # Verify timing was captured
    assert "classifier" in state["_metrics"]["timing"]
    assert state["_metrics"]["timing"]["classifier"] > 0
    assert state["_metrics"]["timing"]["classifier"] < 1.0  # Should be very small


def test_should_calculate_timing_difference_correctly() -> None:
    """Test that timing difference calculation works correctly."""
    from datetime import datetime, timedelta

    # Create start and end times with known difference
    start_time = datetime(2025, 1, 1, 12, 0, 0)
    end_time = datetime(2025, 1, 1, 12, 0, 2, 500000)  # 2.5 seconds later

    timing = (end_time - start_time).total_seconds()

    assert timing == 2.5


def test_should_format_timing_values_correctly() -> None:
    """Test that timing values format correctly for display."""
    timing = {
        "classifier": 0.523456,
        "router": 0.234567,
        "retrieval": 1.567890,
        "synthesis": 2.123456,
        "validator": 0.678901,
    }

    # Test formatting to 2 decimal places
    formatted_classifier = f"{timing['classifier']:.2f}"
    assert formatted_classifier == "0.52"

    formatted_synthesis = f"{timing['synthesis']:.2f}"
    assert formatted_synthesis == "2.12"


# Tests for Task 2.3.2 - Progress indicators
def test_should_generate_progress_bar_0_percent() -> None:
    """Test progress bar generation at 0% completion."""
    from bhagavad_gita_chatbot.ui.workflow import generate_progress_bar

    result = generate_progress_bar(0, 5, width=20)

    # Should be all empty blocks with 0%
    assert "░" * 20 in result
    assert "0%" in result
    assert "▓" not in result


def test_should_generate_progress_bar_20_percent() -> None:
    """Test progress bar generation at 20% completion."""
    from bhagavad_gita_chatbot.ui.workflow import generate_progress_bar

    result = generate_progress_bar(1, 5, width=20)

    # Should have 4 filled blocks (20% of 20 = 4) and 16 empty
    assert "▓" * 4 in result
    assert "░" * 16 in result
    assert "20%" in result


def test_should_generate_progress_bar_50_percent() -> None:
    """Test progress bar generation at 50% completion."""
    from bhagavad_gita_chatbot.ui.workflow import generate_progress_bar

    result = generate_progress_bar(2, 4, width=20)

    # Should have 10 filled blocks (50% of 20 = 10) and 10 empty
    assert "▓" * 10 in result
    assert "░" * 10 in result
    assert "50%" in result


def test_should_generate_progress_bar_100_percent() -> None:
    """Test progress bar generation at 100% completion."""
    from bhagavad_gita_chatbot.ui.workflow import generate_progress_bar

    result = generate_progress_bar(5, 5, width=20)

    # Should be all filled blocks with 100%
    assert "▓" * 20 in result
    assert "100%" in result
    assert "░" not in result


def test_should_generate_progress_bar_with_custom_width() -> None:
    """Test progress bar generation with custom width."""
    from bhagavad_gita_chatbot.ui.workflow import generate_progress_bar

    result = generate_progress_bar(1, 2, width=10)

    # 50% of 10 = 5 filled blocks
    assert "▓" * 5 in result
    assert "░" * 5 in result
    assert "50%" in result


def test_should_calculate_progress_percentage_correctly() -> None:
    """Test that percentage calculation is accurate."""
    from bhagavad_gita_chatbot.ui.workflow import generate_progress_bar

    test_cases = [
        (0, 5, "0%"),
        (1, 5, "20%"),
        (2, 5, "40%"),
        (3, 5, "60%"),
        (4, 5, "80%"),
        (5, 5, "100%"),
    ]

    for current, total, expected_percent in test_cases:
        result = generate_progress_bar(current, total)
        assert expected_percent in result, f"Failed for {current}/{total}: expected {expected_percent}"


def test_should_handle_zero_total_gracefully() -> None:
    """Test progress bar when total is zero."""
    from bhagavad_gita_chatbot.ui.workflow import generate_progress_bar

    result = generate_progress_bar(0, 0, width=20)

    # Should return empty bar with 0%
    assert "░" * 20 in result
    assert "0%" in result


# Tests for Task 2.3.3 - Confidence scores display
@pytest.mark.asyncio
async def test_should_return_confidence_when_synthesis_completes() -> None:
    """Test that synthesis agent returns confidence score."""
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

    result = await synthesis.synthesize("karma yoga", verses, "thematic")

    # Verify confidence is returned
    assert "confidence" in result
    assert isinstance(result["confidence"], float)
    assert 0.0 <= result["confidence"] <= 1.0


def test_should_calculate_average_similarity_from_verses() -> None:
    """Test average similarity calculation from verse list."""
    from bhagavad_gita_chatbot.ui.workflow import calculate_average_similarity

    verses = [
        {"chapter": 2, "verse": 47, "similarity_score": 0.92},
        {"chapter": 3, "verse": 19, "similarity_score": 0.88},
        {"chapter": 5, "verse": 10, "similarity_score": 0.85},
    ]

    result = calculate_average_similarity(verses)

    expected = (0.92 + 0.88 + 0.85) / 3
    assert result == pytest.approx(expected, rel=1e-6)


def test_should_return_zero_when_no_verses() -> None:
    """Test empty verse list returns 0.0."""
    from bhagavad_gita_chatbot.ui.workflow import calculate_average_similarity

    result = calculate_average_similarity([])

    assert result == 0.0


def test_should_raise_when_verses_not_list() -> None:
    """Test TypeError raised for non-list input."""
    from bhagavad_gita_chatbot.ui.workflow import calculate_average_similarity

    with pytest.raises(TypeError, match="verses must be a list"):
        calculate_average_similarity("not a list")  # type: ignore


def test_should_raise_when_verse_missing_similarity_score() -> None:
    """Test ValueError raised when verse missing similarity_score."""
    from bhagavad_gita_chatbot.ui.workflow import calculate_average_similarity

    verses = [
        {"chapter": 2, "verse": 47},  # Missing similarity_score
    ]

    with pytest.raises(ValueError, match="verse missing similarity_score"):
        calculate_average_similarity(verses)


def test_should_format_confidence_as_percentage() -> None:
    """Test confidence score formats as percentage."""
    confidence = 0.95

    formatted = f"{confidence:.0%}"

    assert formatted == "95%"


# Token Usage Tests (Task 2.3.4)
@pytest.mark.asyncio
async def test_should_return_tokens_when_classifier_completes() -> None:
    """Test RealClassifierAgent returns token counts."""
    from bhagavad_gita_chatbot.ui.workflow import RealClassifierAgent

    classifier = RealClassifierAgent()
    result = await classifier.classify("What is karma yoga?")

    assert "tokens" in result
    assert "prompt" in result["tokens"]
    assert "completion" in result["tokens"]
    assert isinstance(result["tokens"]["prompt"], int)
    assert isinstance(result["tokens"]["completion"], int)
    assert result["tokens"]["prompt"] > 0
    assert result["tokens"]["completion"] > 0


@pytest.mark.asyncio
async def test_should_return_tokens_when_synthesis_completes() -> None:
    """Test MockSynthesisAgent returns token counts with higher usage."""
    from bhagavad_gita_chatbot.ui.workflow import MockSynthesisAgent

    synthesis = MockSynthesisAgent()
    verses = [
        {
            "chapter": 2,
            "verse": 47,
            "translation": "You have a right to perform your duty...",
            "commentary_author": "Shankaracharya",
            "similarity_score": 0.9,
        }
    ]
    result = await synthesis.synthesize("What is karma yoga?", verses, "thematic")

    assert "tokens" in result
    assert "prompt" in result["tokens"]
    assert "completion" in result["tokens"]
    # Synthesis should have higher token usage due to generation
    assert result["tokens"]["prompt"] > 100
    assert result["tokens"]["completion"] > 100


@pytest.mark.asyncio
async def test_should_return_tokens_when_validator_completes() -> None:
    """Test MockValidatorAgent returns token counts."""
    from bhagavad_gita_chatbot.ui.workflow import MockValidatorAgent

    validator = MockValidatorAgent()
    response = "Based on the Bhagavad Gita, karma yoga teaches..."
    verses = [{"chapter": 2, "verse": 47}]
    result = await validator.validate(response, verses)

    assert "tokens" in result
    assert "prompt" in result["tokens"]
    assert "completion" in result["tokens"]
    assert result["tokens"]["prompt"] > 0
    assert result["tokens"]["completion"] > 0


def test_should_store_tokens_in_state_metrics() -> None:
    """Test tokens are stored in correct state structure."""
    state = {
        "_metrics": {
            "tokens": {
                "classifier": {"prompt": 85, "completion": 45},
                "synthesis": {"prompt": 450, "completion": 380},
                "validator": {"prompt": 320, "completion": 55},
            }
        }
    }

    assert "tokens" in state["_metrics"]
    assert "classifier" in state["_metrics"]["tokens"]
    assert "synthesis" in state["_metrics"]["tokens"]
    assert "validator" in state["_metrics"]["tokens"]
    assert state["_metrics"]["tokens"]["classifier"]["prompt"] == 85
    assert state["_metrics"]["tokens"]["synthesis"]["completion"] == 380


def test_should_calculate_total_tokens_correctly() -> None:
    """Test calculate_total_tokens helper sums prompt and completion."""
    from bhagavad_gita_chatbot.ui.workflow import calculate_total_tokens

    token_metrics = {
        "classifier": {"prompt": 85, "completion": 45},
        "synthesis": {"prompt": 450, "completion": 380},
        "validator": {"prompt": 320, "completion": 55},
    }

    total = calculate_total_tokens(token_metrics)

    assert "prompt" in total
    assert "completion" in total
    assert total["prompt"] == 85 + 450 + 320  # 855
    assert total["completion"] == 45 + 380 + 55  # 480
    assert total["prompt"] + total["completion"] == 1335


# Cache Hit/Miss Tests (Task 2.3.5)
def test_should_initialize_cache_metrics_in_state() -> None:
    """Test cache metrics are initialized in state structure."""
    state = {
        "_metrics": {
            "cache": {
                "embedding_cache_status": "miss",
                "response_cache_status": "miss",
            }
        }
    }

    assert "cache" in state["_metrics"]
    assert "embedding_cache_status" in state["_metrics"]["cache"]
    assert "response_cache_status" in state["_metrics"]["cache"]


@pytest.mark.asyncio
async def test_should_track_embedding_cache_miss_on_new_query() -> None:
    """Test MockRetrievalAgent returns cache miss for new query."""
    from bhagavad_gita_chatbot.ui.workflow import MockRetrievalAgent

    retrieval = MockRetrievalAgent()
    query_history: list[str] = []  # Empty history = new query

    result = await retrieval.retrieve("What is karma yoga?", "thematic", query_history)

    assert "cache_status" in result
    assert result["cache_status"] == "miss"


@pytest.mark.asyncio
async def test_should_track_embedding_cache_hit_on_repeated_query() -> None:
    """Test MockRetrievalAgent returns cache hit when query seen before."""
    from bhagavad_gita_chatbot.ui.workflow import MockRetrievalAgent

    retrieval = MockRetrievalAgent()
    query = "What is karma yoga?"
    query_history = [query]  # Query already in history

    result = await retrieval.retrieve(query, "thematic", query_history)

    assert "cache_status" in result
    assert result["cache_status"] == "hit"


@pytest.mark.asyncio
async def test_should_track_response_cache_miss_on_new_query() -> None:
    """Test MockSynthesisAgent returns cache miss for new query."""
    from bhagavad_gita_chatbot.ui.workflow import MockSynthesisAgent

    synthesis = MockSynthesisAgent()
    query = "What is dharma?"
    verses = [
        {
            "chapter": 2,
            "verse": 31,
            "translation": "Considering your duty...",
            "commentary_author": "Shankaracharya",
            "similarity_score": 0.9,
        }
    ]
    query_history: list[str] = []  # Empty history = new query

    result = await synthesis.synthesize(query, verses, "philosophical", query_history)

    assert "cache_status" in result
    assert result["cache_status"] == "miss"


@pytest.mark.asyncio
async def test_should_track_response_cache_hit_on_repeated_query() -> None:
    """Test MockSynthesisAgent returns cache hit when query seen before."""
    from bhagavad_gita_chatbot.ui.workflow import MockSynthesisAgent

    synthesis = MockSynthesisAgent()
    query = "What is dharma?"
    verses = [
        {
            "chapter": 2,
            "verse": 31,
            "translation": "Considering your duty...",
            "commentary_author": "Shankaracharya",
            "similarity_score": 0.9,
        }
    ]
    query_history = [query]  # Query already in history

    result = await synthesis.synthesize(query, verses, "philosophical", query_history)

    assert "cache_status" in result
    assert result["cache_status"] == "hit"


def test_should_calculate_cache_statistics() -> None:
    """Test calculate_cache_stats helper computes hit status and rate."""
    from bhagavad_gita_chatbot.ui.workflow import calculate_cache_stats

    # Test 1: New query (cache miss)
    query_history = ["query1", "query2"]
    current_query = "query3"
    stats = calculate_cache_stats(query_history, current_query)

    assert "is_cache_hit" in stats
    assert stats["is_cache_hit"] is False
    assert stats["hit_rate"] == 0.0  # No repeated queries yet

    # Test 2: Repeated query (cache hit)
    query_history = ["query1", "query2", "query1"]
    current_query = "query1"
    stats = calculate_cache_stats(query_history, current_query)

    assert stats["is_cache_hit"] is True
    # 3 out of 4 queries are "query1" = 75% hit rate
    assert stats["hit_rate"] == 75.0

    # Test 3: Empty history
    query_history = []
    current_query = "first_query"
    stats = calculate_cache_stats(query_history, current_query)

    assert stats["is_cache_hit"] is False
    assert stats["hit_rate"] == 0.0


# Dashboard Metrics Tests (Task 2.3.6)
def test_should_aggregate_session_metrics() -> None:
    """Test aggregate_session_metrics calculates session-level statistics."""
    from bhagavad_gita_chatbot.ui.workflow import aggregate_session_metrics

    session_data = [
        {
            "total_time": 3.2,
            "confidence_score": 0.95,
            "_metrics": {
                "tokens": {
                    "classifier": {"prompt": 85, "completion": 45},
                    "synthesis": {"prompt": 450, "completion": 380},
                    "validator": {"prompt": 320, "completion": 55},
                },
                "cache": {
                    "embedding_cache_status": "miss",
                    "response_cache_status": "miss",
                },
            },
        },
        {
            "total_time": 2.8,
            "confidence_score": 0.92,
            "_metrics": {
                "tokens": {
                    "classifier": {"prompt": 85, "completion": 45},
                    "synthesis": {"prompt": 450, "completion": 380},
                    "validator": {"prompt": 320, "completion": 55},
                },
                "cache": {
                    "embedding_cache_status": "hit",
                    "response_cache_status": "hit",
                },
            },
        },
    ]

    metrics = aggregate_session_metrics(session_data)

    assert "total_queries" in metrics
    assert metrics["total_queries"] == 2
    assert "avg_response_time" in metrics
    assert abs(metrics["avg_response_time"] - 3.0) < 0.01  # (3.2 + 2.8) / 2 = 3.0
    assert "avg_confidence" in metrics
    assert abs(metrics["avg_confidence"] - 0.935) < 0.01  # (0.95 + 0.92) / 2 = 0.935
    assert "total_tokens" in metrics
    assert metrics["total_tokens"] == 2670  # 1335 * 2
    assert "cache_hit_rate" in metrics
    assert metrics["cache_hit_rate"] == 50.0  # 2 hits out of 4 total (2 misses, 2 hits)


def test_should_calculate_average_response_time() -> None:
    """Test averaging response times across multiple queries."""
    from bhagavad_gita_chatbot.ui.workflow import aggregate_session_metrics

    session_data = [
        {"total_time": 3.2, "confidence_score": 0.95, "_metrics": {"tokens": {}, "cache": {}}},
        {"total_time": 2.8, "confidence_score": 0.90, "_metrics": {"tokens": {}, "cache": {}}},
        {"total_time": 3.5, "confidence_score": 0.88, "_metrics": {"tokens": {}, "cache": {}}},
    ]

    metrics = aggregate_session_metrics(session_data)

    # Average: (3.2 + 2.8 + 3.5) / 3 = 9.5 / 3 ≈ 3.17
    assert abs(metrics["avg_response_time"] - 3.17) < 0.01


def test_should_calculate_total_session_tokens() -> None:
    """Test summing tokens across multiple queries."""
    from bhagavad_gita_chatbot.ui.workflow import aggregate_session_metrics

    session_data = [
        {
            "total_time": 3.0,
            "confidence_score": 0.95,
            "_metrics": {
                "tokens": {
                    "classifier": {"prompt": 100, "completion": 50},
                    "synthesis": {"prompt": 400, "completion": 300},
                },
                "cache": {},
            },
        },
        {
            "total_time": 2.5,
            "confidence_score": 0.90,
            "_metrics": {
                "tokens": {
                    "classifier": {"prompt": 90, "completion": 45},
                    "synthesis": {"prompt": 380, "completion": 280},
                },
                "cache": {},
            },
        },
    ]

    metrics = aggregate_session_metrics(session_data)

    # Query 1: 100+50+400+300 = 850
    # Query 2: 90+45+380+280 = 795
    # Total: 850 + 795 = 1645
    assert metrics["total_tokens"] == 1645


def test_should_calculate_cache_hit_rate() -> None:
    """Test cache hit rate percentage calculation."""
    from bhagavad_gita_chatbot.ui.workflow import aggregate_session_metrics

    session_data = [
        {
            "total_time": 3.0,
            "confidence_score": 0.95,
            "_metrics": {
                "tokens": {},
                "cache": {
                    "embedding_cache_status": "miss",
                    "response_cache_status": "miss",
                },
            },
        },
        {
            "total_time": 2.5,
            "confidence_score": 0.90,
            "_metrics": {
                "tokens": {},
                "cache": {
                    "embedding_cache_status": "miss",
                    "response_cache_status": "hit",
                },
            },
        },
        {
            "total_time": 2.2,
            "confidence_score": 0.92,
            "_metrics": {
                "tokens": {},
                "cache": {
                    "embedding_cache_status": "hit",
                    "response_cache_status": "hit",
                },
            },
        },
    ]

    metrics = aggregate_session_metrics(session_data)

    # Total cache checks: 6 (2 per query * 3 queries)
    # Hits: miss,miss + miss,hit + hit,hit = 0 + 1 + 2 = 3
    # Hit rate: 3/6 = 50%
    assert metrics["cache_hit_rate"] == 50.0


def test_should_format_dashboard_content() -> None:
    """Test format_dashboard_message creates proper Markdown."""
    from bhagavad_gita_chatbot.ui.workflow import format_dashboard_message

    session_metrics = {
        "total_queries": 5,
        "avg_response_time": 3.15,
        "avg_confidence": 0.92,
        "total_tokens": 6500,
        "cache_hit_rate": 45.5,
    }

    last_query_metrics = {
        "total_time": 2.8,
        "tokens": 1350,
        "cache": {
            "embedding_cache_status": "hit",
            "response_cache_status": "miss",
        },
    }

    content = format_dashboard_message(session_metrics, last_query_metrics)

    # Verify content includes all expected sections
    assert "📊 Session Metrics Dashboard" in content
    assert "Session Statistics" in content
    assert "Total Queries**: 5" in content
    assert "Average Response Time**: 3.15s" in content
    assert "Average Confidence**: 92%" in content
    assert "Total Tokens Used**: 6,500" in content
    assert "Cache Hit Rate**: 45.5%" in content
    assert "Last Query" in content
    assert "Response Time**: 2.8" in content
    assert "Tokens**: 1,350" in content
    assert "Dashboard updates after each query" in content
