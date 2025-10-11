"""Traceable evaluation functions for LangSmith integration.

This module provides evaluation wrappers for Tasks 2.1-2.4 that automatically
trace inputs, outputs, and errors to LangSmith.

All functions are decorated with @traceable to enable automatic logging.
"""

from typing import Any

from langsmith import traceable

from bhagavad_gita_chatbot.data.parser import GitaDataParser
from bhagavad_gita_chatbot.data.preprocessor import (
    CommentaryPreprocessor,
    FlattenedIndex,
    TextNormalizer,
)
from bhagavad_gita_chatbot.embeddings.embedder import SentenceTransformerEmbedder
from bhagavad_gita_chatbot.embeddings.generator import EmbeddingGenerator
from bhagavad_gita_chatbot.vector_db.backup import VectorDBBackup
from bhagavad_gita_chatbot.vector_db.chroma_store import ChromaVectorStore


@traceable(name="evaluate_verse_parsing", run_type="chain")
def evaluate_verse_parsing(verse_id: str) -> dict[str, Any]:
    """Evaluate verse parsing functionality (Task 2.1).

    Traces verse parsing operation to LangSmith with inputs/outputs.

    Args:
        verse_id: Verse identifier (e.g., "BG2.47")

    Returns:
        Dictionary containing:
        - verse_id: Input verse ID
        - chapter: Chapter number
        - verse: Verse number
        - slok: Sanskrit text
        - transliteration: IAST transliteration
        - commentaries: Dictionary of commentaries by scholar
        - error: Error message (if parsing failed)
    """
    try:
        parser = GitaDataParser()
        verse = parser.load_verse(verse_id)
        return verse.model_dump()
    except Exception as e:
        return {"verse_id": verse_id, "error": str(e)}


@traceable(name="evaluate_commentary_preprocessing", run_type="chain")
def evaluate_commentary_preprocessing(
    text: str | None = None,
    operation: str = "normalize",
    language: str = "en",
    verse: Any | None = None,
    verses: list[Any] | None = None,
) -> dict[str, Any]:
    """Evaluate commentary preprocessing functionality (Task 2.2).

    Traces text normalization, chunk extraction, and flattened index creation.

    Args:
        text: Text to normalize (for normalization operation)
        operation: Operation type ("normalize", "extract_chunks", "create_index")
        language: Language code ("en", "hi", "sa")
        verse: VerseData object (for chunk extraction)
        verses: List of VerseData objects (for index creation)

    Returns:
        Dictionary containing operation results:
        - operation: Operation performed
        - normalized_text: Normalized text (if normalize)
        - chunk_count: Number of chunks (if extract_chunks or create_index)
        - languages: Supported languages (if create_index)
    """
    try:
        if operation == "normalize":
            normalizer = TextNormalizer()
            normalized = normalizer.clean_text(text, language_code=language)
            return {"operation": "normalize", "normalized_text": normalized, "language": language}

        elif operation == "extract_chunks":
            preprocessor = CommentaryPreprocessor()
            chunks = preprocessor.extract_commentary_chunks(verse)
            return {"operation": "extract_chunks", "chunk_count": len(chunks), "verse_id": verse.verse_id}

        elif operation == "create_index":
            index = FlattenedIndex(verses or [])
            result = index.model_dump()
            result["operation"] = "create_index"
            return result

        else:
            return {"operation": operation, "error": f"Unknown operation: {operation}"}

    except Exception as e:
        return {"operation": operation, "error": str(e)}


@traceable(name="evaluate_embedding_generation", run_type="llm")
def evaluate_embedding_generation(
    text: str | None = None,
    language: str = "en",
    verse: Any | None = None,
    operation: str = "generate_text_embedding",
    template: str = "basic",
) -> dict[str, Any]:
    """Evaluate embedding generation functionality (Task 2.3).

    Traces embedding generation with multilingual support to LangSmith.

    Args:
        text: Text to embed (for simple embedding)
        language: Language code
        verse: VerseData object (for verse embedding)
        operation: Operation type ("generate_text_embedding", "generate_verse_embedding")
        template: Template type ("basic", "context_aware")

    Returns:
        Dictionary containing:
        - text: Input text
        - language: Language code
        - embedding: Generated embedding vector
        - dimension: Embedding dimension
        - model: Model name
        - verse_id: Verse ID (if verse embedding)
        - template_used: Template type used
    """
    try:
        if operation == "generate_text_embedding":
            embedder = SentenceTransformerEmbedder()
            embedding = embedder.embed([text])[0]
            return {
                "text": text,
                "language": language,
                "embedding": embedding,
                "dimension": embedder.dimension,
                "model": embedder.model_name,
            }

        elif operation == "generate_verse_embedding":
            generator = EmbeddingGenerator()
            results = generator.generate_verse_embeddings([verse])
            if results:
                result = results[0]
                return {
                    "verse_id": verse.verse_id,
                    "embedding": result.embedding,
                    "template_used": template,
                    "dimension": len(result.embedding),
                }
            return {"verse_id": verse.verse_id, "error": "No embeddings generated"}

        else:
            return {"operation": operation, "error": f"Unknown operation: {operation}"}

    except Exception as e:
        return {"operation": operation, "error": str(e)}


