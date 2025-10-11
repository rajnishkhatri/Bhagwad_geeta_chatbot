"""Tests for ground truth validation system.

Following TDD approach - these tests are written BEFORE implementation.
"""

from pathlib import Path

import pytest

from bhagavad_gita_chatbot.data.parser import GitaDataParser
from bhagavad_gita_chatbot.evaluation.ground_truth_validator import (
    GroundTruthValidator,
    ValidationResult,
)
from bhagavad_gita_chatbot.evaluation.models import QAPair, QADataset


class TestGroundTruthValidator:
    """Test suite for ground truth validation."""

    @pytest.fixture
    def verse_parser(self) -> GitaDataParser:
        """Create verse parser for validation."""
        from pathlib import Path

        return GitaDataParser(data_path=Path("Gita/Bhagwat-Gita-Infinity"))

    @pytest.fixture
    def validator(self, verse_parser: GitaDataParser) -> GroundTruthValidator:
        """Create ground truth validator."""
        return GroundTruthValidator(verse_parser)

    @pytest.fixture
    def valid_qa_pair(self) -> QAPair:
        """Create a valid Q&A pair that references existing verse."""
        return QAPair(
            chapter=2,
            verse=47,
            question="What does BG 2.47 teach about karma?",
            answer="You have a right to perform your prescribed duty, but not to the fruits of action.",
            language="en",
        )

    @pytest.fixture
    def invalid_verse_qa_pair(self) -> QAPair:
        """Create Q&A pair referencing non-existent verse."""
        # Use valid chapter but invalid verse number (beyond what exists)
        return QAPair(
            chapter=18,  # Valid chapter
            verse=999,  # Invalid verse (Chapter 18 has only 78 verses)
            question="What does verse 18.999 say?",
            answer="This verse does not exist.",
            language="en",
        )

    def test_should_validate_verse_exists_when_valid_reference(
        self, validator: GroundTruthValidator, valid_qa_pair: QAPair
    ):
        """RED phase: Valid verse references should pass validation."""
        result = validator.validate_qa_pair(valid_qa_pair)

        assert result.is_valid is True
        assert result.verse_exists is True
        assert "verse_not_found" not in result.issues

    def test_should_flag_nonexistent_verse_when_invalid_reference(
        self, validator: GroundTruthValidator, invalid_verse_qa_pair: QAPair
    ):
        """RED phase: Non-existent verses should be flagged."""
        result = validator.validate_qa_pair(invalid_verse_qa_pair)

        assert result.is_valid is False
        assert result.verse_exists is False
        assert "verse_not_found" in result.issues

    def test_should_check_answer_grounding_when_validating(
        self, validator: GroundTruthValidator, valid_qa_pair: QAPair
    ):
        """RED phase: Answer should be grounded in verse content."""
        result = validator.validate_qa_pair(valid_qa_pair)

        assert hasattr(result, "grounding_score")
        assert 0.0 <= result.grounding_score <= 1.0
        assert result.grounding_score > 0.3  # Should have some keyword overlap

    def test_should_flag_low_grounding_when_answer_unrelated(self, validator: GroundTruthValidator):
        """RED phase: Unrelated answers should be flagged."""
        unrelated_pair = QAPair(
            chapter=2,
            verse=47,
            question="What is karma yoga?",
            answer="The sky is blue and grass is green.",  # Unrelated answer
            language="en",
        )

        result = validator.validate_qa_pair(unrelated_pair)

        assert result.grounding_score < 0.3  # Low score for unrelated content
        assert "low_grounding" in result.issues or result.confidence < 0.7

    def test_should_validate_language_consistency_when_checking(self, validator: GroundTruthValidator):
        """RED phase: Question and answer must be in same language."""
        mixed_language_pair = QAPair(
            chapter=2,
            verse=47,
            question="What is karma yoga?",  # English question
            answer="कर्म योग का अर्थ है...",  # Hindi answer
            language="en",  # Claims to be English
        )

        result = validator.validate_qa_pair(mixed_language_pair)

        assert "language_mismatch" in result.issues or result.confidence < 0.8

    def test_should_reject_incomplete_pairs_when_validating(self, validator: GroundTruthValidator):
        """RED phase: Empty or too-short text should be rejected."""
        short_question_pair = QAPair(
            chapter=2, verse=47, question="What?", answer="You have the right to work.", language="en"
        )

        result = validator.validate_qa_pair(short_question_pair)

        # Very short questions (< 10 chars) should reduce confidence
        assert result.confidence < 1.0 or "short_question" in result.issues

    def test_should_calculate_confidence_score_when_validating(
        self, validator: GroundTruthValidator, valid_qa_pair: QAPair
    ):
        """RED phase: Should provide overall confidence score."""
        result = validator.validate_qa_pair(valid_qa_pair)

        assert hasattr(result, "confidence")
        assert 0.0 <= result.confidence <= 1.0
        assert result.confidence > 0.7  # Valid pair should have high confidence

    def test_should_validate_dataset_in_batch_when_requested(
        self, validator: GroundTruthValidator, valid_qa_pair: QAPair, invalid_verse_qa_pair: QAPair
    ):
        """RED phase: Should validate entire dataset efficiently."""
        dataset = QADataset(pairs=[valid_qa_pair, invalid_verse_qa_pair], language="en", source="test")

        report = validator.validate_dataset(dataset)

        assert report.total_pairs == 2
        assert report.valid_pairs == 1
        assert report.invalid_pairs == 1
        assert report.validation_rate >= 0.0
        assert len(report.flagged_pairs) == 1

    def test_should_generate_validation_report_when_complete(
        self, validator: GroundTruthValidator, valid_qa_pair: QAPair
    ):
        """RED phase: Should generate comprehensive validation report."""
        dataset = QADataset(pairs=[valid_qa_pair] * 10, language="en", source="test")

        report = validator.validate_dataset(dataset)

        assert hasattr(report, "statistics")
        assert "verse_existence_rate" in report.statistics
        assert "average_grounding_score" in report.statistics
        assert "average_confidence" in report.statistics

    def test_should_track_validation_issues_by_type(
        self, validator: GroundTruthValidator, invalid_verse_qa_pair: QAPair
    ):
        """RED phase: Should categorize issues by type."""
        dataset = QADataset(pairs=[invalid_verse_qa_pair] * 5, language="en", source="test")

        report = validator.validate_dataset(dataset)

        assert hasattr(report, "issues_by_type")
        assert "verse_not_found" in report.issues_by_type
        assert report.issues_by_type["verse_not_found"] >= 5


class TestValidationResult:
    """Test suite for ValidationResult model."""

    def test_should_create_validation_result_with_all_fields(self):
        """RED phase: ValidationResult should have required fields."""
        result = ValidationResult(
            is_valid=True,
            verse_exists=True,
            grounding_score=0.85,
            confidence=0.90,
            issues=[],
            verse_id="BG_2.47",
        )

        assert result.is_valid is True
        assert result.verse_exists is True
        assert result.grounding_score == 0.85
        assert result.confidence == 0.90
        assert len(result.issues) == 0

    def test_should_mark_invalid_when_issues_present(self):
        """RED phase: Result should be invalid if issues found."""
        result = ValidationResult(
            is_valid=False,
            verse_exists=False,
            grounding_score=0.0,
            confidence=0.0,
            issues=["verse_not_found"],
            verse_id="BG_19.999",
        )

        assert result.is_valid is False
        assert len(result.issues) > 0
