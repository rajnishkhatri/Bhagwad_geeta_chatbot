"""Tests for commentary preprocessing and flattened index generation."""

import pytest
from typing import Any

from bhagavad_gita_chatbot.data.models import VerseData, Commentary
from bhagavad_gita_chatbot.data.preprocessor import (
    CommentaryChunk,
    TextNormalizer,
    CommentaryPreprocessor,
    FlattenedIndex
)


# Test fixtures
@pytest.fixture
def sample_verse() -> VerseData:
    """Sample verse with multiple commentaries for testing."""
    return VerseData(
        id="BG2.47",
        chapter=2,
        verse=47,
        slok="कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
        transliteration="karmaṇy-evādhikāras te mā phaleṣu kadācana",
        commentaries={
            "siva": Commentary(
                author="Swami Sivananda",
                english_translation="You have a right to perform your duty only",
                english_commentary="This verse emphasizes the importance of action without attachment to results."
            ),
            "chin": Commentary(
                author="Swami Chinmayananda",
                english_translation="Thy right is to work only",
                hindi_translation="तुम्हारा अधिकार केवल कर्म में है",
                hindi_commentary="यह श्लोक कर्म योग का सार बताता है।"
            )
        }
    )


@pytest.fixture
def sample_verse_with_sanskrit() -> VerseData:
    """Sample verse with Sanskrit commentary."""
    return VerseData(
        id="BG1.1",
        chapter=1,
        verse=1,
        slok="धृतराष्ट्र उवाच",
        transliteration="dhṛtarāṣṭra uvāca",
        commentaries={
            "shankar": Commentary(
                author="Sri Shankaracharya",
                english_commentary="The blind king asks Sanjaya...",
                sanskrit_commentary="धृतराष्ट्रः पृच्छति"
            )
        }
    )


class TestTextNormalizer:
    """Tests for text normalization utilities."""

    def test_clean_whitespace(self):
        """Test whitespace normalization."""
        normalizer = TextNormalizer()

        text = "This   has    extra   spaces"
        result = normalizer.normalize_whitespace(text)
        assert result == "This has extra spaces"

    def test_clean_newlines(self):
        """Test newline normalization."""
        normalizer = TextNormalizer()

        text = "Line 1\n\n\nLine 2\n\nLine 3"
        result = normalizer.normalize_whitespace(text)
        assert "\n\n\n" not in result
        assert "Line 1" in result and "Line 2" in result

    def test_clean_devanagari_text(self):
        """Test cleaning Devanagari (Sanskrit/Hindi) text."""
        normalizer = TextNormalizer()

        # Text with extra spaces and punctuation
        text = "धर्मक्षेत्रे  कुरुक्षेत्रे  ।।"
        result = normalizer.clean_devanagari(text)

        assert "  " not in result  # No double spaces
        assert len(result) > 0

    def test_clean_iast_transliteration(self):
        """Test cleaning IAST transliteration text."""
        normalizer = TextNormalizer()

        # IAST with extra spaces and periods
        text = "karmaṇy-evādhikāras te  mā phaleṣu ."
        result = normalizer.clean_transliteration(text)

        assert "  " not in result
        assert result.strip() == result  # No leading/trailing whitespace

    def test_clean_english_text(self):
        """Test cleaning English text."""
        normalizer = TextNormalizer()

        text = "  This is  a test.  \n\n  With extra   spacing.  "
        result = normalizer.clean_english(text)

        assert result.strip() == result
        assert "  " not in result

    def test_normalize_empty_string(self):
        """Test normalization of empty string."""
        normalizer = TextNormalizer()

        assert normalizer.normalize_whitespace("") == ""
        assert normalizer.clean_english("   ") == ""

    def test_normalize_unicode_normalization(self):
        """Test Unicode normalization (NFC form)."""
        normalizer = TextNormalizer()

        # Test that diacritics are properly normalized
        text = "karmaṇy"  # May have combining characters
        result = normalizer.normalize_unicode(text)

        assert len(result) > 0
        assert isinstance(result, str)


