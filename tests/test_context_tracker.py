"""Tests for ContextTracker - conversation history management.

Task: 0001 Task 5.3 - Context Tracking

This module follows TDD (RED → GREEN → REFACTOR):
- RED: Tests written first (this file)
- GREEN: Implementation in src/bhagavad_gita_chatbot/agents/context_tracker.py
- REFACTOR: Add defensive coding, type hints, error handling
"""

import pytest

from bhagavad_gita_chatbot.agents.context_tracker import ContextTracker, ConversationTurn


class TestConversationTurnModel:
    """Test ConversationTurn Pydantic model structure."""

    def test_should_create_valid_conversation_turn_when_all_fields_provided(self) -> None:
        """Test creating ConversationTurn with valid fields."""
        turn = ConversationTurn(
            query="What is karma yoga?",
            response="Karma yoga is the path of selfless action...",
            query_type="thematic",
            timestamp=1234567890.0,
        )

        assert turn.query == "What is karma yoga?"
        assert turn.response.startswith("Karma yoga")
        assert turn.query_type == "thematic"
        assert turn.timestamp == 1234567890.0

    def test_should_use_defaults_when_optional_fields_omitted(self) -> None:
        """Test that optional fields use default values."""
        turn = ConversationTurn(
            query="What is karma yoga?",
            response="Karma yoga is...",
        )

        assert turn.query_type is None  # Optional
        assert turn.timestamp > 0  # Auto-generated


class TestContextTrackerInitialization:
    """Test ContextTracker initialization and configuration."""

    def test_should_initialize_with_default_max_messages(self) -> None:
        """Test that ContextTracker initializes with default max_messages=10."""
        tracker = ContextTracker()

        assert tracker.max_messages == 10
        assert len(tracker.history) == 0

    def test_should_initialize_with_custom_max_messages(self) -> None:
        """Test that ContextTracker accepts custom max_messages."""
        tracker = ContextTracker(max_messages=5)

        assert tracker.max_messages == 5

    def test_should_raise_error_when_max_messages_invalid(self) -> None:
        """Test that invalid max_messages raises ValueError."""
        with pytest.raises(ValueError, match="max_messages must be positive"):
            ContextTracker(max_messages=0)

        with pytest.raises(ValueError, match="max_messages must be positive"):
            ContextTracker(max_messages=-1)


class TestContextTrackerAddTurn:
    """Test adding conversation turns to history."""

    @pytest.fixture
    def tracker(self) -> ContextTracker:
        """Create ContextTracker instance for testing."""
        return ContextTracker(max_messages=5)

    def test_should_store_conversation_turn_when_added(self, tracker: ContextTracker) -> None:
        """Test that conversation turns are stored correctly."""
        tracker.add_turn(
            query="What is karma yoga?",
            response="Karma yoga is the path of selfless action.",
            query_type="thematic",
        )

        assert len(tracker.history) == 1
        assert tracker.history[0].query == "What is karma yoga?"
        assert tracker.history[0].response == "Karma yoga is the path of selfless action."
        assert tracker.history[0].query_type == "thematic"

    def test_should_add_multiple_turns_in_order(self, tracker: ContextTracker) -> None:
        """Test that multiple turns are stored in chronological order."""
        tracker.add_turn("Query 1", "Response 1", "thematic")
        tracker.add_turn("Query 2", "Response 2", "verse_lookup")
        tracker.add_turn("Query 3", "Response 3", "philosophical")

        assert len(tracker.history) == 3
        assert tracker.history[0].query == "Query 1"
        assert tracker.history[1].query == "Query 2"
        assert tracker.history[2].query == "Query 3"

    def test_should_evict_oldest_turn_when_max_messages_exceeded(self, tracker: ContextTracker) -> None:
        """Test that oldest turn is removed when max_messages exceeded."""
        # Add 5 turns (max_messages=5)
        for i in range(5):
            tracker.add_turn(f"Query {i+1}", f"Response {i+1}")

        assert len(tracker.history) == 5

        # Add 6th turn - should evict oldest (Query 1)
        tracker.add_turn("Query 6", "Response 6")

        assert len(tracker.history) == 5  # Still 5 (sliding window)
        assert tracker.history[0].query == "Query 2"  # Query 1 evicted
        assert tracker.history[-1].query == "Query 6"  # Query 6 is latest

    def test_should_raise_error_when_query_empty(self, tracker: ContextTracker) -> None:
        """Test that empty query raises ValueError."""
        with pytest.raises(ValueError, match="query cannot be empty"):
            tracker.add_turn("", "Some response")

        with pytest.raises(ValueError, match="query cannot be empty"):
            tracker.add_turn("   ", "Some response")  # Whitespace only

    def test_should_raise_error_when_response_empty(self, tracker: ContextTracker) -> None:
        """Test that empty response raises ValueError."""
        with pytest.raises(ValueError, match="response cannot be empty"):
            tracker.add_turn("Some query", "")


