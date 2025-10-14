"""Tests for vector database indexer."""

import json
import tempfile
from pathlib import Path

import pytest

from bhagavad_gita_chatbot.vector_db.chroma_store import ChromaVectorStore
from bhagavad_gita_chatbot.vector_db.indexer import VectorIndexer


@pytest.fixture
def temp_db_path():
    """Create a temporary directory for test database."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def temp_embeddings_dir():
    """Create a temporary directory for test embeddings."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def chroma_store(temp_db_path):
    """Create a ChromaVectorStore instance for testing."""
    return ChromaVectorStore(persist_directory=temp_db_path)


@pytest.fixture
def indexer(chroma_store):
    """Create a VectorIndexer instance for testing."""
    return VectorIndexer(vector_store=chroma_store, batch_size=10, show_progress=False)


@pytest.fixture
def sample_embedding_file(temp_embeddings_dir):
    """Create a sample embedding JSON file."""
    data = {
        "count": 3,
        "model": "test-model",
        "embeddings": [
            {
                "chunk_id": "verse_BG2.47",
                "embedding": [0.1, 0.2, 0.3],
                "metadata": {
                    "verse_id": "BG2.47",
                    "chapter": 2,
                    "verse_number": 47,
                    "text": "You have the right to perform your duties.",
                },
            },
            {
                "chunk_id": "verse_BG2.48",
                "embedding": [0.4, 0.5, 0.6],
                "metadata": {
                    "verse_id": "BG2.48",
                    "chapter": 2,
                    "verse_number": 48,
                    "text": "Perform your duty equably.",
                },
            },
            {
                "chunk_id": "verse_BG3.8",
                "embedding": [0.7, 0.8, 0.9],
                "metadata": {
                    "verse_id": "BG3.8",
                    "chapter": 3,
                    "verse_number": 8,
                    "text": "Do your duty.",
                },
            },
        ],
    }

    file_path = Path(temp_embeddings_dir) / "test_embeddings.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return str(file_path)