class TestCommentaryChunk:
    """Tests for CommentaryChunk data model."""

    def test_chunk_creation_english(self):
        """Test creating a commentary chunk with English text."""
        chunk = CommentaryChunk(
            verse_id="BG2.47",
            chapter=2,
            verse=47,
            author="Swami Sivananda",
            text="You have a right to perform your duty only",
            language="en",
            content_type="translation",
            verse_text="कर्मण्येवाधिकारस्ते",
            transliteration="karmaṇy-evādhikāras te"
        )

        assert chunk.verse_id == "BG2.47"
        assert chunk.author == "Swami Sivananda"
        assert chunk.language == "en"
        assert chunk.content_type == "translation"

    def test_chunk_creation_hindi(self):
        """Test creating a commentary chunk with Hindi text."""
        chunk = CommentaryChunk(
            verse_id="BG2.47",
            chapter=2,
            verse=47,
            author="Swami Chinmayananda",
            text="तुम्हारा अधिकार केवल कर्म में है",
            language="hi",
            content_type="translation",
            verse_text="कर्मण्येवाधिकारस्ते",
            transliteration="karmaṇy-evādhikāras te"
        )

        assert chunk.language == "hi"
        assert "तुम्हारा" in chunk.text

    def test_chunk_validation_language(self):
        """Test that language must be valid."""
        with pytest.raises(ValueError):
            CommentaryChunk(
                verse_id="BG2.47",
                chapter=2,
                verse=47,
                author="Test",
                text="Test",
                language="invalid",  # Invalid language code
                content_type="translation",
                verse_text="test",
                transliteration="test"
            )

    def test_chunk_validation_content_type(self):
        """Test that content_type must be valid."""
        with pytest.raises(ValueError):
            CommentaryChunk(
                verse_id="BG2.47",
                chapter=2,
                verse=47,
                author="Test",
                text="Test",
                language="en",
                content_type="invalid",  # Invalid content type
                verse_text="test",
                transliteration="test"
            )

    def test_chunk_to_dict(self):
        """Test converting chunk to dictionary."""
        chunk = CommentaryChunk(
            verse_id="BG2.47",
            chapter=2,
            verse=47,
            author="Swami Sivananda",
            text="Test text",
            language="en",
            content_type="translation",
            verse_text="कर्मण्येवाधिकारस्ते",
            transliteration="karmaṇy-evādhikāras te"
        )

        data = chunk.model_dump()
        assert data["verse_id"] == "BG2.47"
        assert data["author"] == "Swami Sivananda"
        assert data["language"] == "en"


class TestCommentaryPreprocessor:
    """Tests for commentary preprocessing logic."""

    def test_preprocessor_initialization(self):
        """Test preprocessor initialization."""
        preprocessor = CommentaryPreprocessor()
        assert preprocessor is not None
        assert isinstance(preprocessor.normalizer, TextNormalizer)

    def test_extract_chunks_from_verse(self, sample_verse: VerseData):
        """Test extracting commentary chunks from a verse."""
        preprocessor = CommentaryPreprocessor()
        chunks = preprocessor.extract_chunks(sample_verse)

        # Should have chunks for both commentaries
        # siva: english_translation, english_commentary
        # chin: english_translation, hindi_translation, hindi_commentary
        assert len(chunks) >= 4

        # Check chunk properties
        for chunk in chunks:
            assert chunk.verse_id == "BG2.47"
            assert chunk.chapter == 2
            assert chunk.verse == 47
            assert len(chunk.text) > 0

    def test_extract_chunks_filters_empty_content(self, sample_verse: VerseData):
        """Test that empty commentary fields are not included."""
        preprocessor = CommentaryPreprocessor()
        chunks = preprocessor.extract_chunks(sample_verse)

        # All chunks should have non-empty text
        for chunk in chunks:
            assert chunk.text.strip() != ""

    def test_extract_chunks_with_sanskrit(self, sample_verse_with_sanskrit: VerseData):
        """Test extracting chunks with Sanskrit commentary."""
        preprocessor = CommentaryPreprocessor()
        chunks = preprocessor.extract_chunks(sample_verse_with_sanskrit)

        # Find Sanskrit chunk
        sanskrit_chunks = [c for c in chunks if c.language == "sa"]
        assert len(sanskrit_chunks) > 0

        sanskrit_chunk = sanskrit_chunks[0]
        assert sanskrit_chunk.author == "Sri Shankaracharya"
        assert sanskrit_chunk.content_type == "commentary"

    def test_chunk_includes_verse_context(self, sample_verse: VerseData):
        """Test that chunks include verse text and transliteration."""
        preprocessor = CommentaryPreprocessor()
        chunks = preprocessor.extract_chunks(sample_verse)

        for chunk in chunks:
            assert chunk.verse_text == sample_verse.slok
            assert chunk.transliteration == sample_verse.transliteration

    def test_normalize_chunk_text(self):
        """Test text normalization during chunk extraction."""
        preprocessor = CommentaryPreprocessor()

        verse = VerseData(
            id="BG1.1",
            chapter=1,
            verse=1,
            slok="test",
            transliteration="test",
            commentaries={
                "test": Commentary(
                    author="Test Author",
                    english_translation="  Text   with   extra   spaces  "
                )
            }
        )

        chunks = preprocessor.extract_chunks(verse)

        # Text should be normalized (no extra spaces)
        assert len(chunks) > 0
        assert "   " not in chunks[0].text
        assert chunks[0].text.strip() == chunks[0].text


