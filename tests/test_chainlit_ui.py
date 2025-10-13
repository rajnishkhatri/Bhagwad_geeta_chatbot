"""Tests for Chainlit UI setup and configuration.

These tests validate the basic Chainlit setup without requiring
a running Chainlit server.
"""

import os
from unittest import mock

import pytest


def test_should_import_chainlit_app_module() -> None:
    """Test that the Chainlit app module can be imported successfully."""
    try:
        from src.bhagavad_gita_chatbot.ui import app

        assert app is not None
    except ImportError as e:
        pytest.fail(f"Failed to import Chainlit app module: {e}")


def test_should_import_chainlit_handlers() -> None:
    """Test that all required Chainlit handlers are defined."""
    from src.bhagavad_gita_chatbot.ui import app

    # Verify required handlers exist
    assert hasattr(app, "on_chat_start"), "on_chat_start handler not defined"
    assert hasattr(app, "on_message"), "on_message handler not defined"
    assert hasattr(app, "on_chat_end"), "on_chat_end handler not defined"
    assert hasattr(app, "on_settings_update"), "on_settings_update handler not defined"

    # Verify handlers are callable
    assert callable(app.on_chat_start), "on_chat_start is not callable"
    assert callable(app.on_message), "on_message is not callable"
    assert callable(app.on_chat_end), "on_chat_end is not callable"
    assert callable(app.on_settings_update), "on_settings_update is not callable"


def test_should_have_environment_flag_function() -> None:
    """Test that environment flag function exists and is callable."""
    from src.bhagavad_gita_chatbot.ui import app

    assert hasattr(app, "is_chainlit_enabled"), "is_chainlit_enabled function not defined"
    assert callable(app.is_chainlit_enabled), "is_chainlit_enabled is not callable"


def test_should_return_true_when_chainlit_enabled_by_default() -> None:
    """Test that Chainlit is enabled by default when env var not set."""
    from src.bhagavad_gita_chatbot.ui.app import is_chainlit_enabled

    with mock.patch.dict(os.environ, {}, clear=True):
        result = is_chainlit_enabled()
        assert result is True, "Chainlit should be enabled by default"


def test_should_return_true_when_enable_chainlit_is_true() -> None:
    """Test that Chainlit is enabled when ENABLE_CHAINLIT=true."""
    from src.bhagavad_gita_chatbot.ui.app import is_chainlit_enabled

    with mock.patch.dict(os.environ, {"ENABLE_CHAINLIT": "true"}):
        result = is_chainlit_enabled()
        assert result is True


def test_should_return_true_when_enable_chainlit_is_1() -> None:
    """Test that Chainlit is enabled when ENABLE_CHAINLIT=1."""
    from src.bhagavad_gita_chatbot.ui.app import is_chainlit_enabled

    with mock.patch.dict(os.environ, {"ENABLE_CHAINLIT": "1"}):
        result = is_chainlit_enabled()
        assert result is True


def test_should_return_true_when_enable_chainlit_is_yes() -> None:
    """Test that Chainlit is enabled when ENABLE_CHAINLIT=yes."""
    from src.bhagavad_gita_chatbot.ui.app import is_chainlit_enabled

    with mock.patch.dict(os.environ, {"ENABLE_CHAINLIT": "yes"}):
        result = is_chainlit_enabled()
        assert result is True


def test_should_return_false_when_enable_chainlit_is_false() -> None:
    """Test that Chainlit is disabled when ENABLE_CHAINLIT=false."""
    from src.bhagavad_gita_chatbot.ui.app import is_chainlit_enabled

    with mock.patch.dict(os.environ, {"ENABLE_CHAINLIT": "false"}):
        result = is_chainlit_enabled()
        assert result is False


def test_should_return_false_when_enable_chainlit_is_0() -> None:
    """Test that Chainlit is disabled when ENABLE_CHAINLIT=0."""
    from src.bhagavad_gita_chatbot.ui.app import is_chainlit_enabled

    with mock.patch.dict(os.environ, {"ENABLE_CHAINLIT": "0"}):
        result = is_chainlit_enabled()
        assert result is False


