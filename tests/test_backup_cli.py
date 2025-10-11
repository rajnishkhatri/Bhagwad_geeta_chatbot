"""Tests for backup CLI script.

Following TDD approach: RED → GREEN → REFACTOR
All tests written BEFORE implementation.
"""

from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from click.testing import CliRunner


# ==============================================================================
# CLI Tests - Backup Command
# ==============================================================================


class TestBackupCommand:
    """Test backup command functionality."""

    def test_backup_command_creates_backup(self, temp_db, backup_dir):
        """RED: Should create backup when 'backup' command runs."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["backup", "--db-path", temp_db, "--backup-dir", backup_dir])

        assert result.exit_code == 0
        assert "Backup created" in result.output
        # Check that backup file was created
        backups = list(Path(backup_dir).glob("chroma_backup_*.tar.gz"))
        assert len(backups) == 1

    def test_backup_command_shows_backup_path(self, temp_db, backup_dir):
        """RED: Should display path to created backup."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["backup", "--db-path", temp_db, "--backup-dir", backup_dir])

        assert result.exit_code == 0
        assert ".tar.gz" in result.output
        assert "chroma_backup_" in result.output

    def test_backup_command_with_nonexistent_db_fails(self, backup_dir):
        """RED: Should fail gracefully with clear error message."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["backup", "--db-path", "/nonexistent", "--backup-dir", backup_dir])

        assert result.exit_code != 0
        assert "Error" in result.output or "not found" in result.output.lower()

    def test_backup_command_uses_default_paths(self):
        """RED: Should use default paths when not specified."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        # This will fail with default paths not existing, but we check the attempt
        result = runner.invoke(cli, ["backup"])

        # Should attempt to use default paths (may succeed if they exist, or fail otherwise)
        # Either way, command should execute without crashing
        assert result.exit_code in [0, 1]  # Success or expected failure


# ==============================================================================
# CLI Tests - List Command
# ==============================================================================


class TestListCommand:
    """Test list command functionality."""

    def test_list_command_shows_backups(self, backup_dir_with_backups):
        """RED: Should display all available backups."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["list", "--backup-dir", backup_dir_with_backups])

        assert result.exit_code == 0
        assert "chroma_backup_" in result.output
        # Should show 3 backups (count appears in both filename and full path)
        assert result.output.count("chroma_backup_") >= 3

    def test_list_command_shows_metadata(self, backup_dir_with_backups):
        """RED: Should display backup metadata (size, date)."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["list", "--backup-dir", backup_dir_with_backups])

        assert result.exit_code == 0
        # Should show size information
        assert "MB" in result.output or "Size" in result.output
        # Should show some date/time information
        assert any(char.isdigit() for char in result.output)

    def test_list_command_empty_directory_shows_message(self, backup_dir):
        """RED: Should show 'no backups found' message."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["list", "--backup-dir", backup_dir])

        assert result.exit_code == 0
        assert "No backups found" in result.output or "0 backups" in result.output.lower()


# ==============================================================================
# CLI Tests - Restore Command
# ==============================================================================


class TestRestoreCommand:
    """Test restore command functionality."""

    def test_restore_command_restores_backup(self, valid_backup, restore_dir):
        """RED: Should restore backup to specified directory."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["restore", valid_backup, "--restore-dir", restore_dir])

        assert result.exit_code == 0
        assert "Restore complete" in result.output or "Restored" in result.output
        # Check files were restored
        assert len(list(Path(restore_dir).rglob("*"))) > 0

    def test_restore_command_with_nonexistent_backup_fails(self, restore_dir):
        """RED: Should fail gracefully with clear error."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["restore", "/nonexistent.tar.gz", "--restore-dir", restore_dir])

        assert result.exit_code != 0
        assert "Error" in result.output or "not found" in result.output.lower()

    def test_restore_command_with_invalid_backup_fails(self, invalid_backup, restore_dir):
        """RED: Should fail with validation error."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["restore", invalid_backup, "--restore-dir", restore_dir])

        assert result.exit_code != 0
        assert "Invalid" in result.output or "Error" in result.output


# ==============================================================================
# CLI Tests - Validate Command
# ==============================================================================


class TestValidateCommand:
    """Test validate command functionality."""

    def test_validate_command_shows_valid(self, valid_backup):
        """RED: Should show backup is valid."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["validate", valid_backup])

        assert result.exit_code == 0
        assert "valid" in result.output.lower() or "✓" in result.output

    def test_validate_command_shows_invalid(self, corrupted_backup):
        """RED: Should show backup is invalid."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["validate", corrupted_backup])

        assert "invalid" in result.output.lower() or "✗" in result.output or "failed" in result.output.lower()

    def test_validate_command_with_nonexistent_backup(self):
        """RED: Should handle nonexistent backup gracefully."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["validate", "/nonexistent.tar.gz"])

        assert "invalid" in result.output.lower() or "not found" in result.output.lower()


# ==============================================================================
# CLI Tests - Cleanup Command
# ==============================================================================


class TestCleanupCommand:
    """Test cleanup command functionality."""

    def test_cleanup_command_deletes_old_backups(self, backup_dir_with_10_backups):
        """RED: Should delete old backups keeping specified count."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["cleanup", "--backup-dir", backup_dir_with_10_backups, "--keep", "5"])

        assert result.exit_code == 0
        assert "Deleted" in result.output or "Removed" in result.output
        # Check only 5 remain
        remaining = list(Path(backup_dir_with_10_backups).glob("chroma_backup_*.tar.gz"))
        assert len(remaining) == 5

    def test_cleanup_command_shows_deleted_count(self, backup_dir_with_10_backups):
        """RED: Should display number of deleted backups."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["cleanup", "--backup-dir", backup_dir_with_10_backups, "--keep", "7"])

        assert result.exit_code == 0
        assert "3" in result.output  # Should delete 3 backups
        assert "deleted" in result.output.lower() or "removed" in result.output.lower()

    def test_cleanup_command_with_no_deletions(self, backup_dir_with_backups):
        """RED: Should show message when no cleanup needed."""
        from scripts.backup_chroma import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["cleanup", "--backup-dir", backup_dir_with_backups, "--keep", "10"])

        assert result.exit_code == 0
        assert "No cleanup needed" in result.output or "0" in result.output