@traceable(name="evaluate_vector_search", run_type="retriever")
def evaluate_vector_search(
    query: str,
    top_k: int = 5,
    filters: dict[str, Any] | None = None,
    target_language: str | None = None,
    cross_lingual: bool = False,
) -> dict[str, Any]:
    """Evaluate vector search functionality (Task 2.4).

    Traces semantic search operations to LangSmith.

    Args:
        query: Search query
        top_k: Number of results to return
        filters: Metadata filters (e.g., {"chapter": 2})
        target_language: Target language for cross-lingual search
        cross_lingual: Whether this is a cross-lingual search

    Returns:
        Dictionary containing:
        - query: Input query
        - result_count: Number of results returned
        - top_score: Highest similarity score
        - top_result_id: ID of top result
        - filters_applied: Metadata filters applied
        - cross_lingual: Whether cross-lingual search
        - query_language: Detected query language
        - target_language: Target language
    """
    try:
        db = ChromaVectorStore()
        results = db.search(query, top_k=top_k, filters=filters)

        response = {
            "query": query,
            "result_count": len(results),
            "top_k": top_k,
        }

        if results:
            response["top_score"] = results[0].similarity_score
            response["top_result_id"] = results[0].chunk_id

        if filters:
            response["filters_applied"] = filters

        if cross_lingual:
            response["cross_lingual"] = True
            # Simple language detection (placeholder)
            response["query_language"] = "hi" if any(ord(c) >= 0x0900 and ord(c) <= 0x097F for c in query) else "en"
            response["target_language"] = target_language

        return response

    except Exception as e:
        return {"query": query, "error": str(e)}


@traceable(name="evaluate_backup_operation", run_type="tool")
def evaluate_backup_operation(
    operation: str,
    db_path: str | None = None,
    backup_dir: str | None = None,
    backup_path: str | None = None,
    restore_dir: str | None = None,
) -> dict[str, Any]:
    """Evaluate backup/restore operations (Task 2.4.4).

    Traces backup operations to LangSmith.

    Args:
        operation: Operation type ("create", "restore", "validate", "list")
        db_path: Database path (for create)
        backup_dir: Backup directory (for create/list)
        backup_path: Backup file path (for restore/validate)
        restore_dir: Restore directory (for restore)

    Returns:
        Dictionary containing:
        - operation: Operation performed
        - success: Whether operation succeeded
        - backup_path: Path to backup file
        - backup_count: Number of backups (for list)
        - total_size_mb: Total size of backups (for list)
        - is_valid: Whether backup is valid (for validate)
    """
    try:
        backup = VectorDBBackup()

        if operation == "create":
            backup_file = backup.create_backup(db_path, backup_dir)
            return {"operation": "create", "backup_path": backup_file, "success": True}

        elif operation == "restore":
            success = backup.restore_backup(backup_path, restore_dir)
            return {"operation": "restore", "success": success, "backup_path": backup_path}

        elif operation == "validate":
            is_valid = backup.validate_backup(backup_path)
            return {"operation": "validate", "is_valid": is_valid, "backup_path": backup_path}

        elif operation == "list":
            backups = backup.list_backups(backup_dir)
            total_size = sum(b.size_mb for b in backups)
            return {
                "operation": "list",
                "backup_count": len(backups),
                "total_size_mb": total_size,
                "backups": [b.model_dump() for b in backups],
            }

        else:
            return {"operation": operation, "error": f"Unknown operation: {operation}"}

    except Exception as e:
        return {"operation": operation, "error": str(e)}