def test_should_return_false_when_enable_chainlit_is_no() -> None:
    """Test that Chainlit is disabled when ENABLE_CHAINLIT=no."""
    from src.bhagavad_gita_chatbot.ui.app import is_chainlit_enabled

    with mock.patch.dict(os.environ, {"ENABLE_CHAINLIT": "no"}):
        result = is_chainlit_enabled()
        assert result is False


def test_should_return_false_when_enable_chainlit_is_invalid() -> None:
    """Test that Chainlit is disabled when ENABLE_CHAINLIT has invalid value."""
    from src.bhagavad_gita_chatbot.ui.app import is_chainlit_enabled

    with mock.patch.dict(os.environ, {"ENABLE_CHAINLIT": "invalid"}):
        result = is_chainlit_enabled()
        assert result is False


def test_should_handle_case_insensitive_enable_chainlit() -> None:
    """Test that ENABLE_CHAINLIT is case-insensitive."""
    from src.bhagavad_gita_chatbot.ui.app import is_chainlit_enabled

    # Test various case combinations
    test_cases = ["TRUE", "True", "YES", "Yes", "FALSE", "False", "NO", "No"]
    expected = [True, True, True, True, False, False, False, False]

    for value, expected_result in zip(test_cases, expected):
        with mock.patch.dict(os.environ, {"ENABLE_CHAINLIT": value}):
            result = is_chainlit_enabled()
            assert result is expected_result, f"Failed for value: {value}"


@pytest.mark.integration
def test_should_load_chainlit_config_file() -> None:
    """Test that Chainlit config.toml exists and is readable."""
    import tomli
    from pathlib import Path

    config_path = Path(".chainlit/config.toml")

    assert config_path.exists(), "Chainlit config.toml not found"

    # Try to parse the config file
    try:
        with open(config_path, "rb") as f:
            config = tomli.load(f)

        # Verify required sections exist
        assert "project" in config, "Missing [project] section in config"
        assert "features" in config, "Missing [features] section in config"
        assert "UI" in config, "Missing [UI] section in config"

        # Verify key settings
        assert config["UI"]["name"] == "Bhagavad Gita Chatbot", "UI name not configured correctly"
        assert config["UI"]["default_theme"] == "light", "Default theme not set to light"
        assert config["UI"]["layout"] == "wide", "Layout not set to wide"

    except Exception as e:
        pytest.fail(f"Failed to load or parse Chainlit config: {e}")


# Phase 1: Performance Alerts Tests


def test_should_detect_slow_query_when_exceeds_10s() -> None:
    """Test that queries over 10s trigger performance alert."""
    from src.bhagavad_gita_chatbot.ui.workflow import check_performance_alert

    state = {"total_time": 12.5}
    alert = check_performance_alert(state)

    assert alert["is_slow"] is True
    assert alert["threshold"] == 10.0
    assert alert["total_time"] == 12.5
    assert "exceeded" in alert["message"].lower()


def test_should_not_alert_when_query_under_10s() -> None:
    """Test that fast queries don't trigger alert."""
    from src.bhagavad_gita_chatbot.ui.workflow import check_performance_alert

    state = {"total_time": 7.3}
    alert = check_performance_alert(state)

    assert alert["is_slow"] is False
    assert alert["total_time"] == 7.3
    assert "within" in alert["message"].lower() or "≤" in alert["message"]


def test_should_identify_slowest_agent_in_alert() -> None:
    """Test that alert identifies which agent was slowest."""
    from src.bhagavad_gita_chatbot.ui.workflow import check_performance_alert

    state = {
        "total_time": 11.0,
        "_metrics": {"timing": {"classifier": 0.5, "router": 0.2, "retrieval": 8.5, "synthesis": 1.5, "validator": 0.3}},
    }
    alert = check_performance_alert(state)

    assert alert["is_slow"] is True
    assert alert["slowest_agent"] == "retrieval"
    assert alert["slowest_time"] == 8.5


