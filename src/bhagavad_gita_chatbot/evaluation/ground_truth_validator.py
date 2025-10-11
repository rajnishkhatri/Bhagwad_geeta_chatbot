"""Ground truth validation for Q&A datasets.

This module validates Q&A pairs against the Bhagavad Gita verse dataset to ensure:
- Verses referenced actually exist
- Answers are grounded in verse content
- Language consistency
- Completeness and quality
"""

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Dict, List

from pydantic import BaseModel

from bhagavad_gita_chatbot.data.parser import GitaDataParser
from bhagavad_gita_chatbot.evaluation.models import QADataset, QAPair


@dataclass
class ValidationResult:
    """Result of validating a single Q&A pair."""

    is_valid: bool
    verse_exists: bool
    grounding_score: float
    confidence: float
    issues: List[str]
    verse_id: str


class ValidationReport(BaseModel):
    """Report for validating an entire dataset."""

    total_pairs: int
    valid_pairs: int
    invalid_pairs: int
    validation_rate: float
    flagged_pairs: List[Dict]
    statistics: Dict[str, float]
    issues_by_type: Dict[str, int]

    model_config = {"frozen": False}


class GroundTruthValidator:
    """Validator for Q&A dataset ground truth quality."""

    def __init__(self, verse_parser: GitaDataParser):
        """Initialize validator with verse parser.

        Args:
            verse_parser: GitaDataParser for loading verse content
        """
        self.verse_parser = verse_parser
        self._verse_cache: Dict[str, any] = {}

    def validate_qa_pair(self, pair: QAPair) -> ValidationResult:
        """Validate a single Q&A pair.

        Args:
            pair: QAPair to validate

        Returns:
            ValidationResult with validation details
        """
        issues = []
        verse_id = pair.verse_id

        # Check 1: Verse existence
        verse_exists = self._check_verse_exists(pair.chapter, pair.verse)
        if not verse_exists:
            issues.append("verse_not_found")

        # Check 2: Answer grounding (only if verse exists)
        grounding_score = 0.0
        if verse_exists:
            grounding_score = self._calculate_grounding_score(pair)
            if grounding_score < 0.3:
                issues.append("low_grounding")

        # Check 3: Language consistency
        if not self._check_language_consistency(pair):
            issues.append("language_mismatch")

        # Check 4: Completeness
        if len(pair.question) < 10:
            issues.append("short_question")
        if len(pair.answer) < 20:
            issues.append("short_answer")

        # Calculate overall confidence
        confidence = self._calculate_confidence(verse_exists, grounding_score, len(issues))

        # Determine validity
        is_valid = verse_exists and grounding_score >= 0.3 and len(issues) <= 2

        return ValidationResult(
            is_valid=is_valid,
            verse_exists=verse_exists,
            grounding_score=grounding_score,
            confidence=confidence,
            issues=issues,
            verse_id=verse_id,
        )

    def validate_dataset(self, dataset: QADataset) -> ValidationReport:
        """Validate entire dataset in batch.

        Args:
            dataset: QADataset to validate

        Returns:
            ValidationReport with comprehensive statistics
        """
        results = []
        flagged_pairs = []
        issues_counter = Counter()

        for pair in dataset.pairs:
            result = self.validate_qa_pair(pair)
            results.append(result)

            # Track flagged pairs
            if not result.is_valid or result.confidence < 0.7:
                flagged_pairs.append(
                    {
                        "verse_id": result.verse_id,
                        "question": pair.question[:100],  # Truncate for report
                        "issues": result.issues,
                        "confidence": result.confidence,
                        "grounding_score": result.grounding_score,
                    }
                )

            # Count issues by type
            for issue in result.issues:
                issues_counter[issue] += 1

        # Calculate statistics
        valid_count = sum(1 for r in results if r.is_valid)
        invalid_count = len(results) - valid_count

        verse_existence_rate = sum(1 for r in results if r.verse_exists) / len(results)
        avg_grounding = sum(r.grounding_score for r in results) / len(results)
        avg_confidence = sum(r.confidence for r in results) / len(results)

        statistics = {
            "verse_existence_rate": verse_existence_rate,
            "average_grounding_score": avg_grounding,
            "average_confidence": avg_confidence,
        }

        return ValidationReport(
            total_pairs=len(results),
            valid_pairs=valid_count,
            invalid_pairs=invalid_count,
            validation_rate=valid_count / len(results),
            flagged_pairs=flagged_pairs,
            statistics=statistics,
            issues_by_type=dict(issues_counter),
        )

    def _check_verse_exists(self, chapter: int, verse: int) -> bool:
        """Check if verse exists in dataset.

        Args:
            chapter: Chapter number
            verse: Verse number

        Returns:
            True if verse exists, False otherwise
        """
        verse_id = f"BG{chapter}.{verse}"

        # Check cache first
        if verse_id in self._verse_cache:
            return self._verse_cache[verse_id] is not None

        # Try to load verse
        try:
            verse_data = self.verse_parser.load_verse(chapter, verse)
            # Parser returns None for non-existent verses
            if verse_data is None:
                self._verse_cache[verse_id] = None
                return False
            self._verse_cache[verse_id] = verse_data
            return True
        except (FileNotFoundError, ValueError, KeyError, Exception):
            self._verse_cache[verse_id] = None
            return False

    def _calculate_grounding_score(self, pair: QAPair) -> float:
        """Calculate how well answer is grounded in verse content.

        Uses keyword overlap as a simple heuristic.

        Args:
            pair: QAPair to check

        Returns:
            Score between 0.0 and 1.0
        """
        verse_id = f"BG{pair.chapter}.{pair.verse}"

        # Load verse content from cache
        verse_data = self._verse_cache.get(verse_id)
        if not verse_data:
            return 0.0

        # Extract text content from verse (translations and commentaries)
        verse_texts = []

        # Add translations (use correct attribute names from VerseData model)
        if hasattr(verse_data, "translation_english") and verse_data.translation_english:
            verse_texts.append(verse_data.translation_english.lower())
        if hasattr(verse_data, "translation_hindi") and verse_data.translation_hindi:
            verse_texts.append(verse_data.translation_hindi.lower())

        # Add Sanskrit text and transliteration
        if hasattr(verse_data, "slok") and verse_data.slok:
            verse_texts.append(verse_data.slok.lower())
        if hasattr(verse_data, "transliteration") and verse_data.transliteration:
            verse_texts.append(verse_data.transliteration.lower())

        # Add commentaries (sample first 500 chars each to avoid over-weighting)
        if hasattr(verse_data, "commentaries") and verse_data.commentaries:
            for commentary in verse_data.commentaries.values():
                if hasattr(commentary, "english_commentary") and commentary.english_commentary:
                    verse_texts.append(commentary.english_commentary[:500].lower())
                if hasattr(commentary, "hindi_commentary") and commentary.hindi_commentary:
                    verse_texts.append(commentary.hindi_commentary[:500].lower())

        # Combine all verse content
        verse_content = " ".join(verse_texts)

        # Extract keywords from answer (words > 3 chars, excluding common words)
        answer_lower = pair.answer.lower()
        stop_words = {
            "the",
            "and",
            "is",
            "are",
            "was",
            "were",
            "that",
            "this",
            "with",
            "for",
            "from",
            "have",
            "has",
            "been",
        }

        answer_words = [
            word
            for word in re.findall(r"\b\w+\b", answer_lower)
            if len(word) > 3 and word not in stop_words
        ]

        if not answer_words:
            return 0.0

        # Calculate overlap ratio
        matched_words = sum(1 for word in answer_words if word in verse_content)
        overlap_ratio = matched_words / len(answer_words)

        return min(overlap_ratio, 1.0)

    def _check_language_consistency(self, pair: QAPair) -> bool:
        """Check if question and answer are in same language.

        Uses simple heuristic: check for Devanagari script in both or neither.

        Args:
            pair: QAPair to check

        Returns:
            True if consistent, False otherwise
        """
        # Devanagari Unicode range: U+0900 to U+097F
        devanagari_pattern = re.compile(r"[\u0900-\u097F]")

        has_devanagari_q = bool(devanagari_pattern.search(pair.question))
        has_devanagari_a = bool(devanagari_pattern.search(pair.answer))

        # Both should have or both should not have Devanagari
        return has_devanagari_q == has_devanagari_a

    def _calculate_confidence(self, verse_exists: bool, grounding_score: float, issue_count: int) -> float:
        """Calculate overall confidence score.

        Args:
            verse_exists: Whether verse exists
            grounding_score: Grounding score (0-1)
            issue_count: Number of issues found

        Returns:
            Confidence score (0-1)
        """
        if not verse_exists:
            return 0.0

        # Base confidence from grounding
        confidence = grounding_score

        # Penalty for issues (each issue reduces confidence by 0.1)
        confidence -= issue_count * 0.1

        return max(0.0, min(confidence, 1.0))
