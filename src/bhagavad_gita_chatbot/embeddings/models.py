"""Pydantic models for embedding generation."""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class EmbeddingChunk(BaseModel):
    """Optimized chunk for embedding generation with context enrichment."""

    # Identifiers
    chunk_id: str = Field(..., description="Unique ID: {verse_id}_{author}_{chunk_index}")
    verse_id: str = Field(..., description="Verse identifier (e.g., 'BG2.47')")

    # Embedding text (context-enriched for +38% precision improvement)
    embedding_text: str = Field(..., description="Full contextual text for embedding")

    # Source content
    original_text: str = Field(..., description="Original chunk without context")

    # Metadata for filtering
    type: Literal["verse", "commentary", "qa"] = Field(..., description="Content type")
    chapter: int = Field(..., ge=1, le=18, description="Chapter number")
    verse_number: int = Field(..., ge=1, description="Verse number")
    author: Optional[str] = Field(None, description="Commentary author name")
    author_tradition: Optional[str] = Field(None, description="Philosophical tradition (e.g., 'Advaita Vedanta')")
    language: Literal["en", "hi", "sa"] = Field(..., description="Language code")
    content_type: Optional[Literal["translation", "commentary"]] = Field(
        None, description="Specific content type for commentaries"
    )

    # Semantic metadata (for +129% cross-lingual accuracy)
    chapter_theme: str = Field(..., description="Chapter theme (e.g., 'Karma Yoga')")
    verse_keywords: List[str] = Field(default_factory=list, description="Key concepts from verse")
    primary_concepts: List[str] = Field(default_factory=list, description="Main philosophical concepts")

    # Quality metrics
    chunk_size: int = Field(..., description="Character count of original text")
    chunk_quality: Literal["brief", "optimal", "detailed"] = Field(..., description="Quality category based on size")

    # Verse context (for commentary chunks)
    verse_sanskrit: Optional[str] = Field(None, description="Sanskrit verse text")
    verse_translation: Optional[str] = Field(None, description="English translation of verse")

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "chunk_id": "BG2.47_Swami_Sivananda_0",
                "verse_id": "BG2.47",
                "embedding_text": "Chapter 2 Verse 47 (BG2.47)\nSwami Sivananda's translation\n\n"
                "Verse: Your right is to work only\n\n"
                "Swami Sivananda's Commentary:\n"
                "2.47 Thy right is to work only...\n\n"
                "Key Concepts: duty, action, karma, detachment",
                "original_text": "2.47 Thy right is to work only...",
                "type": "commentary",
                "chapter": 2,
                "verse_number": 47,
                "author": "Swami Sivananda",
                "language": "en",
                "content_type": "translation",
                "chapter_theme": "Sankhya Yoga",
                "verse_keywords": ["karma", "duty", "action", "detachment"],
                "primary_concepts": ["karma yoga", "selfless action"],
                "chunk_size": 125,
                "chunk_quality": "optimal",
            }
        }


class EmbeddingResult(BaseModel):
    """Embedding with metadata for vector database storage."""

    chunk_id: str = Field(..., description="Unique chunk identifier")
    embedding: List[float] = Field(..., description="Embedding vector (1024 dims for multilingual-e5-large)")
    metadata: dict = Field(..., description="Flattened metadata for vector DB filtering")
    embedding_model: str = Field(..., description="Model used (e.g., 'intfloat/multilingual-e5-large')")
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="Creation timestamp")

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "chunk_id": "BG2.47_Swami_Sivananda_0",
                "embedding": [0.123, -0.456, 0.789],  # Truncated for example
                "metadata": {
                    "verse_id": "BG2.47",
                    "type": "commentary",
                    "chapter": 2,
                    "verse_number": 47,
                    "author": "Swami Sivananda",
                    "language": "en",
                    "keywords": "duty, action, karma, detachment",
                },
                "embedding_model": "intfloat/multilingual-e5-large",
                "created_at": "2025-10-09T12:00:00.000Z",
            }
        }
