"""Comprehensive tests for embedding generation module.

Following TDD approach with tests for:
- Embedding model loading and generation
- Context-aware template generation
- Chunk size optimization
- Batch processing and caching
- Integration tests
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

from bhagavad_gita_chatbot.data.models import VerseData
from bhagavad_gita_chatbot.embeddings.cache import EmbeddingCache
from bhagavad_gita_chatbot.embeddings.embedder import SentenceTransformerEmbedder
from bhagavad_gita_chatbot.embeddings.generator import EmbeddingGenerator
from bhagavad_gita_chatbot.embeddings.models import EmbeddingChunk, EmbeddingResult
from bhagavad_gita_chatbot.embeddings.optimizer import ChunkOptimizer
from bhagavad_gita_chatbot.embeddings.templates import (
    CommentaryEmbeddingTemplate,
    QAEmbeddingTemplate,
    VerseEmbeddingTemplate,
    extract_keywords_from_verse,
)


@pytest.fixture
def sample_verse():
    """Sample verse for testing."""
    from bhagavad_gita_chatbot.data.models import Commentary

    # Create sample commentaries with translations
    commentaries = {
        "siva": Commentary(
            author="Swami Sivananda",
            english_translation="Your right is to work only, but never to its fruits",
            english_commentary="This verse teaches about karma yoga...",
        ),
        "tej": Commentary(
            author="Swami Tejomayananda",
            hindi_translation="कर्म करने में ही तुम्हारा अधिकार है",
            hindi_commentary="यह श्लोक कर्म योग के बारे में सिखाता है...",
        ),
    }

    return VerseData(
        id="BG2.47",
        chapter=2,
        verse=47,
        slok="कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
        transliteration="karmaṇyevādhikāraste mā phaleṣu kadācana",
        commentaries=commentaries,
    )


@pytest.fixture
def temp_cache():
    """Temporary cache for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        cache_path = Path(tmpdir) / "test_cache.db"
        cache = EmbeddingCache(str(cache_path))
        yield cache
        cache.close()


@pytest.fixture
def chunk_optimizer():
    """Chunk optimizer with test settings."""
    return ChunkOptimizer(
        min_chunk_size=100,
        max_chunk_size=1200,
        chunk_overlap=100,
    )


class TestVerseEmbeddingTemplate:
    """Test verse embedding template generation."""

    def test_verse_template_format(self, sample_verse):
        """Test verse template creates correct format."""
        print("sample_verse", sample_verse)
        text = VerseEmbeddingTemplate.create(sample_verse)
        print("verse text", text)
        # Check required components
        assert "Bhagavad Gita Chapter 2 Verse 47" in text
        assert "Sanskrit:" in text
        assert sample_verse.text_sanskrit in text
        assert "Transliteration:" in text
        assert sample_verse.transliteration in text
        assert "English:" in text
        assert sample_verse.translation_english in text
        assert "Hindi:" in text
        assert sample_verse.translation_hindi in text
        assert "Verse ID: BG2.47" in text

    def test_verse_template_multilingual_content(self, sample_verse):
        """Test verse template includes all languages for cross-lingual retrieval."""
        print("sample_verse", sample_verse)
        text = VerseEmbeddingTemplate.create(sample_verse)
        print("verse text", text)
        # Verify multilingual content present
        assert "कर्मण्येवाधिकारस्ते" in text  # Sanskrit
        assert "karmaṇyevādhikāraste" in text  # Transliteration
        assert "Your right is to work" in text  # English
        assert "कर्म करने में" in text  # Hindi

    def test_extract_keywords_from_verse(self, sample_verse):
        """Test keyword extraction from verse."""
        print("sample_verse", sample_verse)
        keywords = extract_keywords_from_verse(sample_verse)
        print("keywords", keywords)
        assert isinstance(keywords, list)
        assert len(keywords) > 0
        # Chapter 2 keywords should include yoga/knowledge related terms
        assert any(kw in ["knowledge", "yoga", "action", "karma"] for kw in keywords)


