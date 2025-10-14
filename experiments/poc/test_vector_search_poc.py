"""Tests for vector_search_poc.py - TDD RED phase."""

import pytest
import uuid
import asyncpg
from unittest.mock import AsyncMock, MagicMock, patch
from vector_search_poc import VectorSearchPOC


class TestVectorSearchPOCInit:
    """Test VectorSearchPOC initialization."""

    def test_should_initialize_with_none_pool_when_created(self):
        """POC should start with no database pool."""
        poc = VectorSearchPOC()
        assert poc.pool is None

    def test_should_have_model_when_created(self):
        """POC should initialize embedding model."""
        poc = VectorSearchPOC()
        assert poc.model is not None

    def test_should_have_session_id_when_created(self):
        """POC should generate unique session ID."""
        poc = VectorSearchPOC()
        assert isinstance(poc.session_id, uuid.UUID)


class TestVectorSearchPOCSetup:
    """Test database setup."""

    @pytest.mark.asyncio
    async def test_should_raise_when_database_unreachable(self):
        """Setup should raise error when database is unreachable."""
        poc = VectorSearchPOC()

        with patch("asyncpg.create_pool", side_effect=OSError("Connection refused")):
            with pytest.raises(OSError, match="Connection refused"):
                await poc.setup()

    @pytest.mark.asyncio
    async def test_should_create_pool_when_database_reachable(self):
        """Setup should create connection pool successfully."""
        poc = VectorSearchPOC()
        mock_pool = AsyncMock(spec=asyncpg.Pool)

        with patch("asyncpg.create_pool", new=AsyncMock(return_value=mock_pool)):
            await poc.setup()
            assert poc.pool is not None


class TestVectorSearchPOCGetEmbedding:
    """Test embedding generation."""

    def test_should_return_list_when_text_provided(self):
        """get_embedding should return list of floats."""
        poc = VectorSearchPOC()
        embedding = poc.get_embedding("test query")

        assert isinstance(embedding, list)
        assert len(embedding) == 384  # all-MiniLM-L6-v2 dimension
        assert all(isinstance(x, float) for x in embedding)

    def test_should_raise_when_text_empty(self):
        """get_embedding should raise ValueError for empty text."""
        poc = VectorSearchPOC()

        with pytest.raises(ValueError, match="text cannot be empty"):
            poc.get_embedding("")

    def test_should_raise_when_text_none(self):
        """get_embedding should raise TypeError for None text."""
        poc = VectorSearchPOC()

        with pytest.raises(TypeError, match="text must be a string"):
            poc.get_embedding(None)  # type: ignore

    def test_should_raise_when_text_not_string(self):
        """get_embedding should raise TypeError for non-string."""
        poc = VectorSearchPOC()

        with pytest.raises(TypeError, match="text must be a string"):
            poc.get_embedding(123)  # type: ignore


class TestVectorSearchPOCInsertTestData:
    """Test data insertion."""

    @pytest.mark.asyncio
    async def test_should_raise_when_pool_none(self):
        """insert_test_data should raise error when pool not initialized."""
        poc = VectorSearchPOC()

        with pytest.raises(RuntimeError, match="Database pool not initialized"):
            await poc.insert_test_data(10)

    @pytest.mark.asyncio
    async def test_should_raise_when_count_negative(self):
        """insert_test_data should raise ValueError for negative count."""
        poc = VectorSearchPOC()
        poc.pool = AsyncMock(spec=asyncpg.Pool)

        with pytest.raises(ValueError, match="count must be positive"):
            await poc.insert_test_data(-1)

    @pytest.mark.asyncio
    async def test_should_raise_when_count_zero(self):
        """insert_test_data should raise ValueError for zero count."""
        poc = VectorSearchPOC()
        poc.pool = AsyncMock(spec=asyncpg.Pool)

        with pytest.raises(ValueError, match="count must be positive"):
            await poc.insert_test_data(0)

    @pytest.mark.asyncio
    async def test_should_insert_rows_when_valid_count(self):
        """insert_test_data should insert specified number of rows."""
        poc = VectorSearchPOC()
        mock_conn = AsyncMock()
        mock_pool = AsyncMock(spec=asyncpg.Pool)
        mock_pool.acquire.return_value.__aenter__.return_value = mock_conn
        poc.pool = mock_pool

        await poc.insert_test_data(5)

        # Verify conversation insert
        assert mock_conn.execute.call_count >= 6  # 1 conversation + 5 turns