def test_should_handle_missing_total_time() -> None:
    """Test handling of state without total_time."""
    from src.bhagavad_gita_chatbot.ui.workflow import check_performance_alert

    state = {}
    alert = check_performance_alert(state)

    assert alert["is_slow"] is False
    assert alert["total_time"] == 0.0


def test_should_raise_error_for_invalid_state_type() -> None:
    """Test that invalid state type raises TypeError."""
    from src.bhagavad_gita_chatbot.ui.workflow import check_performance_alert

    with pytest.raises(TypeError, match="state must be a dict"):
        check_performance_alert("not a dict")


def test_should_raise_error_for_negative_threshold() -> None:
    """Test that negative threshold raises ValueError."""
    from src.bhagavad_gita_chatbot.ui.workflow import check_performance_alert

    state = {"total_time": 5.0}
    with pytest.raises(ValueError, match="threshold must be non-negative"):
        check_performance_alert(state, threshold=-1.0)


# Phase 2: Source Counts Tests


def test_should_count_verses_from_retrieved_results() -> None:
    """Test verse counting from retrieval results."""
    from src.bhagavad_gita_chatbot.ui.workflow import calculate_source_counts

    verses = [
        {"chapter": 2, "verse": 47, "text": "..."},
        {"chapter": 3, "verse": 19, "text": "..."},
        {"chapter": 2, "verse": 47, "text": "..."},  # duplicate
    ]
    counts = calculate_source_counts(verses)

    assert counts["unique_verses"] == 2
    assert counts["total_chunks"] == 3


def test_should_group_commentaries_by_author() -> None:
    """Test commentary author grouping."""
    from src.bhagavad_gita_chatbot.ui.workflow import calculate_source_counts

    verses = [
        {"commentary_author": "Shankaracharya", "chapter": 2, "verse": 47},
        {"commentary_author": "Shankaracharya", "chapter": 3, "verse": 19},
        {"commentary_author": "Ramanuja", "chapter": 2, "verse": 47},
    ]
    counts = calculate_source_counts(verses)

    assert counts["by_author"]["Shankaracharya"] == 2
    assert counts["by_author"]["Ramanuja"] == 1
    assert counts["total_authors"] == 2


def test_should_handle_empty_verses_list() -> None:
    """Test handling of empty retrieval results."""
    from src.bhagavad_gita_chatbot.ui.workflow import calculate_source_counts

    counts = calculate_source_counts([])

    assert counts["unique_verses"] == 0
    assert counts["total_chunks"] == 0
    assert counts["by_author"] == {}
    assert counts["total_authors"] == 0


def test_should_raise_error_for_invalid_verses_type() -> None:
    """Test that invalid verses type raises TypeError."""
    from src.bhagavad_gita_chatbot.ui.workflow import calculate_source_counts

    with pytest.raises(TypeError, match="verses must be a list"):
        calculate_source_counts("not a list")


def test_should_handle_verses_without_author() -> None:
    """Test handling verses that don't have commentary_author field."""
    from src.bhagavad_gita_chatbot.ui.workflow import calculate_source_counts

    verses = [
        {"chapter": 2, "verse": 47, "text": "..."},
        {"chapter": 3, "verse": 19, "text": "...", "commentary_author": "Shankaracharya"},
    ]
    counts = calculate_source_counts(verses)

    assert counts["unique_verses"] == 2
    assert counts["by_author"]["Shankaracharya"] == 1
    assert counts["total_authors"] == 1


# Phase 3: Similarity Scores Tests


