"""Tests for vector database backup and recovery functionality.

Following TDD approach: RED → GREEN → REFACTOR
All tests written BEFORE implementation.
"""

import tarfile
import time
from datetime import datetime
from pathlib import Path

import pytest

from bhagavad_gita_chatbot.vector_db.backup import VectorDBBackup
from bhagavad_gita_chatbot.vector_db.chroma_store import ChromaVectorStore
from bhagavad_gita_chatbot.vector_db.models import BackupInfo


# ==============================================================================
# Cycle 1: Basic Backup Creation
# ==============================================================================


class TestBackupCreation:
    """Test backup archive creation functionality."""

    def test_create_backup_creates_archive_file(self, temp_db, backup_dir):
        """RED: Backup should create a .tar.gz file with timestamp."""
        backup = VectorDBBackup()
        backup_path = backup.create_backup(temp_db, backup_dir)

        assert backup_path.endswith(".tar.gz")
        assert Path(backup_path).exists()
        assert "chroma_backup_" in backup_path

    def test_backup_contains_all_chroma_files(self, temp_db, backup_dir):
        """RED: Backup should contain chroma.sqlite3 and collection directories."""
        backup = VectorDBBackup()
        backup_path = backup.create_backup(temp_db, backup_dir)

        with tarfile.open(backup_path, "r:gz") as tar:
            names = tar.getnames()
            # Should contain the database directory and its contents
            assert any("chroma.sqlite3" in name for name in names)
            assert any("/" in name for name in names)  # Collection dirs

    def test_create_backup_with_nonexistent_db_raises_error(self, backup_dir):
        """RED: Should raise FileNotFoundError for missing database."""
        backup = VectorDBBackup()

        with pytest.raises(FileNotFoundError):
            backup.create_backup("/nonexistent/path", backup_dir)

    def test_backup_filename_contains_timestamp(self, temp_db, backup_dir):
        """RED: Backup filename should include creation timestamp."""
        backup = VectorDBBackup()
        backup_path = backup.create_backup(temp_db, backup_dir)

        filename = Path(backup_path).name
        # Format: chroma_backup_YYYYMMDD_HHMMSS.tar.gz
        assert filename.startswith("chroma_backup_")
        timestamp_part = filename.replace("chroma_backup_", "").replace(".tar.gz", "")
        # Should be parseable as datetime
        datetime.strptime(timestamp_part, "%Y%m%d_%H%M%S")


# ==============================================================================
# Cycle 2: Backup Restoration
# ==============================================================================


class TestBackupRestoration:
    """Test backup restoration functionality."""

    def test_restore_backup_recreates_database(self, valid_backup, restore_dir):
        """RED: Restore should recreate full database from backup."""
        backup = VectorDBBackup()
        success = backup.restore_backup(valid_backup, restore_dir)

        assert success is True
        # Check that database files exist
        restored_files = list(Path(restore_dir).rglob("*"))
        assert len(restored_files) > 0

    def test_restore_backup_recreates_sqlite_file(self, valid_backup, restore_dir):
        """RED: Restored database should contain chroma.sqlite3."""
        backup = VectorDBBackup()
        backup.restore_backup(valid_backup, restore_dir)

        # Find chroma.sqlite3 in restored directory (may be nested)
        sqlite_files = list(Path(restore_dir).rglob("chroma.sqlite3"))
        assert len(sqlite_files) > 0

    def test_restore_with_nonexistent_backup_raises_error(self, restore_dir):
        """RED: Should raise FileNotFoundError for missing backup."""
        backup = VectorDBBackup()

        with pytest.raises(FileNotFoundError):
            backup.restore_backup("/nonexistent/backup.tar.gz", restore_dir)

    def test_restore_with_invalid_backup_raises_error(self, invalid_backup, restore_dir):
        """RED: Should raise ValueError for corrupted backup."""
        backup = VectorDBBackup()

        with pytest.raises(ValueError, match="Invalid backup"):
            backup.restore_backup(invalid_backup, restore_dir)


# ==============================================================================
# Cycle 3: Backup Listing & Metadata
# ==============================================================================


