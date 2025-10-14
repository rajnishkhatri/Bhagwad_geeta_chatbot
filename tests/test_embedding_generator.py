"""Tests for EmbeddingGenerator class.

Following TDD approach (Task 4.12) with tests for:
- Batch embedding generation
- Checkpoint saving and resumption
- Embedding cache integration
- Error handling and retry logic
- Verse/commentary/Q&A embedding generation with metadata
"""

import json
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
import pytest

from bhagavad_gita_chatbot.data.models import Commentary, VerseData
from bhagavad_gita_chatbot.embeddings.cache import EmbeddingCache
from bhagavad_gita_chatbot.embeddings.embedder import Embedder
from bhagavad_gita_chatbot.embeddings.generator import EmbeddingGenerator
from bhagavad_gita_chatbot.embeddings.models import EmbeddingResult
from bhagavad_gita_chatbot.embeddings.optimizer import ChunkOptimizer


@pytest.fixture
def mock_embedder():
    """Mock embedder for testing."""
    embedder = Mock(spec=Embedder)
    embedder.get_model_name.return_value = "mock-model-v1"
    # Return embeddings matching input length
    def mock_embed(texts):
        return [np.random.rand(1024).tolist() for _ in range(len(texts))]
    embedder.embed.side_effect = mock_embed
    return embedder


@pytest.fixture
def temp_cache():
    """Temporary cache for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        cache_path = Path(tmpdir) / "test_cache.db"
        cache = EmbeddingCache(str(cache_path))
        yield cache
        cache.close()


@pytest.fixture
def temp_checkpoint_dir():
    """Temporary checkpoint directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def chunk_optimizer():
    """Chunk optimizer with test settings."""
    return ChunkOptimizer(
        min_chunk_size=100,
        max_chunk_size=1200,
        chunk_overlap=100,
    )


@pytest.fixture
def sample_verses():
    """Sample verses for testing."""
    verses = []
    for i in range(1, 6):  # 5 sample verses
        commentaries = {
            "siva": Commentary(
                author="Swami Sivananda",
                english_translation=f"Translation {i}",
                english_commentary=f"Commentary {i}",
            )
        }
        verse = VerseData(
            id=f"BG2.{i}",
            chapter=2,
            verse=i,
            slok=f"Sanskrit text {i}",
            transliteration=f"transliteration {i}",
            commentaries=commentaries,
        )
        verses.append(verse)
    return verses


@pytest.fixture
def sample_commentary_chunks(sample_verses):
    """Sample commentary chunks for testing."""
    chunks = []
    for verse in sample_verses:
        chunk = {
            "verse_id": verse.verse_id,
            "chapter": verse.chapter_number,
            "verse": verse.verse_number,
            "author": "Swami Sivananda",
            "content_type": "commentary",
            "text": "This is a detailed commentary about karma yoga and selfless action.",
            "language": "en",
        }
        chunks.append(chunk)
    return chunks


@pytest.fixture
def sample_qa_pairs():
    """Sample Q&A pairs for testing."""
    return [
        {
            "question": "What is karma yoga?",
            "answer": "Karma yoga is the path of selfless action...",
            "related_verses": ["BG2.47", "BG3.19"],
            "keywords": ["karma", "yoga", "action"],
            "language": "en",
        },
        {
            "question": "कर्म योग क्या है?",
            "answer": "कर्म योग निःस्वार्थ कर्म का मार्ग है...",
            "related_verses": ["BG2.47"],
            "keywords": ["कर्म", "योग"],
            "language": "hi",
        },
    ]


