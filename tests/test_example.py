"""Example test to verify project setup."""

from src import __version__


def test_version() -> None:
    """Test that version is defined."""
    assert __version__ == "0.1.0"


def test_example_function() -> None:
    """Example test demonstrating TDD principles."""
    # This test should pass with minimal implementation
    result = 2 + 2
    assert result == 4
