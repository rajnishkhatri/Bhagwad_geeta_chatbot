"""Embedding cache for avoiding regeneration of embeddings."""

import hashlib
import json
import logging
import sqlite3
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class EmbeddingCache:
    """Hash-based embedding cache using SQLite for persistence."""

    def __init__(self, cache_path: str = "./outputs/embedding_cache.db"):
        """Initialize embedding cache.

        Args:
            cache_path: Path to SQLite cache database
        """
        self.cache_path = Path(cache_path)
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)

        # Initialize database
        self.conn = sqlite3.connect(str(self.cache_path))
        self._create_tables()

        logger.info(f"Embedding cache initialized at: {cache_path}")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensure connection is closed."""
        self.close()
        return False

    def close(self):
        """Close database connection.

        Safe to call multiple times.
        """
        if hasattr(self, "conn") and self.conn:
            self.conn.close()
            logger.debug("Embedding cache connection closed")

    def _create_tables(self):
        """Create cache tables if they don't exist."""
        cursor = self.conn.cursor()

        # Create embeddings cache table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS embedding_cache (
                text_hash TEXT PRIMARY KEY,
                embedding TEXT NOT NULL,
                model_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create index on model_name for faster lookups
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_model_name
            ON embedding_cache(model_name)
        """)

        self.conn.commit()

    def _hash_text(self, text: str, model_name: str) -> str:
        """Generate hash for text and model combination.

        Args:
            text: Text to hash
            model_name: Model name to include in hash

        Returns:
            Hash string
        """
        # Combine text and model name for unique hash
        combined = f"{model_name}:{text}"
        return hashlib.sha256(combined.encode()).hexdigest()

    def get(self, text: str, model_name: str) -> Optional[list[float]]:
        """Get cached embedding for text.

        Args:
            text: Text to look up
            model_name: Model name used for embedding

        Returns:
            Embedding vector if cached, None otherwise
        """
        text_hash = self._hash_text(text, model_name)

        cursor = self.conn.cursor()
        cursor.execute("SELECT embedding FROM embedding_cache WHERE text_hash = ?", (text_hash,))

        result = cursor.fetchone()
        if result:
            # Parse JSON embedding
            embedding = json.loads(result[0])
            logger.debug(f"Cache hit for text hash: {text_hash[:8]}...")
            return embedding

        logger.debug(f"Cache miss for text hash: {text_hash[:8]}...")
        return None

    def get_batch(self, texts: list[str], model_name: str) -> dict[int, list[float]]:
        """Get cached embeddings for multiple texts.

        Args:
            texts: List of texts to look up
            model_name: Model name used for embedding

        Returns:
            Dictionary mapping index to embedding vector for cached texts
        """
        cached = {}

        for idx, text in enumerate(texts):
            embedding = self.get(text, model_name)
            if embedding is not None:
                cached[idx] = embedding

        logger.debug(f"Cache hits: {len(cached)}/{len(texts)}")
        return cached

    def set(self, text: str, embedding: list[float], model_name: str):
        """Cache an embedding.

        Args:
            text: Text that was embedded
            embedding: Embedding vector
            model_name: Model name used for embedding
        """
        text_hash = self._hash_text(text, model_name)
        embedding_json = json.dumps(embedding)

        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO embedding_cache (text_hash, embedding, model_name)
            VALUES (?, ?, ?)
            """,
            (text_hash, embedding_json, model_name),
        )

        self.conn.commit()

    def set_batch(self, texts: list[str], embeddings: list[list[float]], model_name: str):
        """Cache multiple embeddings.

        Args:
            texts: List of texts
            embeddings: List of embedding vectors
            model_name: Model name used for embedding
        """
        if len(texts) != len(embeddings):
            raise ValueError("Texts and embeddings must have same length")

        cursor = self.conn.cursor()

        for text, embedding in zip(texts, embeddings):
            text_hash = self._hash_text(text, model_name)
            embedding_json = json.dumps(embedding)

            cursor.execute(
                """
                INSERT OR REPLACE INTO embedding_cache (text_hash, embedding, model_name)
                VALUES (?, ?, ?)
                """,
                (text_hash, embedding_json, model_name),
            )

        self.conn.commit()
        logger.debug(f"Cached {len(texts)} embeddings")

    def clear(self, model_name: Optional[str] = None):
        """Clear cache.

        Args:
            model_name: If provided, only clear cache for this model
        """
        cursor = self.conn.cursor()

        if model_name:
            cursor.execute("DELETE FROM embedding_cache WHERE model_name = ?", (model_name,))
            logger.info(f"Cleared cache for model: {model_name}")
        else:
            cursor.execute("DELETE FROM embedding_cache")
            logger.info("Cleared entire embedding cache")

        self.conn.commit()

    def get_stats(self) -> dict:
        """Get cache statistics.

        Returns:
            Dictionary with cache stats
        """
        cursor = self.conn.cursor()

        # Total entries
        cursor.execute("SELECT COUNT(*) FROM embedding_cache")
        total_entries = cursor.fetchone()[0]

        # Entries by model
        cursor.execute("""
            SELECT model_name, COUNT(*)
            FROM embedding_cache
            GROUP BY model_name
        """)
        by_model = dict(cursor.fetchall())

        # Cache size (approximate)
        cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
        cache_size_bytes = cursor.fetchone()[0]

        return {
            "total_entries": total_entries,
            "by_model": by_model,
            "cache_size_mb": cache_size_bytes / (1024 * 1024),
        }
