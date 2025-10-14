"""Tests for vector database operations."""

import tempfile
from pathlib import Path

import pytest

from bhagavad_gita_chatbot.vector_db.chroma_store import ChromaVectorStore
from bhagavad_gita_chatbot.vector_db.models import SearchQuery, SearchResult


@pytest.fixture
def temp_db_path():
    """Create a temporary directory for test database."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def chroma_store(temp_db_path):
    """Create a ChromaVectorStore instance for testing."""
    return ChromaVectorStore(persist_directory=temp_db_path)


class TestChromaVectorStore:
    """Tests for ChromaVectorStore implementation."""

    def test_initialization(self, chroma_store, temp_db_path):
        """Test that ChromaDB initializes correctly."""
        assert chroma_store.persist_directory == Path(temp_db_path)
        assert chroma_store.client is not None
        assert chroma_store.health_check() is True

    def test_create_collection(self, chroma_store):
        """Test collection creation."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=1024)

        assert chroma_store.collection_exists(collection_name) is True

    def test_create_collection_idempotent(self, chroma_store):
        """Test that creating an existing collection doesn't raise an error."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=1024)
        chroma_store.create_collection(collection_name, embedding_dimension=1024)  # Should not raise

        assert chroma_store.collection_exists(collection_name) is True

    def test_delete_collection(self, chroma_store):
        """Test collection deletion."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=1024)

        assert chroma_store.collection_exists(collection_name) is True

        chroma_store.delete_collection(collection_name)
        assert chroma_store.collection_exists(collection_name) is False

    def test_delete_nonexistent_collection(self, chroma_store):
        """Test that deleting a nonexistent collection doesn't raise an error."""
        chroma_store.delete_collection("nonexistent_collection")  # Should not raise

    def test_collection_exists(self, chroma_store):
        """Test collection existence check."""
        collection_name = "test_collection"

        assert chroma_store.collection_exists(collection_name) is False

        chroma_store.create_collection(collection_name, embedding_dimension=1024)
        assert chroma_store.collection_exists(collection_name) is True

    def test_add_embeddings(self, chroma_store):
        """Test adding embeddings to a collection."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=3)

        ids = ["verse_BG2.47", "verse_BG2.48"]
        embeddings = [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]
        metadatas = [
            {"verse_id": "BG2.47", "chapter": 2, "verse_number": 47},
            {"verse_id": "BG2.48", "chapter": 2, "verse_number": 48},
        ]
        documents = ["You have the right to perform your duties.", "Perform your duty equably."]

        chroma_store.add_embeddings(
            collection_name=collection_name,
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents,
        )

        assert chroma_store.get_collection_count(collection_name) == 2

    def test_add_embeddings_validation(self, chroma_store):
        """Test that add_embeddings validates input lengths."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=3)

        ids = ["verse_BG2.47", "verse_BG2.48"]
        embeddings = [[0.1, 0.2, 0.3]]  # Mismatched length

        with pytest.raises(ValueError, match="Length mismatch"):
            chroma_store.add_embeddings(
                collection_name=collection_name,
                ids=ids,
                embeddings=embeddings,
            )

    def test_add_embeddings_empty(self, chroma_store):
        """Test that add_embeddings handles empty inputs gracefully."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=3)

        chroma_store.add_embeddings(
            collection_name=collection_name,
            ids=[],
            embeddings=[],
        )

        assert chroma_store.get_collection_count(collection_name) == 0

    def test_search_basic(self, chroma_store):
        """Test basic search functionality."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=3)

        ids = ["verse_BG2.47", "verse_BG2.48", "verse_BG3.8"]
        embeddings = [[0.1, 0.2, 0.3], [0.15, 0.25, 0.35], [0.9, 0.1, 0.1]]
        documents = ["karma yoga", "equanimity", "duty"]

        chroma_store.add_embeddings(
            collection_name=collection_name,
            ids=ids,
            embeddings=embeddings,
            documents=documents,
        )

        # Search with similar vector to first two embeddings
        query = SearchQuery(query_text="test", query_embedding=[0.12, 0.22, 0.32], top_k=2)

        results = chroma_store.search(collection_name, query)

        assert len(results) <= 2
        assert all(isinstance(r, SearchResult) for r in results)
        # The closest results should be verse_BG2.47 and verse_BG2.48
        assert results[0].chunk_id in ["verse_BG2.47", "verse_BG2.48"]

    def test_search_with_similarity_threshold(self, chroma_store):
        """Test search with similarity threshold filtering."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=3)

        ids = ["verse_BG2.47", "verse_BG3.8"]
        embeddings = [[0.1, 0.2, 0.3], [0.9, 0.1, 0.1]]  # Very different embeddings
        documents = ["karma yoga", "duty"]

        chroma_store.add_embeddings(
            collection_name=collection_name,
            ids=ids,
            embeddings=embeddings,
            documents=documents,
        )

        # Search with high similarity threshold
        query = SearchQuery(
            query_text="test", query_embedding=[0.11, 0.21, 0.31], top_k=10, similarity_threshold=0.95
        )

        results = chroma_store.search(collection_name, query)

        # Only verse_BG2.47 should match with high similarity
        assert len(results) <= 1
        if len(results) > 0:
            assert results[0].similarity_score >= 0.95

    def test_search_with_metadata_filters(self, chroma_store):
        """Test search with metadata filtering."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=3)

        ids = ["verse_BG2.47", "verse_BG2.48", "verse_BG3.8"]
        embeddings = [[0.1, 0.2, 0.3], [0.15, 0.25, 0.35], [0.12, 0.22, 0.32]]
        metadatas = [
            {"chapter": 2, "verse_number": 47},
            {"chapter": 2, "verse_number": 48},
            {"chapter": 3, "verse_number": 8},
        ]
        documents = ["karma yoga", "equanimity", "duty"]

        chroma_store.add_embeddings(
            collection_name=collection_name,
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents,
        )

        # Search only in chapter 2
        query = SearchQuery(
            query_text="test", query_embedding=[0.12, 0.22, 0.32], top_k=10, filters={"chapter": 2}
        )

        results = chroma_store.search(collection_name, query)

        # Should only return chapter 2 verses
        assert all(r.metadata.get("chapter") == 2 for r in results)

    def test_search_no_results(self, chroma_store):
        """Test search with no matching results."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=3)

        query = SearchQuery(query_text="test", query_embedding=[0.1, 0.2, 0.3], top_k=5)

        results = chroma_store.search(collection_name, query)

        assert len(results) == 0

    def test_search_missing_embedding(self, chroma_store):
        """Test that search requires query_embedding."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=3)

        query = SearchQuery(query_text="test", top_k=5)  # No embedding

        with pytest.raises(ValueError, match="query_embedding is required"):
            chroma_store.search(collection_name, query)

    def test_get_collection_count(self, chroma_store):
        """Test getting collection count."""
        collection_name = "test_collection"
        chroma_store.create_collection(collection_name, embedding_dimension=3)

        assert chroma_store.get_collection_count(collection_name) == 0

        ids = ["verse_BG2.47", "verse_BG2.48"]
        embeddings = [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]

        chroma_store.add_embeddings(collection_name=collection_name, ids=ids, embeddings=embeddings)

        assert chroma_store.get_collection_count(collection_name) == 2

    def test_sanitize_metadata(self, chroma_store):
        """Test metadata sanitization."""
        metadata = {
            "string": "value",
            "int": 42,
            "float": 3.14,
            "bool": True,
            "list": ["a", "b", "c"],
            "none": None,
            "complex": {"nested": "object"},
        }

        sanitized = chroma_store._sanitize_metadata(metadata)

        assert sanitized["string"] == "value"
        assert sanitized["int"] == 42
        assert sanitized["float"] == 3.14
        assert sanitized["bool"] is True
        assert sanitized["list"] == "a,b,c"
        assert "none" not in sanitized
        assert isinstance(sanitized["complex"], str)

    def test_health_check(self, chroma_store):
        """Test health check functionality."""
        assert chroma_store.health_check() is True

    def test_persistence(self, temp_db_path):
        """Test that data persists across ChromaVectorStore instances."""
        collection_name = "test_collection"

        # Create first instance and add data
        store1 = ChromaVectorStore(persist_directory=temp_db_path)
        store1.create_collection(collection_name, embedding_dimension=3)
        store1.add_embeddings(
            collection_name=collection_name,
            ids=["verse_BG2.47"],
            embeddings=[[0.1, 0.2, 0.3]],
            documents=["karma yoga"],
        )

        # Create second instance and verify data persists
        store2 = ChromaVectorStore(persist_directory=temp_db_path)
        assert store2.collection_exists(collection_name) is True
        assert store2.get_collection_count(collection_name) == 1