class TestCommentaryEmbeddingTemplate:
    """Test commentary embedding template generation."""

    def test_commentary_template_format(self, sample_verse):
        """Test commentary template creates correct format."""
        text = CommentaryEmbeddingTemplate.create(
            commentary_text="This verse teaches about detachment from fruits of action.",
            verse_id="BG2.47",
            chapter=2,
            verse_number=47,
            author="Swami Sivananda",
            content_type="commentary",
            verse_translation="Your right is to work only",
            keywords=["karma", "duty", "detachment"],
        )

        # Check required components
        assert "Chapter 2 Verse 47 (BG2.47)" in text
        assert "Swami Sivananda's commentary" in text
        assert "Verse: Your right is to work only" in text
        assert "This verse teaches about detachment" in text
        assert "Key Concepts: karma, duty, detachment" in text

    def test_commentary_template_author_in_text(self):
        """Test author name is in embedding text for semantic author search."""
        text = CommentaryEmbeddingTemplate.create(
            commentary_text="Test commentary",
            verse_id="BG2.47",
            chapter=2,
            verse_number=47,
            author="Sri Shankaracharya",
            content_type="commentary",
            verse_translation="Test verse",
            keywords=[],
        )

        # Author name should appear in text for semantic search
        assert "Shankaracharya" in text


class TestQAEmbeddingTemplate:
    """Test Q&A embedding template generation."""

    def test_qa_template_format(self):
        """Test Q&A template creates correct format."""
        text = QAEmbeddingTemplate.create(
            question="What is karma yoga?",
            answer="Karma yoga is the path of selfless action...",
            related_verses=["BG2.47", "BG3.19"],
            keywords=["karma yoga", "action", "duty"],
        )

        # Check required components
        assert "Question about Bhagavad Gita: What is karma yoga?" in text
        assert "Related Verses: BG2.47, BG3.19" in text
        assert "Answer:" in text
        assert "Topics: karma yoga, action, duty" in text

    def test_qa_template_answer_truncation(self):
        """Test long answers are truncated appropriately."""
        long_answer = "A" * 500

        text = QAEmbeddingTemplate.create(
            question="Test question",
            answer=long_answer,
            max_answer_length=200,
        )

        # Answer should be truncated
        assert len(text) < len(long_answer) + 100
        assert "..." in text


class TestChunkOptimizer:
    """Test chunk size optimization."""

    def test_short_chunk_enrichment(self, chunk_optimizer, sample_verse):
        """Test short chunks are enriched with verse context."""
        short_text = "Action is superior."  # 22 chars

        result = chunk_optimizer.optimize_commentary_chunk(
            chunk_text=short_text,
            verse=sample_verse,
            author="Swami Sivananda",
        )

        # Should return one enriched chunk
        assert len(result) == 1
        enriched = result[0]

        # Should include verse translation for context
        assert sample_verse.translation_english in enriched
        assert short_text in enriched
        assert len(enriched) > len(short_text)

    def test_optimal_chunk_minimal_processing(self, chunk_optimizer, sample_verse):
        """Test optimal chunks are used as-is."""
        optimal_text = "A" * 500  # 500 chars - optimal range

        result = chunk_optimizer.optimize_commentary_chunk(
            chunk_text=optimal_text,
            verse=sample_verse,
            author="Swami Sivananda",
        )

        # Should return one chunk, unchanged
        assert len(result) == 1
        assert result[0] == optimal_text

    def test_long_chunk_splitting(self, chunk_optimizer, sample_verse):
        """Test long chunks are split semantically."""
        long_text = ". ".join(["This is a sentence"] * 100)  # ~2000 chars

        result = chunk_optimizer.optimize_commentary_chunk(
            chunk_text=long_text,
            verse=sample_verse,
            author="Swami Sivananda",
        )

        # Should be split into multiple chunks
        assert len(result) > 1

        # Each chunk should include verse anchor
        for chunk in result:
            assert f"Chapter {sample_verse.chapter_number}" in chunk

    def test_chunk_quality_assessment(self, chunk_optimizer):
        """Test chunk quality assessment."""
        assert chunk_optimizer.assess_chunk_quality(50) == "brief"
        assert chunk_optimizer.assess_chunk_quality(500) == "optimal"
        assert chunk_optimizer.assess_chunk_quality(1500) == "detailed"