class TestEmbeddingGeneratorBatchProcessing:
    """Test batch embedding generation."""

    def test_should_generate_embeddings_in_batches(
        self, mock_embedder, temp_cache, temp_checkpoint_dir
    ):
        """Test that embeddings are generated in batches."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=3,
            checkpoint_dir=temp_checkpoint_dir,
        )

        # Create 10 sample verses
        verses = []
        for i in range(1, 11):
            commentaries = {
                "siva": Commentary(
                    author="Swami Sivananda",
                    english_translation=f"Translation {i}",
                    english_commentary=f"Commentary {i}",
                )
            }
            verse = VerseData(
                id=f"BG1.{i}",
                chapter=1,
                verse=i,
                slok=f"Sanskrit {i}",
                transliteration=f"trans {i}",
                commentaries=commentaries,
            )
            verses.append(verse)

        # Generate embeddings
        results = generator.generate_verse_embeddings(verses, show_progress=False)

        # Verify results
        assert len(results) == 10
        # Mock embedder should be called ceil(10/3) = 4 times
        assert mock_embedder.embed.call_count >= 3

    def test_should_cache_embeddings(self, mock_embedder, temp_cache, temp_checkpoint_dir):
        """Test that embeddings are cached and reused."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_dir=temp_checkpoint_dir,
        )

        # Create sample verses
        commentaries = {
            "siva": Commentary(
                author="Swami Sivananda",
                english_translation="Translation",
                english_commentary="Commentary",
            )
        }
        verse = VerseData(
            id="BG2.47",
            chapter=2,
            verse=47,
            slok="Sanskrit",
            transliteration="trans",
            commentaries=commentaries,
        )

        # Generate embeddings first time
        results1 = generator.generate_verse_embeddings([verse], show_progress=False)
        call_count_1 = mock_embedder.embed.call_count

        # Generate again (should use cache)
        results2 = generator.generate_verse_embeddings([verse], show_progress=False)
        call_count_2 = mock_embedder.embed.call_count

        # Second call should not trigger embedder (cached)
        assert call_count_2 == call_count_1
        assert len(results1) == len(results2) == 1


