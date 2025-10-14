"""Tests for shared type definitions (FROZEN SCHEMA).

Tests validate structure and field requirements for all TypedDicts:
- VerseData
- ClassificationResult
- AgentMetrics
- WorkflowState

Related to Task 0003: Common Schema Definition (Day 0)
"""



from bhagavad_gita_chatbot.core.types import (
    AgentMetrics,
    ClassificationResult,
    VerseData,
    WorkflowState,
)

# ===== VerseData Tests =====


def test_should_validate_verse_data_structure() -> None:
    """Test that VerseData structure is valid with all required fields."""
    verse_data: VerseData = {
        "chapter": 2,
        "verse": 47,
        "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
        "transliteration": "karmaṇy-evādhikāras-te mā phaleṣu kadācana",
        "english": "Your right is to work only, but never to its fruits.",
        "hindi": "तुम्हारा अधिकार केवल कर्म में है, फल में नहीं।",
        "similarity": 0.92,
        "author": "Original Verse",
        "type": "verse",
        "metadata": {"keywords": ["karma", "duty"], "source": "verses"},
    }

    # Verify all required fields present
    assert "chapter" in verse_data
    assert "verse" in verse_data
    assert "sanskrit" in verse_data
    assert "transliteration" in verse_data
    assert "english" in verse_data
    assert "hindi" in verse_data
    assert "similarity" in verse_data
    assert "author" in verse_data
    assert "type" in verse_data
    assert "metadata" in verse_data

    # Verify field types
    assert isinstance(verse_data["chapter"], int)
    assert isinstance(verse_data["verse"], int)
    assert isinstance(verse_data["sanskrit"], str)
    assert isinstance(verse_data["transliteration"], str)
    assert isinstance(verse_data["english"], str)
    assert isinstance(verse_data["hindi"], str)
    assert isinstance(verse_data["similarity"], float)
    assert isinstance(verse_data["author"], str)
    assert verse_data["type"] in ("verse", "commentary")
    assert isinstance(verse_data["metadata"], dict)


def test_should_validate_verse_type_literal() -> None:
    """Test that VerseData type field only accepts 'verse' or 'commentary'."""
    valid_verse: VerseData = {
        "chapter": 1,
        "verse": 1,
        "sanskrit": "test",
        "transliteration": "test",
        "english": "test",
        "hindi": "test",
        "similarity": 0.5,
        "author": "test",
        "type": "verse",
        "metadata": {},
    }
    assert valid_verse["type"] in ("verse", "commentary")

    valid_commentary: VerseData = {
        "chapter": 1,
        "verse": 1,
        "sanskrit": "test",
        "transliteration": "test",
        "english": "test",
        "hindi": "test",
        "similarity": 0.5,
        "author": "test",
        "type": "commentary",
        "metadata": {},
    }
    assert valid_commentary["type"] in ("verse", "commentary")


def test_should_validate_similarity_range() -> None:
    """Test that VerseData similarity is in valid range (0.0-1.0)."""
    verse_data: VerseData = {
        "chapter": 1,
        "verse": 1,
        "sanskrit": "test",
        "transliteration": "test",
        "english": "test",
        "hindi": "test",
        "similarity": 0.85,
        "author": "test",
        "type": "verse",
        "metadata": {},
    }
    assert 0.0 <= verse_data["similarity"] <= 1.0


# ===== ClassificationResult Tests =====


def test_should_validate_classification_result_structure() -> None:
    """Test that ClassificationResult structure is valid with all required fields."""
    classification: ClassificationResult = {
        "query_type": "verse_lookup",
        "confidence": 0.95,
        "reasoning": "Query contains explicit chapter/verse reference: 'BG 2.47'",
    }

    # Verify all required fields present
    assert "query_type" in classification
    assert "confidence" in classification
    assert "reasoning" in classification

    # Verify field types
    assert classification["query_type"] in ("verse_lookup", "thematic", "philosophical")
    assert isinstance(classification["confidence"], float)
    assert isinstance(classification["reasoning"], str)


def test_should_validate_query_type_literal() -> None:
    """Test that ClassificationResult query_type only accepts valid literals."""
    valid_types = ["verse_lookup", "thematic", "philosophical"]

    for query_type in valid_types:
        classification: ClassificationResult = {
            "query_type": query_type,  # type: ignore
            "confidence": 0.9,
            "reasoning": "test",
        }
        assert classification["query_type"] in valid_types