class TestEmbeddingCache:
    """Test embedding caching functionality."""

    def test_cache_basic_operations(self, temp_cache):
        """Test basic cache operations."""
        embedding = [0.1, 0.2, 0.3]
        text = "Test text"
        model = "test-model"

        # Set
        temp_cache.set(text, embedding, model)

        # Get
        cached = temp_cache.get(text, model)
        assert cached == embedding

    def test_cache_miss(self, temp_cache):
        """Test cache miss returns None."""
        result = temp_cache.get("nonexistent", "model")
        assert result is None

    def test_cache_batch_operations(self, temp_cache):
        """Test batch cache operations."""
        texts = ["text1", "text2", "text3"]
        embeddings = [[0.1], [0.2], [0.3]]
        model = "test-model"

        # Set batch
        temp_cache.set_batch(texts, embeddings, model)

        # Get batch
        cached = temp_cache.get_batch(texts, model)
        assert len(cached) == 3
        assert cached[0] == [0.1]
        assert cached[1] == [0.2]
        assert cached[2] == [0.3]

    def test_cache_stats(self, temp_cache):
        """Test cache statistics."""
        temp_cache.set("text1", [0.1], "model1")
        temp_cache.set("text2", [0.2], "model1")
        temp_cache.set("text3", [0.3], "model2")

        stats = temp_cache.get_stats()
        assert stats["total_entries"] == 3
        assert stats["by_model"]["model1"] == 2
        assert stats["by_model"]["model2"] == 1

    def test_cache_clear(self, temp_cache):
        """Test cache clearing."""
        temp_cache.set("text1", [0.1], "model1")
        temp_cache.set("text2", [0.2], "model2")

        # Clear specific model
        temp_cache.clear("model1")
        assert temp_cache.get("text1", "model1") is None
        assert temp_cache.get("text2", "model2") is not None

        # Clear all
        temp_cache.clear()
        assert temp_cache.get("text2", "model2") is None


class TestMockEmbedder:
    """Test with mock embedder to avoid loading actual models."""

    @pytest.fixture
    def mock_embedder(self):
        """Mock embedder for testing."""
        embedder = Mock()
        embedder.embed.return_value = [[0.1, 0.2, 0.3]]
        embedder.get_embedding_dimension.return_value = 3
        embedder.get_model_name.return_value = "mock-model"
        return embedder

    def test_embedding_chunk_creation(self, sample_verse):
        """Test EmbeddingChunk model."""
        chunk = EmbeddingChunk(
            chunk_id="test_chunk",
            verse_id=sample_verse.verse_id,
            embedding_text="Test embedding text",
            original_text="Original text",
            type="commentary",
            chapter=sample_verse.chapter_number,
            verse_number=sample_verse.verse_number,
            language="en",
            chapter_theme="Sankhya Yoga",
            verse_keywords=["karma", "yoga"],
            primary_concepts=["action"],
            chunk_size=100,
            chunk_quality="optimal",
        )

        assert chunk.chunk_id == "test_chunk"
        assert chunk.type == "commentary"
        assert chunk.chapter == 2

    def test_embedding_result_creation(self):
        """Test EmbeddingResult model."""
        result = EmbeddingResult(
            chunk_id="test_chunk",
            embedding=[0.1, 0.2, 0.3],
            metadata={"verse_id": "BG2.47"},
            embedding_model="mock-model",
        )

        assert result.chunk_id == "test_chunk"
        assert len(result.embedding) == 3
        assert result.embedding_model == "mock-model"


@pytest.mark.slow
class TestEmbeddingGeneratorIntegration:
    """Integration tests for embedding generation (slower, optional)."""

    @pytest.mark.skipif(True, reason="Requires actual model download - enable for full test")
    def test_sentence_transformer_embedder_loading(self):
        """Test loading actual SentenceTransformer model."""
        embedder = SentenceTransformerEmbedder(
            model_name="intfloat/multilingual-e5-large",
            device="cpu"
        )

        assert embedder.get_embedding_dimension() == 1024
        assert embedder.get_model_name() == "intfloat/multilingual-e5-large"

    @pytest.mark.skipif(True, reason="Requires actual model - enable for full test")
    def test_actual_embedding_generation(self):
        """Test actual embedding generation with real model."""
        embedder = SentenceTransformerEmbedder(model_name="intfloat/multilingual-e5-large")

        texts = ["Test text", "Another test"]
        embeddings = embedder.embed(texts)

        assert len(embeddings) == 2
        assert len(embeddings[0]) == 1024  # multilingual-e5-large dimension
        assert all(isinstance(val, float) for val in embeddings[0])