def test_should_extract_similarity_scores_from_verses() -> None:
    """Test similarity score extraction."""
    from src.bhagavad_gita_chatbot.ui.workflow import extract_similarity_scores

    verses = [
        {"verse_id": "BG2.47", "similarity_score": 0.92},
        {"verse_id": "BG3.19", "similarity_score": 0.88},
        {"verse_id": "BG6.5", "similarity_score": 0.75},
    ]
    scores = extract_similarity_scores(verses)

    assert len(scores) == 3
    assert scores[0] == 0.92
    assert scores[2] == 0.75


def test_should_calculate_similarity_statistics() -> None:
    """Test similarity score statistics calculation."""
    from src.bhagavad_gita_chatbot.ui.workflow import calculate_similarity_stats

    verses = [
        {"similarity_score": 0.92},
        {"similarity_score": 0.88},
        {"similarity_score": 0.75},
    ]
    stats = calculate_similarity_stats(verses)

    assert stats["avg"] == pytest.approx(0.85, abs=0.01)
    assert stats["min"] == 0.75
    assert stats["max"] == 0.92
    assert stats["high_confidence_count"] == 2  # ≥0.85


def test_should_format_similarity_score_for_display() -> None:
    """Test similarity score formatting with confidence indicator."""
    from src.bhagavad_gita_chatbot.ui.workflow import format_similarity_score

    # High confidence
    score = 0.92
    formatted = format_similarity_score(score)
    assert "92%" in formatted
    assert "🟢" in formatted

    # Medium confidence
    score = 0.75
    formatted = format_similarity_score(score)
    assert "75%" in formatted
    assert "🟡" in formatted

    # Low confidence
    score = 0.65
    formatted = format_similarity_score(score)
    assert "65%" in formatted
    assert "🔴" in formatted


def test_should_raise_error_for_invalid_similarity_score() -> None:
    """Test that invalid score raises ValueError."""
    from src.bhagavad_gita_chatbot.ui.workflow import format_similarity_score

    with pytest.raises(ValueError, match="score must be between 0 and 1"):
        format_similarity_score(1.5)

    with pytest.raises(ValueError, match="score must be between 0 and 1"):
        format_similarity_score(-0.1)


# Phase 4: Metrics Export Tests


def test_should_export_session_metrics_to_json(tmp_path) -> None:
    """Test session metrics export to JSON file."""
    import json
    from src.bhagavad_gita_chatbot.ui.workflow import export_session_metrics

    session_data = [
        {
            "query": "What is karma yoga?",
            "total_time": 3.5,
            "confidence_score": 0.92,
            "_metrics": {"timing": {"classifier": 0.5}},
        }
    ]

    filepath = export_session_metrics(session_data, output_dir=str(tmp_path))

    assert filepath.exists()
    assert filepath.suffix == ".json"
    assert "session_metrics" in filepath.name

    with open(filepath) as f:
        exported = json.load(f)

    assert len(exported["queries"]) == 1
    assert exported["summary"]["total_queries"] == 1


def test_should_include_all_metrics_in_export(tmp_path) -> None:
    """Test that export includes all metric categories."""
    import json
    from src.bhagavad_gita_chatbot.ui.workflow import export_session_metrics

    session_data = [
        {
            "query": "test",
            "_metrics": {
                "timing": {"classifier": 0.5},
                "tokens": {"classifier": {"prompt": 85, "completion": 45}},
                "cache": {"embedding_cache_status": "hit"},
            },
        }
    ]

    filepath = export_session_metrics(session_data, output_dir=str(tmp_path))
    with open(filepath) as f:
        exported = json.load(f)

    query = exported["queries"][0]
    assert "timing" in query["metrics"]
    assert "tokens" in query["metrics"]
    assert "cache" in query["metrics"]


def test_should_create_filename_with_timestamp(tmp_path) -> None:
    """Test that export filename includes timestamp."""
    import re
    from src.bhagavad_gita_chatbot.ui.workflow import export_session_metrics

    filepath = export_session_metrics([], output_dir=str(tmp_path))

    assert "session_metrics" in filepath.name
    # Check ISO format timestamp in filename
    assert re.match(r".*\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}.*", filepath.name)
