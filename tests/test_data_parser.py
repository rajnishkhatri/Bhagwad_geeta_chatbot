"""Tests for data parsing and validation from Bhagwat-Gita-Infinity dataset."""

import json
from pathlib import Path
from typing import Any

import pytest

from bhagavad_gita_chatbot.data.models import VerseData, ChapterData, Commentary
from bhagavad_gita_chatbot.data.parser import GitaDataParser, DataValidator


# Test fixtures
@pytest.fixture
def sample_verse_data() -> dict[str, Any]:
    """Sample verse data for testing."""
    return {
        "_id": "BG1.1",
        "chapter": 1,
        "verse": 1,
        "slok": "धृतराष्ट्र उवाच |\nधर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः |",
        "transliteration": "dhṛtarāṣṭra uvāca .\ndharmakṣetre kurukṣetre samavetā yuyutsavaḥ .",
        "tej": {
            "author": "Swami Tejomayananda",
            "ht": "।।1.1।।धृतराष्ट्र ने कहा -- हे संजय !"
        },
        "siva": {
            "author": "Swami Sivananda",
            "et": "1.1 Dhritarashtra said...",
            "ec": "1.1 धर्मक्षेत्रे on the holy plain..."
        }
    }


@pytest.fixture
def sample_chapter_data() -> dict[str, Any]:
    """Sample chapter data for testing."""
    return {
        "chapter_number": 2,
        "verses_count": 72,
        "name": "सांख्ययोग",
        "translation": "Sankhya Yoga",
        "transliteration": "Sānkhya Yog",
        "meaning": {
            "en": "Transcendental Knowledge",
            "hi": "गीता का सार"
        },
        "summary": {
            "en": "The second chapter of the Bhagavad Gita...",
            "hi": "भगवद गीता का दूसरा अध्याय..."
        }
    }


@pytest.fixture
def gita_data_path(tmp_path: Path) -> Path:
    """Create temporary Gita data directory structure."""
    gita_dir = tmp_path / "Gita" / "Bhagwat-Gita-Infinity"
    (gita_dir / "slok").mkdir(parents=True)
    (gita_dir / "chapter").mkdir(parents=True)
    return gita_dir


class TestCommentary:
    """Tests for Commentary data model."""

    def test_commentary_creation(self):
        """Test creating a Commentary instance."""
        commentary = Commentary(
            author="Swami Sivananda",
            english_translation="Test translation",
            english_commentary="Test commentary",
            hindi_translation="हिंदी अनुवाद",
            hindi_commentary="हिंदी टिप्पणी",
            sanskrit_commentary="संस्कृत टिप्पणी"
        )
        assert commentary.author == "Swami Sivananda"
        assert commentary.english_translation == "Test translation"

    def test_commentary_optional_fields(self):
        """Test Commentary with optional fields."""
        commentary = Commentary(author="Test Author")
        assert commentary.english_translation is None
        assert commentary.english_commentary is None


class TestVerseData:
    """Tests for VerseData data model."""

    def test_verse_data_creation(self, sample_verse_data: dict[str, Any]):
        """Test creating a VerseData instance."""
        verse = VerseData(
            id="BG1.1",
            chapter=1,
            verse=1,
            slok="Test slok",
            transliteration="test transliteration",
            commentaries={}
        )
        assert verse.id == "BG1.1"
        assert verse.chapter == 1
        assert verse.verse == 1

    def test_verse_data_validation_positive_chapter(self):
        """Test that chapter number must be positive."""
        with pytest.raises(ValueError):
            VerseData(
                id="BG0.1",
                chapter=0,
                verse=1,
                slok="Test",
                transliteration="test",
                commentaries={}
            )

    def test_verse_data_validation_positive_verse(self):
        """Test that verse number must be positive."""
        with pytest.raises(ValueError):
            VerseData(
                id="BG1.0",
                chapter=1,
                verse=0,
                slok="Test",
                transliteration="test",
                commentaries={}
            )

    def test_verse_data_validation_chapter_range(self):
        """Test that chapter number must be between 1 and 18."""
        with pytest.raises(ValueError):
            VerseData(
                id="BG19.1",
                chapter=19,
                verse=1,
                slok="Test",
                transliteration="test",
                commentaries={}
            )


