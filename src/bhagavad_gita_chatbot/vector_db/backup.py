"""Vector database backup and recovery utilities.

Provides functionality for creating, restoring, validating, and managing
ChromaDB backups with tar.gz compression.
"""

import logging
import tarfile
from datetime import datetime
from pathlib import Path
from typing import Union

from bhagavad_gita_chatbot.vector_db.models import BackupInfo

logger = logging.getLogger(__name__)


class VectorDBBackup:
    """Handles backup and restoration of ChromaDB vector databases.

    Features:
    - Create compressed tar.gz backups with timestamps
    - Restore databases from backup archives
    - List and validate existing backups
    - Cleanup old backups with retention policy
    """

    def create_backup(self, db_path: Union[str, Path], backup_dir: Union[str, Path]) -> str:
        """Create compressed backup of ChromaDB.

        Args:
            db_path: Path to ChromaDB directory
            backup_dir: Directory to store backup

        Returns:
            Path to created backup file

        Raises:
            FileNotFoundError: If db_path doesn't exist
        """
        db_path = Path(db_path)
        backup_dir = Path(backup_dir)

        if not db_path.exists():
            raise FileNotFoundError(f"Database not found: {db_path}")

        backup_dir.mkdir(parents=True, exist_ok=True)

        # Create timestamped filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"chroma_backup_{timestamp}.tar.gz"
        backup_path = backup_dir / backup_filename

        logger.info(f"Creating backup of {db_path} -> {backup_path}")

        # Create compressed archive
        with tarfile.open(backup_path, "w:gz") as tar:
            tar.add(db_path, arcname=db_path.name)

        logger.info(f"Backup created successfully: {backup_path}")

        return str(backup_path)

    def restore_backup(self, backup_path: Union[str, Path], restore_dir: Union[str, Path]) -> bool:
        """Restore ChromaDB from backup archive.

        Args:
            backup_path: Path to backup tar.gz file
            restore_dir: Directory to restore database to

        Returns:
            True if restoration successful

        Raises:
            FileNotFoundError: If backup doesn't exist
            ValueError: If backup is invalid
        """
        backup_path = Path(backup_path)
        restore_dir = Path(restore_dir)

        if not backup_path.exists():
            raise FileNotFoundError(f"Backup not found: {backup_path}")

        # Validate backup first
        if not self.validate_backup(str(backup_path)):
            raise ValueError(f"Invalid backup: {backup_path}")

        logger.info(f"Restoring backup from {backup_path} to {restore_dir}")

        restore_dir.mkdir(parents=True, exist_ok=True)

        # Extract archive
        with tarfile.open(backup_path, "r:gz") as tar:
            tar.extractall(restore_dir)

        logger.info(f"Restore complete: {restore_dir}")

        return True

    def list_backups(self, backup_dir: Union[str, Path]) -> list[BackupInfo]:
        """List all available backups with metadata.

        Args:
            backup_dir: Directory containing backups

        Returns:
            List of BackupInfo objects, sorted newest first
        """
        backup_dir = Path(backup_dir)
        backups = []

        # Find all backup files
        for backup_file in backup_dir.glob("chroma_backup_*.tar.gz"):
            # Parse timestamp from filename
            # Format: chroma_backup_YYYYMMDD_HHMMSS.tar.gz
            try:
                # Remove both .tar and .gz extensions, then extract timestamp
                filename_without_ext = backup_file.name.replace(".tar.gz", "")
                timestamp_str = filename_without_ext.replace("chroma_backup_", "")
                created_at = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")

                # Calculate size in MB
                size_bytes = backup_file.stat().st_size
                size_mb = size_bytes / (1024 * 1024)

                backups.append(
                    BackupInfo(
                        path=str(backup_file),
                        created_at=created_at,
                        size_mb=round(size_mb, 2),
                    )
                )
            except ValueError as e:
                logger.warning(f"Skipping invalid backup filename: {backup_file.name} ({e})")
                continue

        # Sort by newest first
        backups.sort(key=lambda b: b.created_at, reverse=True)

        return backups

    def validate_backup(self, backup_path: Union[str, Path]) -> bool:
        """Validate backup integrity.

        Checks that:
        - File exists and is a valid tar.gz
        - Contains chroma.sqlite3
        - Contains collection directories

        Args:
            backup_path: Path to backup file

        Returns:
            True if backup is valid, False otherwise
        """
        try:
            backup_path = Path(backup_path)

            if not backup_path.exists():
                return False

            # Try to open as tar.gz
            with tarfile.open(backup_path, "r:gz") as tar:
                names = tar.getnames()

                # Must contain chroma.sqlite3
                has_sqlite = any("chroma.sqlite3" in name for name in names)
                if not has_sqlite:
                    logger.warning(f"Backup missing chroma.sqlite3: {backup_path}")
                    return False

                # Should have directory structure (collection dirs)
                has_dirs = any("/" in name for name in names)

                return has_sqlite and has_dirs

        except (tarfile.TarError, OSError) as e:
            logger.warning(f"Invalid backup archive: {backup_path} ({e})")
            return False

    def cleanup_old_backups(self, backup_dir: Union[str, Path], keep_count: int = 5) -> int:
        """Delete old backups, keeping only N most recent.

        Args:
            backup_dir: Directory containing backups
            keep_count: Number of backups to keep (default: 5)

        Returns:
            Number of backups deleted
        """
        backups = self.list_backups(backup_dir)

        if len(backups) <= keep_count:
            logger.info(f"No cleanup needed: {len(backups)} backups <= {keep_count} keep_count")
            return 0

        # Delete oldest backups
        to_delete = backups[keep_count:]
        deleted_count = 0

        for backup in to_delete:
            try:
                Path(backup.path).unlink()
                logger.info(f"Deleted old backup: {backup.path}")
                deleted_count += 1
            except OSError as e:
                logger.error(f"Failed to delete backup {backup.path}: {e}")

        logger.info(f"Cleanup complete: deleted {deleted_count} old backups")

        return deleted_count
