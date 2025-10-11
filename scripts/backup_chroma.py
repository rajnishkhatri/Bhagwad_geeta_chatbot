#!/usr/bin/env python3
"""CLI script for ChromaDB backup and recovery operations.

Commands:
    backup      Create new backup of ChromaDB
    restore     Restore database from backup
    list        List all available backups
    validate    Validate backup integrity
    cleanup     Delete old backups (retention policy)

Usage:
    python scripts/backup_chroma.py backup
    python scripts/backup_chroma.py restore <backup-path>
    python scripts/backup_chroma.py list
    python scripts/backup_chroma.py validate <backup-path>
    python scripts/backup_chroma.py cleanup --keep 5
"""

import sys
from pathlib import Path

import click

from bhagavad_gita_chatbot.vector_db.backup import VectorDBBackup

# Default paths
DEFAULT_DB_PATH = "./data/chroma_db"
DEFAULT_BACKUP_DIR = "./data/backups"
DEFAULT_RESTORE_DIR = "./data/restored"


@click.group()
def cli():
    """ChromaDB backup and recovery management tool."""
    pass


@cli.command()
@click.option(
    "--db-path",
    default=DEFAULT_DB_PATH,
    help="Path to ChromaDB directory",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
)
@click.option(
    "--backup-dir",
    default=DEFAULT_BACKUP_DIR,
    help="Directory to store backups",
    type=click.Path(file_okay=False, dir_okay=True),
)
def backup(db_path: str, backup_dir: str):
    """Create a new backup of ChromaDB."""
    try:
        backup_tool = VectorDBBackup()
        backup_path = backup_tool.create_backup(db_path, backup_dir)

        click.echo(click.style("✓ Backup created successfully!", fg="green"))
        click.echo(f"  Path: {backup_path}")

        # Show backup size
        size_mb = Path(backup_path).stat().st_size / (1024 * 1024)
        click.echo(f"  Size: {size_mb:.2f} MB")

    except FileNotFoundError as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"), err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(click.style(f"✗ Unexpected error: {e}", fg="red"), err=True)
        sys.exit(1)


@cli.command()
@click.option(
    "--backup-dir",
    default=DEFAULT_BACKUP_DIR,
    help="Directory containing backups",
    type=click.Path(file_okay=False, dir_okay=True),
)
def list(backup_dir: str):
    """List all available backups with metadata."""
    try:
        backup_tool = VectorDBBackup()
        backups = backup_tool.list_backups(backup_dir)

        if not backups:
            click.echo("No backups found.")
            return

        click.echo(f"\nFound {len(backups)} backup(s):\n")

        for i, backup_info in enumerate(backups, 1):
            click.echo(f"{i}. {Path(backup_info.path).name}")
            click.echo(f"   Created: {backup_info.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            click.echo(f"   Size: {backup_info.size_mb:.2f} MB")
            click.echo(f"   Path: {backup_info.path}")
            click.echo()

    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"), err=True)
        sys.exit(1)


@cli.command()
@click.argument("backup_path", type=click.Path())
@click.option(
    "--restore-dir",
    default=DEFAULT_RESTORE_DIR,
    help="Directory to restore database to",
    type=click.Path(file_okay=False, dir_okay=True),
)
def restore(backup_path: str, restore_dir: str):
    """Restore ChromaDB from a backup archive."""
    try:
        backup_tool = VectorDBBackup()

        click.echo(f"Restoring backup from: {backup_path}")
        click.echo(f"Restore directory: {restore_dir}")

        success = backup_tool.restore_backup(backup_path, restore_dir)

        if success:
            click.echo(click.style("✓ Restore complete!", fg="green"))
            click.echo(f"  Database restored to: {restore_dir}")
        else:
            click.echo(click.style("✗ Restore failed", fg="red"), err=True)
            sys.exit(1)

    except FileNotFoundError as e:
        click.echo(click.style(f"✗ Error: Backup not found - {e}", fg="red"), err=True)
        sys.exit(1)
    except ValueError as e:
        click.echo(click.style(f"✗ Error: Invalid backup - {e}", fg="red"), err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(click.style(f"✗ Unexpected error: {e}", fg="red"), err=True)
        sys.exit(1)


@cli.command()
@click.argument("backup_path", type=click.Path())
def validate(backup_path: str):
    """Validate backup integrity."""
    try:
        backup_tool = VectorDBBackup()
        is_valid = backup_tool.validate_backup(backup_path)

        if is_valid:
            click.echo(click.style(f"✓ Backup is valid: {backup_path}", fg="green"))
        else:
            click.echo(click.style(f"✗ Backup is invalid: {backup_path}", fg="red"))
            sys.exit(1)

    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"), err=True)
        sys.exit(1)


@cli.command()
@click.option(
    "--backup-dir",
    default=DEFAULT_BACKUP_DIR,
    help="Directory containing backups",
    type=click.Path(file_okay=False, dir_okay=True),
)
@click.option(
    "--keep",
    default=5,
    type=int,
    help="Number of most recent backups to keep",
)
def cleanup(backup_dir: str, keep: int):
    """Delete old backups, keeping only N most recent."""
    try:
        backup_tool = VectorDBBackup()

        click.echo(f"Cleaning up old backups in: {backup_dir}")
        click.echo(f"Keeping {keep} most recent backup(s)...")

        deleted_count = backup_tool.cleanup_old_backups(backup_dir, keep_count=keep)

        if deleted_count == 0:
            click.echo(click.style("✓ No cleanup needed", fg="green"))
        else:
            click.echo(click.style(f"✓ Deleted {deleted_count} old backup(s)", fg="green"))

    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"), err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()