class TestChapterData:
    """Tests for ChapterData data model."""

    def test_chapter_data_creation(self, sample_chapter_data: dict[str, Any]):
        """Test creating a ChapterData instance."""
        chapter = ChapterData(
            chapter_number=2,
            verses_count=72,
            name="सांख्ययोग",
            translation="Sankhya Yoga",
            transliteration="Sānkhya Yog",
            meaning_en="Transcendental Knowledge",
            meaning_hi="गीता का सार",
            summary_en="Test summary",
            summary_hi="परीक्षण सारांश"
        )
        assert chapter.chapter_number == 2
        assert chapter.verses_count == 72
        assert chapter.name == "सांख्ययोग"

    def test_chapter_data_validation_chapter_range(self):
        """Test that chapter number must be between 1 and 18."""
        with pytest.raises(ValueError):
            ChapterData(
                chapter_number=20,
                verses_count=72,
                name="Test",
                translation="Test",
                transliteration="Test",
                meaning_en="Test",
                meaning_hi="Test",
                summary_en="Test",
                summary_hi="Test"
            )

    def test_chapter_data_validation_positive_verses(self):
        """Test that verses_count must be positive."""
        with pytest.raises(ValueError):
            ChapterData(
                chapter_number=2,
                verses_count=-1,
                name="Test",
                translation="Test",
                transliteration="Test",
                meaning_en="Test",
                meaning_hi="Test",
                summary_en="Test",
                summary_hi="Test"
            )


class TestGitaDataParser:
    """Tests for GitaDataParser."""

    def test_parser_initialization(self):
        """Test parser initialization with data path."""
        parser = GitaDataParser(data_path="./Gita/Bhagwat-Gita-Infinity")
        assert parser.data_path == Path("./Gita/Bhagwat-Gita-Infinity")

    def test_parse_verse_json(self, sample_verse_data: dict[str, Any]):
        """Test parsing verse JSON data."""
        parser = GitaDataParser(data_path="./test")
        verse = parser._parse_verse_json(sample_verse_data)

        assert verse.id == "BG1.1"
        assert verse.chapter == 1
        assert verse.verse == 1
        assert verse.slok == sample_verse_data["slok"]
        assert verse.transliteration == sample_verse_data["transliteration"]
        assert "tej" in verse.commentaries
        assert "siva" in verse.commentaries

    def test_parse_verse_commentaries(self, sample_verse_data: dict[str, Any]):
        """Test parsing commentaries from verse data."""
        parser = GitaDataParser(data_path="./test")
        verse = parser._parse_verse_json(sample_verse_data)

        # Check Swami Tejomayananda commentary
        tej_commentary = verse.commentaries["tej"]
        assert tej_commentary.author == "Swami Tejomayananda"
        assert tej_commentary.hindi_translation is not None

        # Check Swami Sivananda commentary
        siva_commentary = verse.commentaries["siva"]
        assert siva_commentary.author == "Swami Sivananda"
        assert siva_commentary.english_translation is not None
        assert siva_commentary.english_commentary is not None

    def test_parse_chapter_json(self, sample_chapter_data: dict[str, Any]):
        """Test parsing chapter JSON data."""
        parser = GitaDataParser(data_path="./test")
        chapter = parser._parse_chapter_json(sample_chapter_data)

        assert chapter.chapter_number == 2
        assert chapter.verses_count == 72
        assert chapter.name == "सांख्ययोग"
        assert chapter.translation == "Sankhya Yoga"
        assert chapter.meaning_en == "Transcendental Knowledge"
        assert chapter.meaning_hi == "गीता का सार"

    def test_load_verse_from_file(self, gita_data_path: Path, sample_verse_data: dict[str, Any]):
        """Test loading verse from JSON file."""
        # Create test verse file
        verse_file = gita_data_path / "slok" / "bhagavadgita_chapter_1_slok_1.json"
        with open(verse_file, "w", encoding="utf-8") as f:
            json.dump(sample_verse_data, f)

        parser = GitaDataParser(data_path=str(gita_data_path))
        verse = parser.load_verse(chapter=1, verse_num=1)

        assert verse is not None
        assert verse.chapter == 1
        assert verse.verse == 1

    def test_load_chapter_from_file(self, gita_data_path: Path, sample_chapter_data: dict[str, Any]):
        """Test loading chapter from JSON file."""
        # Create test chapter file
        chapter_file = gita_data_path / "chapter" / "bhagavadgita_chapter_2.json"
        with open(chapter_file, "w", encoding="utf-8") as f:
            json.dump(sample_chapter_data, f)

        parser = GitaDataParser(data_path=str(gita_data_path))
        chapter = parser.load_chapter(chapter_num=2)

        assert chapter is not None
        assert chapter.chapter_number == 2
        assert chapter.verses_count == 72

    def test_load_all_verses(self, gita_data_path: Path, sample_verse_data: dict[str, Any]):
        """Test loading all verses from directory."""
        # Create test verse files for chapter 1
        for i in range(1, 4):  # Create 3 test verses
            verse_data = sample_verse_data.copy()
            verse_data["_id"] = f"BG1.{i}"
            verse_data["verse"] = i
            verse_file = gita_data_path / "slok" / f"bhagavadgita_chapter_1_slok_{i}.json"
            with open(verse_file, "w", encoding="utf-8") as f:
                json.dump(verse_data, f)

        parser = GitaDataParser(data_path=str(gita_data_path))
        verses = parser.load_all_verses()

        assert len(verses) == 3
        assert all(v.chapter == 1 for v in verses)

    def test_load_all_chapters(self, gita_data_path: Path, sample_chapter_data: dict[str, Any]):
        """Test loading all chapters from directory."""
        # Create test chapter files
        for i in range(1, 4):  # Create 3 test chapters
            chapter_data = sample_chapter_data.copy()
            chapter_data["chapter_number"] = i
            chapter_file = gita_data_path / "chapter" / f"bhagavadgita_chapter_{i}.json"
            with open(chapter_file, "w", encoding="utf-8") as f:
                json.dump(chapter_data, f)

        parser = GitaDataParser(data_path=str(gita_data_path))
        chapters = parser.load_all_chapters()

        assert len(chapters) == 3
        assert {c.chapter_number for c in chapters} == {1, 2, 3}


