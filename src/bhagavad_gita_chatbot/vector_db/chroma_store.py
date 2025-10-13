"""ChromaDB implementation of vector store."""

import logging
from pathlib import Path
from typing import Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from bhagavad_gita_chatbot.vector_db.base import VectorStore
from bhagavad_gita_chatbot.vector_db.models import SearchQuery, SearchResult

logger = logging.getLogger(__name__)


class ChromaVectorStore(VectorStore):
    """ChromaDB implementation for vector storage and retrieval."""

    def __init__(self, persist_directory: str = "./data/chroma_db"):
        """Initialize ChromaDB client with persistent storage.

        Args:
            persist_directory: Directory for persistent storage
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        logger.info(f"Initializing ChromaDB with persist_directory: {persist_directory}")

        # Initialize ChromaDB client with persistence
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True,
            ),
        )

        logger.info("ChromaDB client initialized successfully")

    def create_collection(self, collection_name: str, embedding_dimension: int) -> None:
        """Create a new collection for storing embeddings.

        Args:
            collection_name: Name of the collection
            embedding_dimension: Dimension of embedding vectors (not used by Chroma, auto-detected)
        """
        logger.info(f"Creating collection: {collection_name} (dimension: {embedding_dimension})")

        # Check if collection exists
        if self.collection_exists(collection_name):
            logger.warning(f"Collection {collection_name} already exists. Skipping creation.")
            return

        # Create collection with cosine similarity
        self.client.create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},  # Use cosine similarity
        )

        logger.info(f"Collection {collection_name} created successfully")

    def delete_collection(self, collection_name: str) -> None:
        """Delete a collection.

        Args:
            collection_name: Name of the collection to delete
        """
        logger.info(f"Deleting collection: {collection_name}")

        try:
            self.client.delete_collection(name=collection_name)
            logger.info(f"Collection {collection_name} deleted successfully")
        except Exception as e:
            logger.warning(f"Collection {collection_name} does not exist: {e}")

    def collection_exists(self, collection_name: str) -> bool:
        """Check if a collection exists.

        Args:
            collection_name: Name of the collection

        Returns:
            True if collection exists, False otherwise
        """
        try:
            self.client.get_collection(name=collection_name)
            return True
        except (ValueError, KeyError) as e:
            # Collection not found or invalid name
            logger.debug(f"Collection '{collection_name}' does not exist: {e}")
            return False
        except Exception as e:
            # Unexpected error - log and return False
            logger.warning(f"Unexpected error checking collection '{collection_name}': {e}")
            return False

    def add_embeddings(
        self,
        collection_name: str,
        ids: list[str],
        embeddings: list[list[float]],
        metadatas: Optional[list[dict]] = None,
        documents: Optional[list[str]] = None,
    ) -> None:
        """Add embeddings to a collection.

        Args:
            collection_name: Name of the collection
            ids: List of unique identifiers
            embeddings: List of embedding vectors
            metadatas: Optional list of metadata dictionaries
            documents: Optional list of document texts
        """
        if not ids or not embeddings:
            logger.warning("Empty ids or embeddings provided. Skipping add operation.")
            return

        if len(ids) != len(embeddings):
            raise ValueError(f"Length mismatch: {len(ids)} ids vs {len(embeddings)} embeddings")

        if metadatas and len(metadatas) != len(ids):
            raise ValueError(f"Length mismatch: {len(ids)} ids vs {len(metadatas)} metadatas")

        if documents and len(documents) != len(ids):
            raise ValueError(f"Length mismatch: {len(ids)} ids vs {len(documents)} documents")

        collection = self.client.get_collection(name=collection_name)

        # Chroma requires all metadata values to be strings, ints, floats, or bools
        # Convert lists/nested structures to strings
        if metadatas:
            metadatas = [self._sanitize_metadata(m) for m in metadatas]

        logger.debug(f"Adding {len(ids)} embeddings to collection: {collection_name}")

        collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents,
        )

        logger.debug(f"Successfully added {len(ids)} embeddings to {collection_name}")

    def search(
        self,
        collection_name: str,
        query: SearchQuery,
    ) -> list[SearchResult]:
        """Search for similar embeddings.

        Args:
            collection_name: Name of the collection to search
            query: Search query with embedding and filters

        Returns:
            List of search results sorted by similarity
        """
        if not query.query_embedding:
            raise ValueError("query_embedding is required for search")

        collection = self.client.get_collection(name=collection_name)

        # Convert filters to Chroma's where format
        where_filter = self._build_where_filter(query.filters) if query.filters else None

        logger.debug(f"Searching collection {collection_name} with top_k={query.top_k}, filters={where_filter}")

        results = collection.query(
            query_embeddings=[query.query_embedding],
            n_results=query.top_k,
            where=where_filter,
            include=["embeddings", "documents", "metadatas", "distances"],
        )

        # Convert to SearchResult objects
        search_results = []
        if results["ids"] and results["ids"][0]:  # Check if we got any results
            for i, chunk_id in enumerate(results["ids"][0]):
                # Chroma returns distances (lower is better), convert to similarity (higher is better)
                # For cosine distance: similarity = 1 - distance
                distance = results["distances"][0][i] if results["distances"] else 0.0
                similarity = 1.0 - distance

                # Apply similarity threshold
                if similarity < query.similarity_threshold:
                    continue

                # Handle None metadata
                metadata = results["metadatas"][0][i] if results["metadatas"] and results["metadatas"][0][i] else {}

                search_results.append(
                    SearchResult(
                        chunk_id=chunk_id,
                        text=results["documents"][0][i] if results["documents"] else "",
                        similarity_score=similarity,
                        metadata=metadata,
                        embedding=results["embeddings"][0][i] if results["embeddings"] else None,
                    )
                )

        logger.debug(f"Found {len(search_results)} results above threshold {query.similarity_threshold}")

        return search_results

    def get_collection_count(self, collection_name: str) -> int:
        """Get the number of embeddings in a collection.

        Args:
            collection_name: Name of the collection

        Returns:
            Number of embeddings in the collection
        """
        collection = self.client.get_collection(name=collection_name)
        return collection.count()

    def health_check(self) -> bool:
        """Check if ChromaDB is healthy and accessible.

        Returns:
            True if healthy, False otherwise
        """
        try:
            # Try to list collections
            self.client.list_collections()
            return True
        except Exception as e:
            logger.error(f"ChromaDB health check failed: {e}")
            return False

    def _sanitize_metadata(self, metadata: dict) -> dict:
        """Sanitize metadata to be compatible with ChromaDB.

        ChromaDB only supports string, int, float, and bool values.

        Args:
            metadata: Raw metadata dictionary

        Returns:
            Sanitized metadata dictionary
        """
        sanitized = {}
        for key, value in metadata.items():
            if isinstance(value, (str, int, float, bool)):
                sanitized[key] = value
            elif isinstance(value, list):
                # Convert lists to comma-separated strings
                sanitized[key] = ",".join(str(v) for v in value)
            elif value is None:
                # Skip None values
                continue
            else:
                # Convert other types to strings
                sanitized[key] = str(value)

        return sanitized

    def _build_where_filter(self, filters: dict) -> dict:
        """Build ChromaDB where filter from query filters.

        Args:
            filters: Dictionary of filters (e.g., {'chapter': 2, 'author': 'Shankaracharya'})

        Returns:
            ChromaDB where filter dictionary
        """
        if not filters:
            return {}

        # For simple equality filters, Chroma uses: {"key": value}
        # For AND conditions, use: {"$and": [{...}, {...}]}
        if len(filters) == 1:
            return filters
        else:
            # Multiple filters - use AND
            return {"$and": [{k: v} for k, v in filters.items()]}