class TestFlattenedIndex:
    """Tests for flattened index creation and management."""

    def test_index_creation(self):
        """Test creating an empty flattened index."""
        index = FlattenedIndex()
        assert index is not None
        assert len(index.chunks) == 0

    def test_add_chunks_to_index(self, sample_verse: VerseData):
        """Test adding commentary chunks to index."""
        preprocessor = CommentaryPreprocessor()
        chunks = preprocessor.extract_chunks(sample_verse)

        index = FlattenedIndex()
        index.add_chunks(chunks)

        assert len(index.chunks) > 0
        assert len(index.chunks) == len(chunks)

    def test_build_index_from_verses(self, sample_verse: VerseData, sample_verse_with_sanskrit: VerseData):
        """Test building complete index from multiple verses."""
        index = FlattenedIndex()
        verses = [sample_verse, sample_verse_with_sanskrit]

        index.build_from_verses(verses)

        # Should have chunks from both verses
        assert len(index.chunks) > 4

        # Check verse IDs are present
        verse_ids = {chunk.verse_id for chunk in index.chunks}
        assert "BG2.47" in verse_ids
        assert "BG1.1" in verse_ids

    def test_filter_by_language(self, sample_verse: VerseData):
        """Test filtering chunks by language."""
        index = FlattenedIndex()
        index.build_from_verses([sample_verse])

        english_chunks = index.filter_by_language("en")
        assert len(english_chunks) > 0
        assert all(c.language == "en" for c in english_chunks)

        hindi_chunks = index.filter_by_language("hi")
        assert len(hindi_chunks) > 0
        assert all(c.language == "hi" for c in hindi_chunks)

    def test_filter_by_author(self, sample_verse: VerseData):
        """Test filtering chunks by author."""
        index = FlattenedIndex()
        index.build_from_verses([sample_verse])

        siva_chunks = index.filter_by_author("Swami Sivananda")
        assert len(siva_chunks) > 0
        assert all("Sivananda" in c.author for c in siva_chunks)

    def test_filter_by_chapter(self, sample_verse: VerseData, sample_verse_with_sanskrit: VerseData):
        """Test filtering chunks by chapter."""
        index = FlattenedIndex()
        index.build_from_verses([sample_verse, sample_verse_with_sanskrit])

        chapter1_chunks = index.filter_by_chapter(1)
        assert len(chapter1_chunks) > 0
        assert all(c.chapter == 1 for c in chapter1_chunks)

        chapter2_chunks = index.filter_by_chapter(2)
        assert len(chapter2_chunks) > 0
        assert all(c.chapter == 2 for c in chapter2_chunks)

    def test_get_chunk_by_verse_id(self, sample_verse: VerseData):
        """Test retrieving chunks by verse ID."""
        index = FlattenedIndex()
        index.build_from_verses([sample_verse])

        chunks = index.get_chunks_by_verse("BG2.47")
        assert len(chunks) > 0
        assert all(c.verse_id == "BG2.47" for c in chunks)

    def test_export_to_list(self, sample_verse: VerseData):
        """Test exporting index to list of dictionaries."""
        index = FlattenedIndex()
        index.build_from_verses([sample_verse])

        data = index.to_list()

        assert isinstance(data, list)
        assert len(data) > 0
        assert all(isinstance(item, dict) for item in data)
        assert all("verse_id" in item for item in data)
        assert all("text" in item for item in data)

    def test_get_statistics(self, sample_verse: VerseData, sample_verse_with_sanskrit: VerseData):
        """Test getting index statistics."""
        index = FlattenedIndex()
        index.build_from_verses([sample_verse, sample_verse_with_sanskrit])

        stats = index.get_statistics()

        assert "total_chunks" in stats
        assert "verses_count" in stats
        assert "languages" in stats
        assert "authors" in stats
        assert "content_types" in stats

        assert stats["total_chunks"] > 0
        assert stats["verses_count"] == 2
        assert "en" in stats["languages"]