class TestDataValidator:
    """Tests for DataValidator."""

    def test_validate_verse_count_by_chapter(self):
        """Test validating verse counts match expected counts per chapter."""
        # Expected verse counts for all 18 chapters (Bhagwat-Gita-Infinity dataset)
        expected_counts = {
            1: 48, 2: 73, 3: 44, 4: 43, 5: 30, 6: 48,
            7: 31, 8: 29, 9: 35, 10: 43, 11: 56, 12: 21,
            13: 36, 14: 28, 15: 21, 16: 25, 17: 29, 18: 79
        }

        validator = DataValidator()
        assert validator.expected_verse_counts == expected_counts

    def test_validate_all_verses_present(self):
        """Test checking if all 737 verses are present."""
        validator = DataValidator()

        # Create test verses for chapter 1 (47 verses)
        test_verses = [
            VerseData(
                id=f"BG1.{i}",
                chapter=1,
                verse=i,
                slok="Test",
                transliteration="test",
                commentaries={}
            )
            for i in range(1, 48)
        ]

        issues = validator.validate_verse_completeness(test_verses)

        # Should have issues for missing chapters 2-18
        assert len(issues) > 0
        assert any("Chapter 2" in issue for issue in issues)

    def test_validate_commentary_authors(self):
        """Test validating known commentary authors."""
        validator = DataValidator()

        # Known authors from the dataset
        known_authors = [
            "Swami Sivananda", "Swami Chinmayananda", "Sri Shankaracharya",
            "Swami Ramsukhdas", "Sri Ramanuja", "A.C. Bhaktivedanta Swami Prabhupada"
        ]

        assert all(author in validator.known_authors for author in known_authors)

    def test_validate_verse_structure(self):
        """Test validating verse has required fields."""
        validator = DataValidator()

        verse = VerseData(
            id="BG1.1",
            chapter=1,
            verse=1,
            slok="Test slok",
            transliteration="test transliteration",
            commentaries={}
        )

        issues = validator.validate_verse_structure(verse)

        # Should have warning about missing commentaries
        assert any("no commentaries" in issue.lower() for issue in issues)

    def test_validate_chapter_verse_count(self):
        """Test validating chapter verse count matches metadata."""
        validator = DataValidator()

        chapter = ChapterData(
            chapter_number=1,
            verses_count=48,  # Updated to match actual dataset
            name="Test",
            translation="Test",
            transliteration="Test",
            meaning_en="Test",
            meaning_hi="Test",
            summary_en="Test",
            summary_hi="Test"
        )

        # Create 48 verses for chapter 1 (updated count)
        verses = [
            VerseData(
                id=f"BG1.{i}",
                chapter=1,
                verse=i,
                slok="Test",
                transliteration="test",
                commentaries={}
            )
            for i in range(1, 49)
        ]

        issues = validator.validate_chapter_verses(chapter, verses)
        assert len(issues) == 0  # Should have no issues

    def test_validate_missing_verses(self):
        """Test detecting missing verses in a chapter."""
        validator = DataValidator()

        chapter = ChapterData(
            chapter_number=1,
            verses_count=48,  # Updated to match actual dataset
            name="Test",
            translation="Test",
            transliteration="Test",
            meaning_en="Test",
            meaning_hi="Test",
            summary_en="Test",
            summary_hi="Test"
        )

        # Create only 45 verses (missing 3)
        verses = [
            VerseData(
                id=f"BG1.{i}",
                chapter=1,
                verse=i,
                slok="Test",
                transliteration="test",
                commentaries={}
            )
            for i in range(1, 46)
        ]

        issues = validator.validate_chapter_verses(chapter, verses)
        assert len(issues) > 0
        assert any("Expected 48 verses" in issue for issue in issues)