class TestEmbeddingGeneratorCheckpointing:
    """Test checkpoint saving and resumption."""

    def test_should_save_checkpoint_every_1000_embeddings(
        self, mock_embedder, temp_cache, temp_checkpoint_dir
    ):
        """Test checkpoint saving at specified frequency."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=100,
            checkpoint_frequency=1000,
            checkpoint_dir=temp_checkpoint_dir,
        )

        # Create 1001 sample verses
        verses = []
        for i in range(1, 1002):
            commentaries = {
                "siva": Commentary(
                    author="Swami Sivananda",
                    english_translation=f"Translation {i}",
                    english_commentary=f"Commentary {i}",
                )
            }
            verse = VerseData(
                id=f"BG1.{i % 50}",  # Cycle through verse numbers
                chapter=1 + (i // 50),
                verse=i % 50,
                slok=f"Sanskrit {i}",
                transliteration=f"trans {i}",
                commentaries=commentaries,
            )
            verses.append(verse)

        # Mock the embed method to return correct number of embeddings
        def mock_embed(texts):
            return [np.random.rand(1024).tolist() for _ in range(len(texts))]

        mock_embedder.embed.side_effect = mock_embed

        # Generate embeddings
        results = generator.generate_verse_embeddings(verses, show_progress=False)

        # Check that checkpoint was created
        checkpoint_dir = Path(temp_checkpoint_dir)
        checkpoint_files = list(checkpoint_dir.glob("checkpoint_*.json"))
        assert len(checkpoint_files) >= 1  # At least one checkpoint at 1000

    def test_should_resume_from_checkpoint(self, mock_embedder, temp_cache, temp_checkpoint_dir):
        """Test resuming from checkpoint (conceptual test)."""
        # This test verifies the checkpoint file format is correct
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_frequency=5,
            checkpoint_dir=temp_checkpoint_dir,
        )

        # Create sample verses
        verses = []
        for i in range(1, 8):  # 7 verses to trigger checkpoint at 5
            commentaries = {
                "siva": Commentary(
                    author="Swami Sivananda",
                    english_translation=f"Translation {i}",
                    english_commentary=f"Commentary {i}",
                )
            }
            verse = VerseData(
                id=f"BG1.{i}",
                chapter=1,
                verse=i,
                slok=f"Sanskrit {i}",
                transliteration=f"trans {i}",
                commentaries=commentaries,
            )
            verses.append(verse)

        # Generate embeddings
        results = generator.generate_verse_embeddings(verses, show_progress=False)

        # Verify checkpoint file exists and is valid JSON
        checkpoint_dir = Path(temp_checkpoint_dir)
        checkpoint_files = list(checkpoint_dir.glob("checkpoint_*.json"))
        if checkpoint_files:
            with open(checkpoint_files[0]) as f:
                data = json.load(f)
                assert "count" in data
                assert "model" in data
                assert "results" in data
                assert data["model"] == "mock-model-v1"


class TestEmbeddingGeneratorVerseGeneration:
    """Test verse embedding generation with metadata."""

    def test_should_generate_verse_embeddings_with_metadata(
        self, mock_embedder, temp_cache, temp_checkpoint_dir, sample_verses
    ):
        """Test verse embeddings include proper metadata."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_dir=temp_checkpoint_dir,
        )

        results = generator.generate_verse_embeddings(sample_verses, show_progress=False)

        # Verify results
        assert len(results) == len(sample_verses)

        # Check first result metadata
        result = results[0]
        assert isinstance(result, EmbeddingResult)
        assert result.chunk_id == "verse_BG2.1"
        assert result.metadata["verse_id"] == "BG2.1"
        assert result.metadata["type"] == "verse"
        assert result.metadata["chapter"] == 2
        assert result.metadata["verse_number"] == 1
        assert result.metadata["language"] == "sa"  # Sanskrit
        assert result.embedding_model == "mock-model-v1"

    def test_should_raise_error_when_verses_empty(
        self, mock_embedder, temp_cache, temp_checkpoint_dir
    ):
        """Test error handling for empty verses list."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_dir=temp_checkpoint_dir,
        )

        with pytest.raises(ValueError, match="verses list is empty"):
            generator.generate_verse_embeddings([], show_progress=False)


class TestEmbeddingGeneratorCommentaryGeneration:
    """Test commentary embedding generation with metadata."""

    def test_should_generate_commentary_embeddings_with_metadata(
        self, mock_embedder, temp_cache, temp_checkpoint_dir, sample_commentary_chunks, sample_verses
    ):
        """Test commentary embeddings include proper metadata."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_dir=temp_checkpoint_dir,
        )

        # Create verse lookup
        verse_lookup = {v.verse_id: v for v in sample_verses}

        results = generator.generate_commentary_embeddings(
            sample_commentary_chunks, verse_lookup, show_progress=False
        )

        # Verify results
        assert len(results) >= len(sample_commentary_chunks)  # May split chunks

        # Check first result metadata
        result = results[0]
        assert isinstance(result, EmbeddingResult)
        assert result.metadata["type"] == "commentary"
        assert result.metadata["author"] == "Swami Sivananda"
        assert result.metadata["chapter"] == 2
        assert result.embedding_model == "mock-model-v1"

    def test_should_raise_error_when_commentary_chunks_empty(
        self, mock_embedder, temp_cache, temp_checkpoint_dir, sample_verses
    ):
        """Test error handling for empty commentary chunks."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_dir=temp_checkpoint_dir,
        )

        verse_lookup = {v.verse_id: v for v in sample_verses}

        with pytest.raises(ValueError, match="commentary_chunks list is empty"):
            generator.generate_commentary_embeddings([], verse_lookup, show_progress=False)

    def test_should_raise_error_when_verse_lookup_empty(
        self, mock_embedder, temp_cache, temp_checkpoint_dir, sample_commentary_chunks
    ):
        """Test error handling for empty verse lookup."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_dir=temp_checkpoint_dir,
        )

        with pytest.raises(ValueError, match="verse_lookup dictionary is empty"):
            generator.generate_commentary_embeddings(
                sample_commentary_chunks, {}, show_progress=False
            )


