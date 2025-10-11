"""Pydantic models for Q&A dataset management.

This module defines data structures for:
- Individual Q&A pairs with validation
- Dataset collections with statistics
- LangSmith-compatible metadata
"""

import re
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field, computed_field, field_validator


class QAPair(BaseModel):
    """Model for a single Q&A pair from the Bhagavad Gita dataset.

    Attributes:
        chapter: Chapter number (1-18)
        verse: Verse number (>= 1)
        question: The question text
        answer: The answer text
        language: Language code (en, hi, gu)
        query_type: Automatically classified query type
    """

    chapter: int = Field(..., ge=1, le=18, description="Chapter number (1-18)")
    verse: int = Field(..., ge=1, description="Verse number (must be >= 1)")
    question: str = Field(..., min_length=1, description="Question text")
    answer: str = Field(..., min_length=1, description="Answer text")
    language: Literal["en", "hi", "gu"] = Field(..., description="Language code")

    @computed_field  # type: ignore[misc]
    @property
    def verse_id(self) -> str:
        """Generate verse ID in format BG_X.Y."""
        return f"BG_{self.chapter}.{self.verse}"

    @computed_field  # type: ignore[misc]
    @property
    def query_type(self) -> Literal["verse_lookup", "thematic", "philosophical"]:
        """Automatically classify query type based on question pattern."""
        question_lower = self.question.lower()

        # Verse lookup patterns
        verse_patterns = [
            r"show me.*chapter.*verse",
            r"chapter\s+\d+.*verse\s+\d+",
            r"bg\s+\d+\.\d+",
            r"\d+:\d+",
            r"verse\s+\d+",
        ]
        for pattern in verse_patterns:
            if re.search(pattern, question_lower):
                return "verse_lookup"

        # Philosophical patterns (how to, help me, guide me)
        philosophical_patterns = [
            r"how (do|can|should) i",
            r"how to",
            r"help me",
            r"guide me",
            r"overcome",
            r"deal with",
            r"find peace",
        ]
        for pattern in philosophical_patterns:
            if re.search(pattern, question_lower):
                return "philosophical"

        # Thematic patterns (what is, explain, define)
        thematic_patterns = [r"what (is|are|does)", r"explain", r"define", r"describe", r"tell me about", r"meaning"]
        for pattern in thematic_patterns:
            if re.search(pattern, question_lower):
                return "thematic"

        # Default to thematic if no match
        return "thematic"

    @field_validator("chapter")
    @classmethod
    def validate_chapter(cls, v: int) -> int:
        """Validate chapter number is between 1 and 18."""
        if not 1 <= v <= 18:
            raise ValueError(f"chapter must be between 1 and 18, got {v}")
        return v

    @field_validator("verse")
    @classmethod
    def validate_verse(cls, v: int) -> int:
        """Validate verse number is positive."""
        if v < 1:
            raise ValueError(f"verse must be >= 1, got {v}")
        return v

    model_config = {"frozen": False}


class QADataset(BaseModel):
    """Collection of Q&A pairs with statistics and metadata.

    Attributes:
        pairs: List of QAPair objects
        language: Primary language of the dataset
        source: Source identifier (e.g., "Bhagavad-Gita-QA")
        validation_info: Optional validation metadata
    """

    pairs: List[QAPair] = Field(..., description="List of Q&A pairs")
    language: Literal["en", "hi", "gu"] = Field(..., description="Dataset language")
    source: str = Field(default="Bhagavad-Gita-QA", description="Dataset source")
    validation_info: Optional[Dict] = Field(default=None, description="Validation metadata")

    @computed_field  # type: ignore[misc]
    @property
    def total_pairs(self) -> int:
        """Total number of Q&A pairs in dataset."""
        return len(self.pairs)

    @computed_field  # type: ignore[misc]
    @property
    def total_chapters(self) -> int:
        """Number of unique chapters represented in dataset."""
        return len(set(pair.chapter for pair in self.pairs))

    @computed_field  # type: ignore[misc]
    @property
    def pairs_by_chapter(self) -> Dict[int, List[QAPair]]:
        """Group Q&A pairs by chapter number."""
        grouped: Dict[int, List[QAPair]] = {}
        for pair in self.pairs:
            if pair.chapter not in grouped:
                grouped[pair.chapter] = []
            grouped[pair.chapter].append(pair)
        return grouped

    @computed_field  # type: ignore[misc]
    @property
    def statistics(self) -> Dict:
        """Calculate dataset statistics."""
        query_type_counts: Dict[str, int] = {}
        for pair in self.pairs:
            query_type = pair.query_type
            query_type_counts[query_type] = query_type_counts.get(query_type, 0) + 1

        return {
            "total_pairs": self.total_pairs,
            "total_chapters": self.total_chapters,
            "query_types": query_type_counts,
            "language": self.language,
            "source": self.source,
        }

    model_config = {"frozen": False}
