"""Tests for Q&A dataset parser.

Following TDD approach - these tests are written BEFORE implementation.
"""

from pathlib import Path

import pytest

from bhagavad_gita_chatbot.evaluation.models import QAPair, QADataset
from bhagavad_gita_chatbot.evaluation.qa_parser import QAParser


class TestQAPairModel:
    """Test suite for QAPair Pydantic model."""

    def test_should_create_valid_qa_pair_when_all_fields_provided(self):
        """RED phase: Test QAPair creation with valid data."""
        qa_pair = QAPair(
            chapter=1,
            verse=1,
            question="Why does Dhritarashtra ask Sanjaya to describe the battlefield?",
            answer="Dhritarashtra is blind, both physically and symbolically.",
            language="en",
        )

        assert qa_pair.chapter == 1
        assert qa_pair.verse == 1
        assert qa_pair.language == "en"
        assert len(qa_pair.question) > 0
        assert len(qa_pair.answer) > 0

    def test_should_generate_verse_id_when_qa_pair_created(self):
        """RED phase: Test automatic verse_id generation."""
        qa_pair = QAPair(
            chapter=2, verse=47, question="What is karma yoga?", answer="Action without attachment.", language="en"
        )

        assert qa_pair.verse_id == "BG_2.47"

    def test_should_validate_chapter_range_when_out_of_bounds(self):
        """RED phase: Test chapter validation (1-18)."""
        with pytest.raises(ValueError, match="chapter"):
            QAPair(chapter=0, verse=1, question="Test", answer="Test", language="en")

        with pytest.raises(ValueError, match="chapter"):
            QAPair(chapter=19, verse=1, question="Test", answer="Test", language="en")

    def test_should_validate_verse_number_when_negative(self):
        """RED phase: Test verse validation (>= 1)."""
        with pytest.raises(ValueError, match="verse"):
            QAPair(chapter=1, verse=0, question="Test", answer="Test", language="en")

        with pytest.raises(ValueError, match="verse"):
            QAPair(chapter=1, verse=-1, question="Test", answer="Test", language="en")

    def test_should_validate_language_code_when_invalid(self):
        """RED phase: Test language validation (en, hi, gu)."""
        with pytest.raises(ValueError):
            QAPair(chapter=1, verse=1, question="Test", answer="Test", language="fr")

    def test_should_handle_hindi_text_when_language_is_hindi(self):
        """RED phase: Test Hindi text handling."""
        qa_pair = QAPair(
            chapter=1,
            verse=1,
            question="अध्याय १, श्लोक १ में धृतराष्ट्र किससे बात कर रहे हैं?",
            answer="धृतराष्ट्र संजय से बात कर रहे हैं।",
            language="hi",
        )

        assert qa_pair.language == "hi"
        assert "धृतराष्ट्र" in qa_pair.question
        assert "संजय" in qa_pair.answer

    def test_should_classify_query_type_when_verse_reference_present(self):
        """RED phase: Test automatic query type classification."""
        qa_pair = QAPair(
            chapter=2,
            verse=47,
            question="Show me Chapter 2, Verse 47",
            answer="कर्मण्येवाधिकारस्ते...",
            language="en",
        )

        assert qa_pair.query_type == "verse_lookup"

    def test_should_classify_query_type_when_what_is_pattern(self):
        """RED phase: Test thematic query classification."""
        qa_pair = QAPair(
            chapter=2, verse=47, question="What is karma yoga?", answer="Action without attachment.", language="en"
        )

        assert qa_pair.query_type == "thematic"

    def test_should_classify_query_type_when_how_to_pattern(self):
        """RED phase: Test philosophical query classification."""
        qa_pair = QAPair(
            chapter=2,
            verse=47,
            question="How do I overcome fear of failure?",
            answer="Focus on action, not results.",
            language="en",
        )

        assert qa_pair.query_type == "philosophical"


class TestQADatasetModel:
    """Test suite for QADataset Pydantic model."""

    def test_should_create_dataset_when_qa_pairs_provided(self):
        """RED phase: Test QADataset creation."""
        pairs = [
            QAPair(chapter=1, verse=1, question="Q1", answer="A1", language="en"),
            QAPair(chapter=2, verse=47, question="Q2", answer="A2", language="en"),
        ]

        dataset = QADataset(pairs=pairs, language="en", source="test")

        assert len(dataset.pairs) == 2
        assert dataset.language == "en"
        assert dataset.total_pairs == 2

    def test_should_group_by_chapter_when_dataset_created(self):
        """RED phase: Test chapter grouping."""
        pairs = [
            QAPair(chapter=1, verse=1, question="Q1", answer="A1", language="en"),
            QAPair(chapter=1, verse=2, question="Q2", answer="A2", language="en"),
            QAPair(chapter=2, verse=1, question="Q3", answer="A3", language="en"),
        ]

        dataset = QADataset(pairs=pairs, language="en", source="test")

        assert dataset.total_chapters == 2
        assert 1 in dataset.pairs_by_chapter
        assert 2 in dataset.pairs_by_chapter
        assert len(dataset.pairs_by_chapter[1]) == 2
        assert len(dataset.pairs_by_chapter[2]) == 1

    def test_should_calculate_statistics_when_dataset_created(self):
        """RED phase: Test statistics calculation."""
        pairs = [
            QAPair(chapter=1, verse=1, question="Show me verse 1.1", answer="A1", language="en"),
            QAPair(chapter=1, verse=2, question="What is dharma?", answer="A2", language="en"),
            QAPair(chapter=2, verse=1, question="How do I find peace?", answer="A3", language="en"),
        ]

        dataset = QADataset(pairs=pairs, language="en", source="test")
        stats = dataset.statistics

        assert stats["total_pairs"] == 3
        assert stats["total_chapters"] == 2
        assert "verse_lookup" in stats["query_types"]
        assert "thematic" in stats["query_types"]
        assert "philosophical" in stats["query_types"]