class TestContextTrackerGetContext:
    """Test retrieving conversation context."""

    @pytest.fixture
    def tracker_with_history(self) -> ContextTracker:
        """Create ContextTracker with 5 conversation turns."""
        tracker = ContextTracker(max_messages=10)
        for i in range(5):
            tracker.add_turn(f"Query {i+1}", f"Response {i+1}", "thematic")
        return tracker

    def test_should_retrieve_last_n_messages_when_window_size_provided(
        self, tracker_with_history: ContextTracker
    ) -> None:
        """Test that get_context returns last N messages."""
        context = tracker_with_history.get_context(window_size=3)

        # Should return last 3 turns
        assert "Query 3" in context
        assert "Query 4" in context
        assert "Query 5" in context
        assert "Query 1" not in context  # Excluded (outside window)
        assert "Query 2" not in context  # Excluded (outside window)

    def test_should_retrieve_all_messages_when_window_size_exceeds_history(
        self, tracker_with_history: ContextTracker
    ) -> None:
        """Test that window_size larger than history returns all messages."""
        context = tracker_with_history.get_context(window_size=10)

        # Should return all 5 turns
        assert "Query 1" in context
        assert "Query 5" in context

    def test_should_return_empty_string_when_no_history(self) -> None:
        """Test that get_context returns empty string when no history."""
        tracker = ContextTracker()
        context = tracker.get_context()

        assert context == ""

    def test_should_format_context_correctly(self, tracker_with_history: ContextTracker) -> None:
        """Test that context is formatted with User/Assistant prefixes."""
        context = tracker_with_history.get_context(window_size=2)

        # Should have User: and Assistant: prefixes
        assert "User: Query 4" in context
        assert "Assistant: Response 4" in context
        assert "User: Query 5" in context
        assert "Assistant: Response 5" in context


class TestContextTrackerGetLastQuery:
    """Test retrieving the last user query."""

    def test_should_return_last_query_when_history_exists(self) -> None:
        """Test that get_last_query returns the most recent query."""
        tracker = ContextTracker()
        tracker.add_turn("Query 1", "Response 1")
        tracker.add_turn("Query 2", "Response 2")
        tracker.add_turn("Query 3", "Response 3")

        last_query = tracker.get_last_query()

        assert last_query == "Query 3"

    def test_should_return_none_when_no_history(self) -> None:
        """Test that get_last_query returns None when no history."""
        tracker = ContextTracker()

        last_query = tracker.get_last_query()

        assert last_query is None


class TestContextTrackerClear:
    """Test clearing conversation history."""

    def test_should_clear_all_history_when_reset(self) -> None:
        """Test that clear() removes all conversation turns."""
        tracker = ContextTracker()
        tracker.add_turn("Query 1", "Response 1")
        tracker.add_turn("Query 2", "Response 2")

        assert len(tracker.history) == 2

        tracker.clear()

        assert len(tracker.history) == 0