class TestVectorSearchPOCSemanticSearch:
    """Test semantic search."""

    @pytest.mark.asyncio
    async def test_should_raise_when_pool_none(self):
        """semantic_search should raise error when pool not initialized."""
        poc = VectorSearchPOC()

        with pytest.raises(RuntimeError, match="Database pool not initialized"):
            await poc.semantic_search("test", uuid.uuid4(), top_k=3)

    @pytest.mark.asyncio
    async def test_should_raise_when_query_empty(self):
        """semantic_search should raise ValueError for empty query."""
        poc = VectorSearchPOC()
        poc.pool = AsyncMock(spec=asyncpg.Pool)

        with pytest.raises(ValueError, match="query cannot be empty"):
            await poc.semantic_search("", uuid.uuid4(), top_k=3)

    @pytest.mark.asyncio
    async def test_should_raise_when_top_k_invalid(self):
        """semantic_search should raise ValueError for invalid top_k."""
        poc = VectorSearchPOC()
        poc.pool = AsyncMock(spec=asyncpg.Pool)

        with pytest.raises(ValueError, match="top_k must be positive"):
            await poc.semantic_search("test", uuid.uuid4(), top_k=0)

    @pytest.mark.asyncio
    async def test_should_return_results_when_valid_input(self):
        """semantic_search should return list of tuples."""
        poc = VectorSearchPOC()
        mock_conn = AsyncMock()
        mock_conn.fetch.return_value = [
            {
                "turn_id": 1,
                "user_query": "test query",
                "bot_response": "test response",
                "similarity": 0.95,
            }
        ]
        mock_pool = AsyncMock(spec=asyncpg.Pool)
        mock_pool.acquire.return_value.__aenter__.return_value = mock_conn
        poc.pool = mock_pool

        results = await poc.semantic_search("test", uuid.uuid4(), top_k=3)

        assert isinstance(results, list)
        assert len(results) == 1
        assert results[0][0] == 0.95  # similarity score
        assert "turn_id" in results[0][1]


class TestVectorSearchPOCBenchmarkSearch:
    """Test search benchmarking."""

    @pytest.mark.asyncio
    async def test_should_raise_when_dataset_size_negative(self):
        """benchmark_search should raise ValueError for negative dataset_size."""
        poc = VectorSearchPOC()
        poc.pool = AsyncMock(spec=asyncpg.Pool)

        with pytest.raises(ValueError, match="dataset_size must be positive"):
            await poc.benchmark_search(-1, num_queries=5)

    @pytest.mark.asyncio
    async def test_should_raise_when_num_queries_zero(self):
        """benchmark_search should raise ValueError for zero num_queries."""
        poc = VectorSearchPOC()
        poc.pool = AsyncMock(spec=asyncpg.Pool)

        with pytest.raises(ValueError, match="num_queries must be positive"):
            await poc.benchmark_search(10, num_queries=0)

    @pytest.mark.asyncio
    async def test_should_return_stats_when_valid_input(self):
        """benchmark_search should return performance statistics."""
        poc = VectorSearchPOC()
        mock_conn = AsyncMock()
        mock_conn.execute = AsyncMock()
        mock_conn.fetch.return_value = []
        mock_pool = AsyncMock(spec=asyncpg.Pool)
        mock_pool.acquire.return_value.__aenter__.return_value = mock_conn
        poc.pool = mock_pool

        with patch.object(poc, "insert_test_data", AsyncMock()):
            with patch.object(poc, "semantic_search", AsyncMock(return_value=[])):
                result = await poc.benchmark_search(10, num_queries=2)

        assert "dataset_size" in result
        assert "avg_latency" in result
        assert "p95_latency" in result
        assert "pass" in result
        assert result["dataset_size"] == 10


class TestVectorSearchPOCCleanup:
    """Test cleanup operations."""

    @pytest.mark.asyncio
    async def test_should_raise_when_pool_none(self):
        """cleanup should raise error when pool not initialized."""
        poc = VectorSearchPOC()

        with pytest.raises(RuntimeError, match="Database pool not initialized"):
            await poc.cleanup()

    @pytest.mark.asyncio
    async def test_should_delete_session_data_when_called(self):
        """cleanup should delete test data for session."""
        poc = VectorSearchPOC()
        mock_conn = AsyncMock()
        mock_pool = AsyncMock(spec=asyncpg.Pool)
        mock_pool.acquire.return_value.__aenter__.return_value = mock_conn
        poc.pool = mock_pool

        await poc.cleanup()

        mock_conn.execute.assert_called_once()


class TestVectorSearchPOCTeardown:
    """Test teardown operations."""

    @pytest.mark.asyncio
    async def test_should_not_raise_when_pool_none(self):
        """teardown should handle None pool gracefully."""
        poc = VectorSearchPOC()
        await poc.teardown()  # Should not raise

    @pytest.mark.asyncio
    async def test_should_close_pool_when_exists(self):
        """teardown should close pool if it exists."""
        poc = VectorSearchPOC()
        mock_pool = AsyncMock(spec=asyncpg.Pool)
        poc.pool = mock_pool

        await poc.teardown()

        mock_pool.close.assert_called_once()