def test_should_validate_confidence_range() -> None:
    """Test that ClassificationResult confidence is in valid range (0.0-1.0)."""
    classification: ClassificationResult = {
        "query_type": "thematic",
        "confidence": 0.89,
        "reasoning": "test",
    }
    assert 0.0 <= classification["confidence"] <= 1.0


# ===== AgentMetrics Tests =====


def test_should_validate_agent_metrics_structure() -> None:
    """Test that AgentMetrics structure is valid with all required fields."""
    metrics: AgentMetrics = {
        "timing": {
            "classifier": 0.3,
            "retrieval": 0.5,
            "synthesis": 2.1,
            "validator": 0.4,
            "total": 3.3,
        },
        "tokens": {
            "classifier": 150,
            "synthesis": 800,
            "validator": 200,
            "total": 1150,
        },
        "cache": {
            "retrieval_cache": "hit",
            "synthesis_cache": "miss",
        },
        "confidence": {
            "retrieval": 0.92,
            "synthesis": 0.88,
            "validator": 0.95,
        },
    }

    # Verify all required fields present
    assert "timing" in metrics
    assert "tokens" in metrics
    assert "cache" in metrics
    assert "confidence" in metrics

    # Verify field types
    assert isinstance(metrics["timing"], dict)
    assert isinstance(metrics["tokens"], dict)
    assert isinstance(metrics["cache"], dict)
    assert isinstance(metrics["confidence"], dict)


def test_should_validate_timing_dictionary_format() -> None:
    """Test that AgentMetrics timing dictionary contains float values."""
    metrics: AgentMetrics = {
        "timing": {"classifier": 0.3, "retrieval": 0.5, "total": 0.8},
        "tokens": {"total": 100},
        "cache": {},
        "confidence": {},
    }

    for key, value in metrics["timing"].items():
        assert isinstance(key, str)
        assert isinstance(value, (int, float))  # Accept both for flexibility


def test_should_validate_tokens_dictionary_format() -> None:
    """Test that AgentMetrics tokens dictionary contains int values."""
    metrics: AgentMetrics = {
        "timing": {"total": 1.0},
        "tokens": {"classifier": 150, "synthesis": 800, "total": 950},
        "cache": {},
        "confidence": {},
    }

    for key, value in metrics["tokens"].items():
        assert isinstance(key, str)
        assert isinstance(value, int)


def test_should_validate_cache_status_literal() -> None:
    """Test that AgentMetrics cache values are 'hit' or 'miss'."""
    metrics: AgentMetrics = {
        "timing": {"total": 1.0},
        "tokens": {"total": 100},
        "cache": {"retrieval_cache": "hit", "synthesis_cache": "miss"},
        "confidence": {},
    }

    for key, value in metrics["cache"].items():
        assert isinstance(key, str)
        assert value in ("hit", "miss")


# ===== WorkflowState Tests =====


def test_should_validate_workflow_state_structure() -> None:
    """Test that WorkflowState structure is valid with all required fields."""
    state: WorkflowState = {
        "query": "What is karma yoga?",
        "language": "en",
        "classification": {
            "query_type": "thematic",
            "confidence": 0.89,
            "reasoning": "Query asks about a major Gita theme",
        },
        "retrieved_verses": [
            {
                "chapter": 3,
                "verse": 3,
                "sanskrit": "test",
                "transliteration": "test",
                "english": "test",
                "hindi": "test",
                "similarity": 0.92,
                "author": "Original Verse",
                "type": "verse",
                "metadata": {},
            }
        ],
        "final_response": "Karma yoga is the path of selfless action...",
        "total_time": 3.3,
        "_metrics": {
            "timing": {"total": 3.3},
            "tokens": {"total": 1150},
            "cache": {},
            "confidence": {},
        },
    }

    # Verify all required fields present
    assert "query" in state
    assert "language" in state
    assert "classification" in state
    assert "retrieved_verses" in state
    assert "final_response" in state
    assert "total_time" in state
    assert "_metrics" in state

    # Verify field types
    assert isinstance(state["query"], str)
    assert state["language"] in ("en", "hi")
    assert isinstance(state["classification"], dict)
    assert isinstance(state["retrieved_verses"], list)
    assert isinstance(state["final_response"], str)
    assert isinstance(state["total_time"], (int, float))
    assert isinstance(state["_metrics"], dict)


