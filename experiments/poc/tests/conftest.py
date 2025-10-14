"""Pytest configuration for POC tests."""

import sys
from pathlib import Path

# Add parent directory to sys.path so we can import database_poc
poc_dir = Path(__file__).parent.parent
sys.path.insert(0, str(poc_dir))
