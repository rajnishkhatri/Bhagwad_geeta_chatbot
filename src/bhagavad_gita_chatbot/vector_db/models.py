"""Pydantic models for vector database operations."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class SearchQuery(BaseModel):
    """Search query for vector database."""

    query_text: str = Field(..., description="Text to search for")
    query_embedding: Optional[list[float]] = Field(
        default=None, description="Pre-computed embedding vector (optional)"
    )
    top_k: int = Field(default=5, ge=1, le=100, description="Number of results to return")
    similarity_threshold: float = Field(
        default=0.7, ge=0.0, le=1.0, description="Minimum similarity score (0-1)"
    )
    filters: dict[str, Any] = Field(
        default_factory=dict, description="Metadata filters (e.g., {'chapter': 2, 'author': 'Shankaracharya'})"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "query_text": "What is karma yoga?",
                "top_k": 5,
                "similarity_threshold": 0.7,
                "filters": {"chapter": 2},
            }
        }


class SearchResult(BaseModel):
    """Single search result from vector database."""

    chunk_id: str = Field(..., description="Unique identifier for the chunk")
    text: str = Field(..., description="Text content of the result")
    similarity_score: float = Field(..., ge=0.0, le=1.0, description="Similarity score (0-1)")
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Associated metadata (verse_id, author, chapter, etc.)"
    )
    embedding: Optional[list[float]] = Field(default=None, description="Embedding vector (optional)")

    class Config:
        json_schema_extra = {
            "example": {
                "chunk_id": "verse_BG2.47",
                "text": "You have the right to perform your duties, but not to the fruits of your actions.",
                "similarity_score": 0.92,
                "metadata": {"verse_id": "BG2.47", "chapter": 2, "verse_number": 47, "language": "en"},
            }
        }


class BackupInfo(BaseModel):
    """Metadata information about a backup archive."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "path": "./data/backups/chroma_backup_20251011_120530.tar.gz",
                "created_at": "2025-10-11T12:05:30",
                "size_mb": 34.2,
                "collection_count": 3,
            }
        }
    )

    path: str = Field(..., description="Full path to backup archive file")
    created_at: datetime = Field(..., description="Timestamp when backup was created")
    size_mb: float = Field(..., ge=0, description="Backup file size in megabytes")
    collection_count: int = Field(default=0, ge=0, description="Number of collections in backup")
