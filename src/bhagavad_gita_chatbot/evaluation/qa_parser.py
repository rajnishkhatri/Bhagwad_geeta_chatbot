"""Q&A dataset CSV parser with validation.

This module provides parsing functionality for Bhagavad-Gita-QA CSV files.
"""

import csv
from pathlib import Path
from typing import Dict, List, Literal

from pydantic import ValidationError

from bhagavad_gita_chatbot.evaluation.models import QAPair, QADataset


class QAParser:
    """Parser for Q&A CSV files with validation and error handling."""

    def __init__(self, validate_verses: bool = False):
        """Initialize parser.

        Args:
            validate_verses: Whether to validate verses against existing dataset
        """
        self.validate_verses = validate_verses
        self.errors: List[Dict] = []

    def parse(self, csv_path: Path, language: Literal["en", "hi", "gu"]) -> QADataset:
        """Parse a single Q&A CSV file.

        Args:
            csv_path: Path to CSV file
            language: Language code (en, hi, gu)

        Returns:
            QADataset with parsed Q&A pairs
        """
        self.errors = []  # Reset errors for each parse
        pairs: List[QAPair] = []

        with open(csv_path, encoding="utf-8-sig") as f:  # utf-8-sig handles BOM
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, start=2):  # Start at 2 (1 is header)
                try:
                    pair = QAPair(
                        chapter=int(row["chapter_no"]),
                        verse=int(row["verse_no"]),
                        question=row["question"],
                        answer=row["answer"],
                        language=language,
                    )
                    pairs.append(pair)
                except (ValidationError, ValueError, KeyError) as e:
                    self.errors.append({"row": row_num, "data": row, "error": str(e)})

        # Create dataset with validation info if verse validation enabled
        validation_info = None
        if self.validate_verses:
            validation_info = {
                "validated": True,
                "errors_count": len(self.errors),
                "total_rows": len(pairs) + len(self.errors),
            }

        return QADataset(pairs=pairs, language=language, source="Bhagavad-Gita-QA", validation_info=validation_info)

    def parse_all_languages(self, root_path: Path) -> Dict[str, QADataset]:
        """Parse Q&A files for all languages.

        Args:
            root_path: Root directory containing language subdirectories

        Returns:
            Dictionary mapping language codes to datasets
        """
        datasets: Dict[str, QADataset] = {}

        # Language mapping: directory name -> language code
        language_map = {"English": "en", "Hindi": "hi", "Gujarati": "gu"}

        for dir_name, lang_code in language_map.items():
            lang_dir = root_path / dir_name
            if lang_dir.exists():
                # Look for CSV file in language directory
                csv_files = list(lang_dir.glob("*.csv"))
                if csv_files:
                    dataset = self.parse(csv_files[0], lang_code)  # type: ignore[arg-type]
                    datasets[lang_code] = dataset

        return datasets
