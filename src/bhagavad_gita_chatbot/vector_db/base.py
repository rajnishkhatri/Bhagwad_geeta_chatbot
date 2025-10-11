"""Abstract base class for vector database implementations."""

import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional

from bhagavad_gita_chatbot.vector_db.models import SearchQuery, SearchResult

logger = logging.getLogger(__name__)


class VectorStore(ABC):
    """Abstract base class for vector database operations."""

    @abstractmethod
    def create_collection(self, collection_name: str, embedding_dimension: int) -> None:
        """Create a new collection for storing embeddings.

        Args:
            collection_name: Name of the collection
            embedding_dimension: Dimension of embedding vectors
        """
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str) -> None:
        """Delete a collection.

        Args:
            collection_name: Name of the collection to delete
        """
        pass

    @abstractmethod
    def collection_exists(self, collection_name: str) -> bool:
        """Check if a collection exists.

        Args:
            collection_name: Name of the collection

        Returns:
            True if collection exists, False otherwise
        """
        pass

    @abstractmethod
    def add_embeddings(
        self,
        collection_name: str,
        ids: List[str],
        embeddings: List[List[float]],
        metadatas: Optional[List[Dict]] = None,
        documents: Optional[List[str]] = None,
    ) -> None:
        """Add embeddings to a collection.

        Args:
            collection_name: Name of the collection
            ids: List of unique identifiers
            embeddings: List of embedding vectors
            metadatas: Optional list of metadata dictionaries
            documents: Optional list of document texts
        """
        pass

    @abstractmethod
    def search(
        self,
        collection_name: str,
        query: SearchQuery,
    ) -> List[SearchResult]:
        """Search for similar embeddings.

        Args:
            collection_name: Name of the collection to search
            query: Search query with embedding and filters

        Returns:
            List of search results sorted by similarity
        """
        pass

    @abstractmethod
    def get_collection_count(self, collection_name: str) -> int:
        """Get the number of embeddings in a collection.

        Args:
            collection_name: Name of the collection

        Returns:
            Number of embeddings in the collection
        """
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """Check if the vector database is healthy and accessible.

        Returns:
            True if healthy, False otherwise
        """
        pass