class TestBackupListing:
    """Test backup listing and metadata extraction."""

    def test_list_backups_returns_backup_info(self, backup_dir_with_backups):
        """RED: Should list all backups with metadata."""
        backup = VectorDBBackup()
        backups = backup.list_backups(backup_dir_with_backups)

        assert len(backups) == 3
        assert all(isinstance(b, BackupInfo) for b in backups)
        assert all(hasattr(b, "path") for b in backups)
        assert all(hasattr(b, "created_at") for b in backups)
        assert all(hasattr(b, "size_mb") for b in backups)

    def test_list_backups_sorted_by_newest_first(self, backup_dir_with_backups):
        """RED: Backups should be sorted newest to oldest."""
        backup = VectorDBBackup()
        backups = backup.list_backups(backup_dir_with_backups)

        timestamps = [b.created_at for b in backups]
        assert timestamps == sorted(timestamps, reverse=True)

    def test_list_backups_calculates_size_mb(self, backup_dir_with_backups):
        """RED: Should calculate backup size in megabytes."""
        backup = VectorDBBackup()
        backups = backup.list_backups(backup_dir_with_backups)

        for b in backups:
            assert b.size_mb >= 0  # Can be 0.0 for very small files
            assert isinstance(b.size_mb, float)

    def test_list_backups_empty_directory_returns_empty_list(self, backup_dir):
        """RED: Empty directory should return empty list."""
        backup = VectorDBBackup()
        backups = backup.list_backups(backup_dir)

        assert backups == []


# ==============================================================================
# Cycle 4: Backup Validation
# ==============================================================================


class TestBackupValidation:
    """Test backup integrity validation."""

    def test_validate_backup_checks_integrity(self, valid_backup):
        """RED: Should validate backup has required files."""
        backup = VectorDBBackup()
        is_valid = backup.validate_backup(valid_backup)

        assert is_valid is True

    def test_validate_backup_detects_missing_files(self, incomplete_backup):
        """RED: Should detect missing chroma.sqlite3."""
        backup = VectorDBBackup()
        is_valid = backup.validate_backup(incomplete_backup)

        assert is_valid is False

    def test_validate_backup_detects_corrupted_archive(self, corrupted_backup):
        """RED: Should detect corrupted tar.gz."""
        backup = VectorDBBackup()
        is_valid = backup.validate_backup(corrupted_backup)

        assert is_valid is False

    def test_validate_nonexistent_backup_returns_false(self):
        """RED: Nonexistent backup should return False (not raise error)."""
        backup = VectorDBBackup()
        is_valid = backup.validate_backup("/nonexistent/backup.tar.gz")

        assert is_valid is False


# ==============================================================================
# Cycle 5: Backup Cleanup
# ==============================================================================


class TestBackupCleanup:
    """Test old backup cleanup functionality."""

    def test_cleanup_keeps_newest_n_backups(self, backup_dir_with_10_backups):
        """RED: Should keep only N newest backups."""
        backup = VectorDBBackup()
        deleted_count = backup.cleanup_old_backups(backup_dir_with_10_backups, keep_count=5)

        remaining = list(Path(backup_dir_with_10_backups).glob("chroma_backup_*.tar.gz"))
        assert len(remaining) == 5
        assert deleted_count == 5

    def test_cleanup_deletes_oldest_first(self, backup_dir_with_backups):
        """RED: Should delete oldest backups first."""
        backup = VectorDBBackup()
        before = backup.list_backups(backup_dir_with_backups)
        oldest_path = before[-1].path

        backup.cleanup_old_backups(backup_dir_with_backups, keep_count=2)

        assert not Path(oldest_path).exists()

    def test_cleanup_with_fewer_backups_than_keep_count_deletes_nothing(self, backup_dir_with_backups):
        """RED: Should not delete if backups <= keep_count."""
        backup = VectorDBBackup()
        deleted_count = backup.cleanup_old_backups(backup_dir_with_backups, keep_count=10)

        assert deleted_count == 0
        remaining = list(Path(backup_dir_with_backups).glob("chroma_backup_*.tar.gz"))
        assert len(remaining) == 3

    def test_cleanup_returns_deleted_count(self, backup_dir_with_10_backups):
        """RED: Should return number of deleted backups."""
        backup = VectorDBBackup()
        deleted_count = backup.cleanup_old_backups(backup_dir_with_10_backups, keep_count=7)

        assert deleted_count == 3