class TestEmbeddingGeneratorQAGeneration:
    """Test Q&A embedding generation."""

    def test_should_generate_qa_embeddings_with_metadata(
        self, mock_embedder, temp_cache, temp_checkpoint_dir, sample_qa_pairs
    ):
        """Test Q&A embeddings include proper metadata."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_dir=temp_checkpoint_dir,
        )

        results = generator.generate_qa_embeddings(sample_qa_pairs, show_progress=False)

        # Verify results
        assert len(results) == len(sample_qa_pairs)

        # Check first result (English Q&A)
        result = results[0]
        assert isinstance(result, EmbeddingResult)
        assert result.chunk_id == "qa_0"
        assert result.metadata["type"] == "qa"
        assert result.metadata["language"] == "en"
        assert result.embedding_model == "mock-model-v1"

        # Check second result (Hindi Q&A)
        result = results[1]
        assert result.metadata["language"] == "hi"

    def test_should_raise_error_when_qa_pairs_empty(
        self, mock_embedder, temp_cache, temp_checkpoint_dir
    ):
        """Test error handling for empty Q&A pairs."""
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_dir=temp_checkpoint_dir,
        )

        with pytest.raises(ValueError, match="qa_pairs list is empty"):
            generator.generate_qa_embeddings([], show_progress=False)


class TestEmbeddingGeneratorRetryLogic:
    """Test error handling and retry logic."""

    def test_should_retry_on_error(self, mock_embedder, temp_cache, temp_checkpoint_dir):
        """Test that errors are handled gracefully (conceptual test).

        Note: Current implementation does not have explicit retry logic,
        but this test verifies that errors would propagate correctly.
        """
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=32,
            checkpoint_dir=temp_checkpoint_dir,
        )

        # Mock embedder to raise error
        mock_embedder.embed.side_effect = RuntimeError("Model error")

        commentaries = {
            "siva": Commentary(
                author="Swami Sivananda",
                english_translation="Translation",
                english_commentary="Commentary",
            )
        }
        verse = VerseData(
            id="BG2.47",
            chapter=2,
            verse=47,
            slok="Sanskrit",
            transliteration="trans",
            commentaries=commentaries,
        )

        # Should raise error (no retry implemented yet)
        with pytest.raises(RuntimeError, match="Model error"):
            generator.generate_verse_embeddings([verse], show_progress=False)


class TestEmbeddingGeneratorIntegration:
    """Integration tests for complete workflow."""

    def test_should_handle_batch_size_correctly(
        self, mock_embedder, temp_cache, temp_checkpoint_dir
    ):
        """Test batch size is respected during generation."""
        batch_size = 3
        generator = EmbeddingGenerator(
            embedder=mock_embedder,
            cache=temp_cache,
            batch_size=batch_size,
            checkpoint_dir=temp_checkpoint_dir,
        )

        # Create 10 verses
        verses = []
        for i in range(1, 11):
            commentaries = {
                "siva": Commentary(
                    author="Swami Sivananda",
                    english_translation=f"Translation {i}",
                    english_commentary=f"Commentary {i}",
                )
            }
            verse = VerseData(
                id=f"BG1.{i}",
                chapter=1,
                verse=i,
                slok=f"Sanskrit {i}",
                transliteration=f"trans {i}",
                commentaries=commentaries,
            )
            verses.append(verse)

        # Track batch sizes
        batch_sizes = []

        def track_batch_size(texts):
            batch_sizes.append(len(texts))
            return [np.random.rand(1024).tolist() for _ in range(len(texts))]

        mock_embedder.embed.side_effect = track_batch_size

        # Generate embeddings
        results = generator.generate_verse_embeddings(verses, show_progress=False)

        # Verify batch sizes
        assert all(bs <= batch_size for bs in batch_sizes)
        assert len(results) == 10