class TestContextTrackerSummarization:
    """Test context summarization for long conversations."""

    @pytest.fixture
    def tracker_with_long_history(self) -> ContextTracker:
        """Create ContextTracker with 10 conversation turns."""
        tracker = ContextTracker(max_messages=10)
        for i in range(10):
            tracker.add_turn(f"Query {i+1}", f"Response {i+1}" * 50)  # Long responses
        return tracker

    def test_should_check_if_summarization_needed_when_exceeds_threshold(
        self, tracker_with_long_history: ContextTracker
    ) -> None:
        """Test that needs_summarization detects when context is too long."""
        # With 10 long messages, should need summarization
        needs_summary = tracker_with_long_history.needs_summarization(max_length=1000)

        assert needs_summary is True

    def test_should_not_need_summarization_when_under_threshold(self) -> None:
        """Test that needs_summarization returns False for short context."""
        tracker = ContextTracker()
        tracker.add_turn("Short query", "Short response")

        needs_summary = tracker.needs_summarization(max_length=1000)

        assert needs_summary is False

    def test_should_summarize_context_when_requested(self, tracker_with_long_history: ContextTracker) -> None:
        """Test that summarize_context returns condensed version."""
        # This will use a simple heuristic summarization (keep first/last N messages)
        # Real LLM summarization will be added later
        summary = tracker_with_long_history.summarize_context(keep_messages=3)

        # Should keep first 3 and last 3 messages, summarize middle
        assert "Query 1" in summary
        assert "Query 10" in summary
        assert "[... 4 earlier messages summarized ...]" in summary  # Middle messages summarized


class TestContextTrackerFollowUpDetection:
    """Test detection of follow-up queries that reference previous context."""

    @pytest.fixture
    def tracker(self) -> ContextTracker:
        """Create ContextTracker with initial conversation."""
        tracker = ContextTracker()
        tracker.add_turn("What is karma yoga?", "Karma yoga is the path of selfless action...", "thematic")
        return tracker

    def test_should_detect_followup_when_pronoun_reference(self, tracker: ContextTracker) -> None:
        """Test that follow-up detection works for pronouns like 'it', 'this', 'that'."""
        assert tracker.is_followup_query("Tell me more about it") is True
        assert tracker.is_followup_query("What does this mean?") is True
        assert tracker.is_followup_query("Can you explain that?") is True

    def test_should_detect_followup_when_short_query(self, tracker: ContextTracker) -> None:
        """Test that short queries are likely follow-ups."""
        assert tracker.is_followup_query("Why?") is True
        assert tracker.is_followup_query("How so?") is True
        assert tracker.is_followup_query("Examples?") is True

    def test_should_not_detect_followup_when_standalone_query(self, tracker: ContextTracker) -> None:
        """Test that standalone queries are not marked as follow-ups."""
        assert tracker.is_followup_query("What is bhakti yoga?") is False
        assert tracker.is_followup_query("Show me BG 2.47") is False

    def test_should_not_detect_followup_when_no_history(self) -> None:
        """Test that follow-up detection returns False when no history."""
        tracker = ContextTracker()

        assert tracker.is_followup_query("Tell me more") is False  # No prior context


class TestContextTrackerEdgeCases:
    """Test edge cases and error conditions."""

    def test_should_handle_none_query_type_gracefully(self) -> None:
        """Test that None query_type is handled."""
        tracker = ContextTracker()
        tracker.add_turn("Query", "Response", query_type=None)

        assert tracker.history[0].query_type is None

    def test_should_handle_very_long_queries(self) -> None:
        """Test that very long queries are stored correctly."""
        tracker = ContextTracker()
        long_query = "What is karma yoga? " * 100  # Very long

        tracker.add_turn(long_query, "Response")

        assert tracker.history[0].query == long_query

    def test_should_handle_unicode_and_special_characters(self) -> None:
        """Test that Unicode (Hindi, Sanskrit) is handled."""
        tracker = ContextTracker()
        tracker.add_turn("कर्म योग क्या है?", "कर्म योग...")

        assert tracker.history[0].query == "कर्म योग क्या है?"


class TestContextTrackerPerformance:
    """Test ContextTracker performance characteristics."""

    def test_should_add_turn_quickly(self) -> None:
        """Test that adding a turn is fast (<10ms)."""
        import time

        tracker = ContextTracker()

        start_time = time.time()
        tracker.add_turn("Query", "Response")
        elapsed_time = time.time() - start_time

        assert elapsed_time < 0.01  # 10ms

    def test_should_get_context_quickly_for_large_history(self) -> None:
        """Test that get_context is fast even with max history."""
        import time

        tracker = ContextTracker(max_messages=50)
        for i in range(50):
            tracker.add_turn(f"Query {i}", f"Response {i}")

        start_time = time.time()
        _ = tracker.get_context(window_size=10)
        elapsed_time = time.time() - start_time

        assert elapsed_time < 0.01  # 10ms
