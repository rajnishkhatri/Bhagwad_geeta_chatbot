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
