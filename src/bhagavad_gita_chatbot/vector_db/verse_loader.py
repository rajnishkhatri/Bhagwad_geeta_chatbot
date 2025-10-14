"""Load verse data from JSON files for enriching search results.

This module handles loading and caching of verse data from the Gita dataset,
providing complete verse content for search results.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class VerseLoader:
    """Loads and caches verse data from Gita JSON files."""

    def __init__(
        self,
        data_dir: str = "/Users/rajnishkhatri/Documents/dev_task/Gita/Bhagwat-Gita-Infinity/slok",
    ):
        """Initialize verse loader.

        Args:
            data_dir: Directory containing verse JSON files

        Raises:
            ValueError: If data directory doesn't exist
        """
        self.data_dir = Path(data_dir)
        if not self.data_dir.exists():
            raise ValueError(f"Data directory not found: {data_dir}")

        # Cache for loaded verses
        self._verse_cache: Dict[str, Dict[str, Any]] = {}
        self._commentary_cache: Dict[str, Dict[str, Any]] = {}

        logger.info(f"VerseLoader initialized with data_dir: {data_dir}")

    def get_verse_data(self, chapter: int, verse: int) -> Optional[Dict[str, Any]]:
        """Get complete verse data for a given chapter and verse.

        Args:
            chapter: Chapter number (1-18)
            verse: Verse number

        Returns:
            Complete verse data dict or None if not found
        """
        verse_id = f"BG{chapter}.{verse}"

        # Check cache first
        if verse_id in self._verse_cache:
            return self._verse_cache[verse_id]

        # Load from file
        try:
            filename = f"bhagavadgita_chapter_{chapter}_slok_{verse}.json"
            filepath = self.data_dir / filename

            if not filepath.exists():
                logger.warning(f"Verse file not found: {filepath}")
                return None

            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Cache for future use
            self._verse_cache[verse_id] = data
            return data

        except Exception as e:
            logger.error(f"Error loading verse {verse_id}: {e}")
            return None

    def extract_verse_fields(self, verse_data: Dict[str, Any]) -> Dict[str, str]:
        """Extract relevant fields from raw verse data.

        Args:
            verse_data: Raw verse data from JSON

        Returns:
            Extracted fields dict with sanskrit, english, hindi etc.
        """
        if not verse_data:
            return {
                "sanskrit": "",
                "transliteration": "",
                "english": "",
                "hindi": "",
            }

        # Extract Sanskrit and transliteration
        sanskrit = verse_data.get("slok", "")
        transliteration = verse_data.get("transliteration", "")

        # Extract English translation (try multiple sources)
        english = ""
        if "siva" in verse_data and "et" in verse_data["siva"]:
            english = verse_data["siva"]["et"]
        elif "purohit" in verse_data and "et" in verse_data["purohit"]:
            english = verse_data["purohit"]["et"]
        elif "adi" in verse_data and "et" in verse_data["adi"]:
            english = verse_data["adi"]["et"]

        # Clean up English text (remove verse numbering)
        if english and english.startswith(f"{verse_data.get('chapter', '')}.{verse_data.get('verse', '')}"):
            parts = english.split(" ", 1)
            if len(parts) > 1:
                english = parts[1]

        # Extract Hindi translation
        hindi = ""
        if "tej" in verse_data and "ht" in verse_data["tej"]:
            hindi = verse_data["tej"]["ht"]
        elif "rams" in verse_data and "ht" in verse_data["rams"]:
            hindi = verse_data["rams"]["ht"]

        # Clean up Hindi text (remove verse numbering)
        if hindi and "।।" in hindi[:20]:
            parts = hindi.split("।।", 2)
            if len(parts) > 2:
                hindi = parts[2].strip()

        return {
            "sanskrit": sanskrit,
            "transliteration": transliteration,
            "english": english,
            "hindi": hindi,
        }

    def get_commentary_by_author(
        self, chapter: int, verse: int, author_key: str
    ) -> Optional[Dict[str, str]]:
        """Get commentary for a specific author.

        Args:
            chapter: Chapter number
            verse: Verse number
            author_key: Author key (e.g., "siva", "chinmay", "rams")

        Returns:
            Commentary data or None if not found
        """
        verse_data = self.get_verse_data(chapter, verse)
        if not verse_data:
            return None

        if author_key not in verse_data:
            return None

        commentary = verse_data[author_key]

        # Extract author name
        author_name = commentary.get("author", "Unknown")

        # Get English commentary
        english_commentary = commentary.get("ec", "")
        if not english_commentary:
            english_commentary = commentary.get("et", "")

        # Get Hindi commentary
        hindi_commentary = commentary.get("hc", "")
        if not hindi_commentary:
            hindi_commentary = commentary.get("ht", "")

        return {
            "author": author_name,
            "english": english_commentary,
            "hindi": hindi_commentary,
        }


# Module-level singleton instance
_verse_loader: Optional[VerseLoader] = None


def get_verse_loader() -> VerseLoader:
    """Get or create singleton verse loader instance.

    Returns:
        VerseLoader instance
    """
    global _verse_loader
    if _verse_loader is None:
        _verse_loader = VerseLoader()
    return _verse_loader