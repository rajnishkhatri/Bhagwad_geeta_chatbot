"""Vector database module for semantic search and retrieval.

This module provides interfaces and implementations for storing and retrieving
embeddings using various vector database backends (Chroma, Pinecone, Qdrant).
"""

from bhagavad_gita_chatbot.vector_db.backup import VectorDBBackup
from bhagavad_gita_chatbot.vector_db.models import BackupInfo, SearchQuery, SearchResult

__all__ = ["BackupInfo", "SearchQuery", "SearchResult", "VectorDBBackup"]