class TestQAParser:
    """Test suite for QAParser CSV parser."""

    @pytest.fixture
    def sample_csv_path(self, tmp_path: Path) -> Path:
        """Create a sample CSV file for testing."""
        csv_content = """chapter_no,verse_no,question,answer
1,1,Why does Dhritarashtra ask Sanjaya to describe the battlefield?,"Dhritarashtra is blind, both physically and symbolically."
1,1,What is the significance of Kurukshetra being described as 'sacred soil' in the verse?,Kurukshetra is referred to as 'sacred soil' because it is not only a battleground.
2,47,What does this verse teach about karma?,It teaches us to focus on our actions and duty without attachment to results.
"""
        csv_file = tmp_path / "test_qa.csv"
        csv_file.write_text(csv_content, encoding="utf-8")
        return csv_file

    @pytest.fixture
    def hindi_csv_path(self, tmp_path: Path) -> Path:
        """Create a Hindi CSV file for testing."""
        csv_content = """chapter_no,verse_no,question,answer
1,1,"अध्याय १, श्लोक १ में धृतराष्ट्र किससे बात कर रहे हैं?",धृतराष्ट्र संजय से बात कर रहे हैं।
1,1,धृतराष्ट्र ने कुरुक्षेत्र को किस विशेषण से संबोधित किया है?,"धृतराष्ट्र ने कुरुक्षेत्र को 'धर्मक्षेत्र' कहा है।"
"""
        csv_file = tmp_path / "test_qa_hindi.csv"
        csv_file.write_text(csv_content, encoding="utf-8")
        return csv_file

    def test_should_parse_csv_file_when_valid_format(self, sample_csv_path: Path):
        """RED phase: Test basic CSV parsing."""
        parser = QAParser()
        dataset = parser.parse(sample_csv_path, language="en")

        assert isinstance(dataset, QADataset)
        assert dataset.total_pairs == 3
        assert dataset.language == "en"

    def test_should_handle_utf8_encoding_when_hindi_text(self, hindi_csv_path: Path):
        """RED phase: Test UTF-8 encoding for Hindi."""
        parser = QAParser()
        dataset = parser.parse(hindi_csv_path, language="hi")

        assert dataset.total_pairs == 2
        assert dataset.language == "hi"
        assert any("धृतराष्ट्र" in pair.question for pair in dataset.pairs)

    def test_should_skip_invalid_rows_when_parsing(self, tmp_path: Path):
        """RED phase: Test error handling for invalid rows."""
        csv_content = """chapter_no,verse_no,question,answer
1,1,Valid question,Valid answer
99,1,Invalid chapter,Answer
1,-1,Invalid verse,Answer
1,1,Valid question 2,Valid answer 2
"""
        csv_file = tmp_path / "invalid.csv"
        csv_file.write_text(csv_content)

        parser = QAParser()
        dataset = parser.parse(csv_file, language="en")

        assert dataset.total_pairs == 2  # Only valid rows
        assert len(parser.errors) == 2  # Two invalid rows

    def test_should_validate_against_verse_dataset_when_enabled(self, sample_csv_path: Path):
        """RED phase: Test verse validation against existing dataset."""
        parser = QAParser(validate_verses=True)

        # This will check if verses exist in the parsed dataset from Task 2.1
        dataset = parser.parse(sample_csv_path, language="en")

        # Should have validation metadata
        assert hasattr(dataset, "validation_info")

    def test_should_parse_all_three_languages_when_directory_provided(self, tmp_path: Path):
        """RED phase: Test parsing multiple language files."""
        # Create directory structure similar to actual dataset
        en_dir = tmp_path / "English"
        hi_dir = tmp_path / "Hindi"
        gu_dir = tmp_path / "Gujarati"

        en_dir.mkdir()
        hi_dir.mkdir()
        gu_dir.mkdir()

        (en_dir / "english.csv").write_text("chapter_no,verse_no,question,answer\n1,1,Q1,A1\n", encoding="utf-8")
        (hi_dir / "hindi.csv").write_text("chapter_no,verse_no,question,answer\n1,1,Q1_hi,A1_hi\n", encoding="utf-8")
        (gu_dir / "gujarati.csv").write_text("chapter_no,verse_no,question,answer\n1,1,Q1_gu,A1_gu\n", encoding="utf-8")

        parser = QAParser()
        datasets = parser.parse_all_languages(tmp_path)

        assert len(datasets) == 3
        assert "en" in datasets
        assert "hi" in datasets
        assert "gu" in datasets