def test_should_validate_language_literal() -> None:
    """Test that WorkflowState language only accepts 'en' or 'hi'."""
    state_en: WorkflowState = {
        "query": "test",
        "language": "en",
        "classification": {"query_type": "thematic", "confidence": 0.5, "reasoning": "test"},
        "retrieved_verses": [],
        "final_response": "test",
        "total_time": 1.0,
        "_metrics": {"timing": {}, "tokens": {}, "cache": {}, "confidence": {}},
    }
    assert state_en["language"] in ("en", "hi")

    state_hi: WorkflowState = {
        "query": "test",
        "language": "hi",
        "classification": {"query_type": "thematic", "confidence": 0.5, "reasoning": "test"},
        "retrieved_verses": [],
        "final_response": "test",
        "total_time": 1.0,
        "_metrics": {"timing": {}, "tokens": {}, "cache": {}, "confidence": {}},
    }
    assert state_hi["language"] in ("en", "hi")


def test_should_validate_nested_classification_in_workflow() -> None:
    """Test that WorkflowState classification field conforms to ClassificationResult."""
    state: WorkflowState = {
        "query": "test",
        "language": "en",
        "classification": {
            "query_type": "philosophical",
            "confidence": 0.75,
            "reasoning": "Complex philosophical question",
        },
        "retrieved_verses": [],
        "final_response": "test",
        "total_time": 1.0,
        "_metrics": {"timing": {}, "tokens": {}, "cache": {}, "confidence": {}},
    }

    # Verify classification structure
    classification = state["classification"]
    assert "query_type" in classification
    assert "confidence" in classification
    assert "reasoning" in classification
    assert classification["query_type"] in ("verse_lookup", "thematic", "philosophical")


def test_should_validate_nested_verses_in_workflow() -> None:
    """Test that WorkflowState retrieved_verses contains VerseData objects."""
    state: WorkflowState = {
        "query": "test",
        "language": "en",
        "classification": {"query_type": "thematic", "confidence": 0.5, "reasoning": "test"},
        "retrieved_verses": [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "test",
                "transliteration": "test",
                "english": "test",
                "hindi": "test",
                "similarity": 0.92,
                "author": "test",
                "type": "verse",
                "metadata": {},
            }
        ],
        "final_response": "test",
        "total_time": 1.0,
        "_metrics": {"timing": {}, "tokens": {}, "cache": {}, "confidence": {}},
    }

    # Verify verses structure
    assert len(state["retrieved_verses"]) > 0
    verse = state["retrieved_verses"][0]
    assert "chapter" in verse
    assert "verse" in verse
    assert "sanskrit" in verse
    assert verse["type"] in ("verse", "commentary")


def test_should_handle_empty_retrieved_verses() -> None:
    """Test that WorkflowState handles empty retrieved_verses list."""
    state: WorkflowState = {
        "query": "test",
        "language": "en",
        "classification": {"query_type": "thematic", "confidence": 0.5, "reasoning": "test"},
        "retrieved_verses": [],  # Empty list is valid
        "final_response": "No verses found for this query.",
        "total_time": 0.5,
        "_metrics": {"timing": {}, "tokens": {}, "cache": {}, "confidence": {}},
    }

    assert isinstance(state["retrieved_verses"], list)
    assert len(state["retrieved_verses"]) == 0


def test_should_validate_metrics_prefix_convention() -> None:
    """Test that internal _metrics field follows underscore prefix convention."""
    state: WorkflowState = {
        "query": "test",
        "language": "en",
        "classification": {"query_type": "thematic", "confidence": 0.5, "reasoning": "test"},
        "retrieved_verses": [],
        "final_response": "test",
        "total_time": 1.0,
        "_metrics": {"timing": {}, "tokens": {}, "cache": {}, "confidence": {}},
    }

    # Verify _metrics key starts with underscore (internal use convention)
    assert "_metrics" in state
    assert state["_metrics"] is not None