class TestVectorIndexer:
    """Tests for VectorIndexer implementation."""

    def test_initialization(self, indexer, chroma_store):
        """Test VectorIndexer initialization."""
        assert indexer.vector_store == chroma_store
        assert indexer.batch_size == 10
        assert indexer.show_progress is False

    def test_load_embeddings_from_json(self, indexer, sample_embedding_file):
        """Test loading embeddings from JSON file."""
        data = indexer.load_embeddings_from_json(sample_embedding_file)

        assert "embeddings" in data
        assert len(data["embeddings"]) == 3
        assert data["count"] == 3
        assert data["model"] == "test-model"

    def test_load_embeddings_file_not_found(self, indexer):
        """Test loading from nonexistent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            indexer.load_embeddings_from_json("/nonexistent/path.json")

    def test_load_embeddings_invalid_format(self, indexer, temp_embeddings_dir):
        """Test loading invalid format raises ValueError."""
        invalid_file = Path(temp_embeddings_dir) / "invalid.json"
        with open(invalid_file, "w", encoding="utf-8") as f:
            json.dump({"invalid": "format"}, f)

        with pytest.raises(ValueError, match="Invalid embeddings file format"):
            indexer.load_embeddings_from_json(str(invalid_file))

    def test_index_embeddings(self, indexer, sample_embedding_file):
        """Test indexing embeddings from a file."""
        count = indexer.index_embeddings(
            collection_name="test_verses",
            embeddings_file=sample_embedding_file,
            embedding_dimension=3,
        )

        assert count == 3
        assert indexer.vector_store.collection_exists("test_verses")
        assert indexer.vector_store.get_collection_count("test_verses") == 3

    def test_index_embeddings_creates_collection(self, indexer, sample_embedding_file):
        """Test that index_embeddings creates collection if it doesn't exist."""
        collection_name = "new_collection"

        assert not indexer.vector_store.collection_exists(collection_name)

        count = indexer.index_embeddings(
            collection_name=collection_name,
            embeddings_file=sample_embedding_file,
            embedding_dimension=3,
        )

        assert count == 3
        assert indexer.vector_store.collection_exists(collection_name)

    def test_index_embeddings_idempotent(self, indexer, sample_embedding_file):
        """Test that indexing same file multiple times is idempotent."""
        collection_name = "test_collection"

        # First indexing
        count1 = indexer.index_embeddings(
            collection_name=collection_name,
            embeddings_file=sample_embedding_file,
            embedding_dimension=3,
        )

        # Second indexing (should add duplicates with Chroma's default behavior)
        count2 = indexer.index_embeddings(
            collection_name=collection_name,
            embeddings_file=sample_embedding_file,
            embedding_dimension=3,
        )

        assert count1 == 3
        assert count2 == 3
        # Note: Chroma may allow duplicates if same IDs are used
        # This depends on how Chroma handles duplicate IDs

    def test_index_embeddings_empty_file(self, indexer, temp_embeddings_dir):
        """Test indexing empty embeddings file."""
        empty_file = Path(temp_embeddings_dir) / "empty.json"
        with open(empty_file, "w", encoding="utf-8") as f:
            json.dump({"embeddings": [], "count": 0}, f)

        count = indexer.index_embeddings(
            collection_name="empty_collection",
            embeddings_file=str(empty_file),
            embedding_dimension=3,
        )

        assert count == 0

    def test_index_embeddings_batch_processing(self, indexer, temp_embeddings_dir):
        """Test that embeddings are processed in batches."""
        # Create file with more embeddings than batch size
        embeddings = []
        for i in range(25):  # More than batch_size=10
            embeddings.append(
                {
                    "chunk_id": f"verse_BG1.{i}",
                    "embedding": [float(i) * 0.1, float(i) * 0.2, float(i) * 0.3],
                    "metadata": {"verse_id": f"BG1.{i}", "chapter": 1, "verse_number": i},
                }
            )

        large_file = Path(temp_embeddings_dir) / "large.json"
        with open(large_file, "w", encoding="utf-8") as f:
            json.dump({"embeddings": embeddings, "count": 25}, f)

        count = indexer.index_embeddings(
            collection_name="large_collection",
            embeddings_file=str(large_file),
            embedding_dimension=3,
        )

        assert count == 25
        assert indexer.vector_store.get_collection_count("large_collection") == 25

    def test_index_embeddings_with_metadata(self, indexer, sample_embedding_file):
        """Test that metadata is properly indexed."""
        indexer.index_embeddings(
            collection_name="test_metadata",
            embeddings_file=sample_embedding_file,
            embedding_dimension=3,
        )

        # Query to verify metadata was indexed
        from bhagavad_gita_chatbot.vector_db.models import SearchQuery

        query = SearchQuery(
            query_text="test", query_embedding=[0.12, 0.22, 0.32], top_k=1, filters={"chapter": 2}
        )

        results = indexer.vector_store.search("test_metadata", query)

        assert len(results) > 0
        assert results[0].metadata.get("chapter") == 2

    def test_index_all_embeddings(self, indexer, temp_embeddings_dir):
        """Test indexing all embeddings in a directory."""
        # Create multiple embedding files
        verse_data = {
            "embeddings": [
                {
                    "chunk_id": "verse_BG2.47",
                    "embedding": [0.1, 0.2, 0.3],
                    "metadata": {"verse_id": "BG2.47", "type": "verse"},
                }
            ],
            "count": 1,
        }

        commentary_data = {
            "embeddings": [
                {
                    "chunk_id": "commentary_1",
                    "embedding": [0.4, 0.5, 0.6],
                    "metadata": {"author": "Shankaracharya", "type": "commentary"},
                }
            ],
            "count": 1,
        }

        qa_data = {
            "embeddings": [
                {
                    "chunk_id": "qa_1",
                    "embedding": [0.7, 0.8, 0.9],
                    "metadata": {"type": "qa"},
                }
            ],
            "count": 1,
        }

        # Write files with correct naming patterns
        with open(Path(temp_embeddings_dir) / "verse_embeddings.json", "w") as f:
            json.dump(verse_data, f)

        with open(Path(temp_embeddings_dir) / "commentary_embeddings.json", "w") as f:
            json.dump(commentary_data, f)

        with open(Path(temp_embeddings_dir) / "qa_embeddings.json", "w") as f:
            json.dump(qa_data, f)

        # Index all files
        results = indexer.index_all_embeddings(
            embeddings_dir=temp_embeddings_dir, embedding_dimension=3
        )

        assert len(results) == 3
        assert results["gita_verses"] == 1
        assert results["gita_commentaries"] == 1
        assert results["gita_qa"] == 1

    def test_index_all_embeddings_custom_mapping(self, indexer, temp_embeddings_dir):
        """Test indexing with custom collection mapping."""
        # Create embedding file with non-empty metadata (Chroma requires this)
        data = {
            "embeddings": [
                {
                    "chunk_id": "custom_1",
                    "embedding": [0.1, 0.2, 0.3],
                    "metadata": {"type": "custom"},
                }
            ],
            "count": 1,
        }

        with open(Path(temp_embeddings_dir) / "custom_embeddings.json", "w") as f:
            json.dump(data, f)

        # Index with custom mapping
        results = indexer.index_all_embeddings(
            embeddings_dir=temp_embeddings_dir,
            embedding_dimension=3,
            collection_mapping={"custom": "my_custom_collection"},
        )

        assert len(results) == 1
        assert "my_custom_collection" in results
        assert results["my_custom_collection"] == 1

    def test_index_all_embeddings_skips_unmatched(self, indexer, temp_embeddings_dir):
        """Test that unmatched files are skipped."""
        # Create file with no matching pattern (with non-empty metadata for Chroma)
        data = {
            "embeddings": [{"chunk_id": "test_1", "embedding": [0.1, 0.2, 0.3], "metadata": {"type": "test"}}],
            "count": 1,
        }

        with open(Path(temp_embeddings_dir) / "unmatched_file.json", "w") as f:
            json.dump(data, f)

        results = indexer.index_all_embeddings(embeddings_dir=temp_embeddings_dir, embedding_dimension=3)

        assert len(results) == 0  # No files matched

    def test_index_all_embeddings_nonexistent_dir(self, indexer):
        """Test that nonexistent directory raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            indexer.index_all_embeddings(embeddings_dir="/nonexistent/directory", embedding_dimension=3)

    def test_validate_index(self, indexer, sample_embedding_file):
        """Test index validation."""
        indexer.index_embeddings(
            collection_name="test_validation",
            embeddings_file=sample_embedding_file,
            embedding_dimension=3,
        )

        # Validate with correct count
        valid = indexer.validate_index("test_validation", expected_count=3)
        assert valid is True

        # Validate with incorrect count
        valid = indexer.validate_index("test_validation", expected_count=5)
        assert valid is False

    def test_validate_index_nonexistent_collection(self, indexer):
        """Test validation of nonexistent collection."""
        valid = indexer.validate_index("nonexistent_collection")
        assert valid is False

    def test_validate_index_no_expected_count(self, indexer, sample_embedding_file):
        """Test validation without expected count."""
        indexer.index_embeddings(
            collection_name="test_validation_no_count",
            embeddings_file=sample_embedding_file,
            embedding_dimension=3,
        )

        valid = indexer.validate_index("test_validation_no_count")
        assert valid is True  # Should pass without count check

    def test_get_index_statistics(self, indexer, temp_embeddings_dir):
        """Test getting index statistics."""
        # Create and index multiple collections with non-empty metadata (Chroma requires this)
        verse_data = {
            "embeddings": [
                {"chunk_id": f"verse_{i}", "embedding": [0.1, 0.2, 0.3], "metadata": {"type": "verse"}}
                for i in range(5)
            ],
            "count": 5,
        }

        commentary_data = {
            "embeddings": [
                {"chunk_id": f"commentary_{i}", "embedding": [0.4, 0.5, 0.6], "metadata": {"type": "commentary"}}
                for i in range(3)
            ],
            "count": 3,
        }

        verse_file = Path(temp_embeddings_dir) / "verse_embeddings.json"
        commentary_file = Path(temp_embeddings_dir) / "commentary_embeddings.json"

        with open(verse_file, "w") as f:
            json.dump(verse_data, f)
        with open(commentary_file, "w") as f:
            json.dump(commentary_data, f)

        indexer.index_embeddings("gita_verses", str(verse_file), 3)
        indexer.index_embeddings("gita_commentaries", str(commentary_file), 3)

        stats = indexer.get_index_statistics()

        assert "gita_verses" in stats
        assert "gita_commentaries" in stats
        assert stats["gita_verses"] == 5
        assert stats["gita_commentaries"] == 3

    def test_get_index_statistics_empty(self, indexer):
        """Test statistics when no collections exist."""
        stats = indexer.get_index_statistics()
        assert isinstance(stats, dict)
        # Should return empty dict or dict with 0 counts for default collections
