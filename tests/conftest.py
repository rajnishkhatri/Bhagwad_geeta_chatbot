"""Pytest fixtures for all tests."""

import tarfile
import time
from pathlib import Path
from typing import List, Tuple

import pytest
from dotenv import load_dotenv

# Load environment variables from .env file at the start of test session
load_dotenv()


@pytest.fixture
def temp_db(tmp_path):
    """Create temporary ChromaDB structure for testing.

    Creates a minimal ChromaDB directory structure with:
    - chroma.sqlite3 (main database file)
    - collection_1/ (sample collection directory)
    """
    db_path = tmp_path / "test_chroma"
    db_path.mkdir()

    # Create sqlite database file
    (db_path / "chroma.sqlite3").write_text("fake sqlite data")

    # Create sample collection directory
    collection_dir = db_path / "collection_1"
    collection_dir.mkdir()
    (collection_dir / "index.bin").write_bytes(b"fake index data")

    return str(db_path)


@pytest.fixture
def backup_dir(tmp_path):
    """Create temporary backup directory."""
    backup_path = tmp_path / "backups"
    backup_path.mkdir()
    return str(backup_path)


@pytest.fixture
def restore_dir(tmp_path):
    """Create temporary restore directory."""
    restore_path = tmp_path / "restored"
    restore_path.mkdir()
    return str(restore_path)


@pytest.fixture
def valid_backup(temp_db, backup_dir):
    """Create a valid backup for testing restoration.

    This fixture creates a proper backup that can be used
    for testing the restore functionality.
    """
    from bhagavad_gita_chatbot.vector_db.backup import VectorDBBackup

    backup_tool = VectorDBBackup()
    backup_path = backup_tool.create_backup(temp_db, backup_dir)
    return backup_path


@pytest.fixture
def incomplete_backup(tmp_path):
    """Create an incomplete backup (missing chroma.sqlite3)."""
    backup_path = tmp_path / "incomplete_backup.tar.gz"

    # Create archive with only collection directory (no sqlite file)
    db_dir = tmp_path / "incomplete_db"
    db_dir.mkdir()
    collection_dir = db_dir / "collection_1"
    collection_dir.mkdir()
    (collection_dir / "index.bin").write_bytes(b"fake data")

    with tarfile.open(backup_path, "w:gz") as tar:
        tar.add(db_dir, arcname="incomplete_db")

    return str(backup_path)


@pytest.fixture
def corrupted_backup(tmp_path):
    """Create a corrupted tar.gz file."""
    backup_path = tmp_path / "corrupted_backup.tar.gz"
    # Write invalid gzip data
    backup_path.write_bytes(b"This is not a valid gzip file")
    return str(backup_path)


@pytest.fixture
def invalid_backup(tmp_path):
    """Create an invalid backup for testing error handling."""
    # Just use the corrupted_backup fixture logic
    backup_path = tmp_path / "invalid_backup.tar.gz"
    backup_path.write_bytes(b"Invalid backup data")
    return str(backup_path)


@pytest.fixture
def backup_dir_with_backups(backup_dir, temp_db):
    """Create backup directory with 3 sample backups at different times."""
    from bhagavad_gita_chatbot.vector_db.backup import VectorDBBackup

    backup_tool = VectorDBBackup()
    for i in range(3):
        time.sleep(1.1)  # Ensure different timestamps (1+ second for accuracy)
        backup_tool.create_backup(temp_db, backup_dir)

    return backup_dir


@pytest.fixture
def backup_dir_with_10_backups(backup_dir, temp_db):
    """Create backup directory with 10 sample backups for cleanup testing."""
    from bhagavad_gita_chatbot.vector_db.backup import VectorDBBackup

    backup_tool = VectorDBBackup()
    for i in range(10):
        time.sleep(1.1)  # Ensure different timestamps (1+ second for accuracy)
        backup_tool.create_backup(temp_db, backup_dir)

    return backup_dir


# ==================== QueryClassifier Fixtures ====================


@pytest.fixture
def sample_queries() -> List[Tuple[str, str]]:
    """Provide sample queries with expected classifications.

    Returns:
        List of (query, expected_type) tuples for testing
    """
    return [
        # Verse lookup queries
        ("Show me chapter 2 verse 47", "verse_lookup"),
        ("What does BG 3.19 say?", "verse_lookup"),
        ("Display Bhagavad Gita 4.18", "verse_lookup"),
        # Thematic queries
        ("What is karma yoga?", "thematic"),
        ("Explain the concept of dharma", "thematic"),
        ("Tell me about attachment", "thematic"),
        # Philosophical queries
        ("How do I deal with anxiety?", "philosophical"),
        ("What should I do when confused?", "philosophical"),
        ("Guide me through difficult decisions", "philosophical"),
    ]


@pytest.fixture
def mock_llm():
    """Create mock LLM for testing without API calls.

    Returns:
        Mock LLM that returns predefined responses
    """
    from tests.fixtures.mock_llm import create_mock_llm

    return create_mock_llm()


@pytest.fixture
def classifier_with_mock(mock_llm):
    """Create QueryClassifier with mocked LLM.

    Args:
        mock_llm: Mock LLM fixture

    Returns:
        QueryClassifier configured with mock LLM for testing
    """
    from bhagavad_gita_chatbot.agents.classifier import QueryClassifier

    return QueryClassifier(llm=mock_llm)
