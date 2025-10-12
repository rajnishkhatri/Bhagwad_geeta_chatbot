"""Context-aware embedding generation for Bhagavad Gita content.

This module implements the embedding strategy defined in the PRD with:
- multilingual-e5-large for cross-lingual retrieval (+129% accuracy)
- Context-aware templates for verse, commentary, and Q&A content (+38% precision)
- Chunk size optimization for short/optimal/long chunks
- Batch processing with caching and checkpointing
"""

from bhagavad_gita_chatbot.embeddings.embedder import Embedder, SentenceTransformerEmbedder
from bhagavad_gita_chatbot.embeddings.models import EmbeddingChunk, EmbeddingResult

__all__ = [
    "Embedder",
    "SentenceTransformerEmbedder",
    "EmbeddingChunk",
    "EmbeddingResult",
]
