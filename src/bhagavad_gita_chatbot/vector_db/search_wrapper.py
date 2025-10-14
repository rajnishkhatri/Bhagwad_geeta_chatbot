"""Search wrapper that returns VerseData conforming to frozen schema.

This module provides the main search interface for the Bhagavad Gita chatbot,
ensuring all search results conform to the VerseData TypedDict schema defined
in core/types.py.

IMPORTANT: This module MUST return list[VerseData] to maintain schema compliance.
"""

import logging
from typing import Any, Dict, List, Literal, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from bhagavad_gita_chatbot.core.types import VerseData
from bhagavad_gita_chatbot.embeddings.embedder import SentenceTransformerEmbedder
from bhagavad_gita_chatbot.vector_db.verse_loader import get_verse_loader

logger = logging.getLogger(__name__)


class SearchEngine:
    """Main search engine for Bhagavad Gita content."""

    def __init__(
        self,
        chroma_path: str = "/Users/rajnishkhatri/Documents/dev_task/data/chroma_db",
        model_name: str = "intfloat/multilingual-e5-large",  # Must match DB embeddings
    ):
        """Initialize search engine with ChromaDB and embedding model.

        Args:
            chroma_path: Path to ChromaDB storage
            model_name: Name of embedding model to use

        Raises:
            RuntimeError: If ChromaDB or embedding model cannot be initialized
        """
        try:
            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=chroma_path,
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                    allow_reset=False,
                ),
            )
            logger.info(f"ChromaDB initialized at {chroma_path}")
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise RuntimeError(f"ChromaDB initialization failed: {e}") from e

        try:
            # Initialize embedding model
            self.embedder = SentenceTransformerEmbedder(model_name=model_name)
            logger.info(f"Embedding model loaded: {model_name}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise RuntimeError(f"Embedding model loading failed: {e}") from e

        # Cache collection handles
        self._collections: Dict[str, Any] = {}  # ChromaDB Collection objects

        # Initialize verse loader for enriching results
        self.verse_loader = get_verse_loader()

    def _get_collection(self, name: str) -> Any:  # Returns ChromaDB Collection
        """Get or cache a collection handle.

        Args:
            name: Collection name

        Returns:
            ChromaDB collection object

        Raises:
            ValueError: If collection doesn't exist
        """
        if name not in self._collections:
            try:
                self._collections[name] = self.client.get_collection(name=name)
            except Exception as e:
                raise ValueError(f"Collection '{name}' not found: {e}") from e
        return self._collections[name]

    def search(
        self,
        query: str,
        top_k: int = 5,
        collection: Optional[Literal["verses", "commentaries", "qa", "all"]] = "all",
        similarity_threshold: float = 0.0,
    ) -> List[VerseData]:
        """Search for relevant verses and commentaries.

        Args:
            query: Search query in English or Hindi
            top_k: Maximum number of results to return
            collection: Specific collection to search or "all"
            similarity_threshold: Minimum similarity score (0.0-1.0)

        Returns:
            List of VerseData matching the query, sorted by similarity

        Raises:
            ValueError: If query is empty or top_k is invalid
            RuntimeError: If search operation fails
        """
        # Step 1: Input validation (defensive)
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
        if top_k <= 0:
            raise ValueError("top_k must be positive")
        if not 0.0 <= similarity_threshold <= 1.0:
            raise ValueError("similarity_threshold must be between 0.0 and 1.0")

        # Step 2: Generate query embedding
        try:
            query_embedding = self.embedder.embed([query])[0]
        except Exception as e:
            logger.error(f"Failed to generate query embedding: {e}")
            raise RuntimeError(f"Embedding generation failed: {e}") from e

        # Step 3: Determine collections to search
        collection_names = []
        if collection == "all":
            collection_names = ["gita_verses", "gita_commentaries", "gita_qa"]
        elif collection == "verses":
            collection_names = ["gita_verses"]
        elif collection == "commentaries":
            collection_names = ["gita_commentaries"]
        elif collection == "qa":
            collection_names = ["gita_qa"]
        else:
            collection_names = ["gita_verses", "gita_commentaries", "gita_qa"]

        # Step 4: Search across collections
        all_results = []
        for coll_name in collection_names:
            try:
                coll = self._get_collection(coll_name)
                results = coll.query(
                    query_embeddings=[query_embedding],
                    n_results=top_k,
                    include=["documents", "metadatas", "distances"],
                )

                # Process results
                if results["ids"] and results["ids"][0]:
                    for i in range(len(results["ids"][0])):
                        distance = results["distances"][0][i] if results["distances"] else 0.0
                        similarity = 1.0 - distance  # Convert distance to similarity

                        # Apply threshold
                        if similarity < similarity_threshold:
                            continue

                        # Get metadata or use defaults
                        metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                        document = results["documents"][0][i] if results["documents"] else ""

                        # Parse metadata to construct VerseData
                        verse_data = self._metadata_to_verse_data(
                            metadata=metadata,
                            document=document,
                            similarity=similarity,
                            collection_type=coll_name,
                        )
                        all_results.append(verse_data)

            except ValueError as e:
                logger.warning(f"Collection {coll_name} not found: {e}")
                continue
            except Exception as e:
                logger.error(f"Search failed in collection {coll_name}: {e}")
                continue

        # Step 5: Sort by similarity and limit to top_k
        all_results.sort(key=lambda x: x["similarity"], reverse=True)
        return all_results[:top_k]

    def _metadata_to_verse_data(
        self,
        metadata: Dict[str, Any],
        document: str,
        similarity: float,
        collection_type: str,
    ) -> VerseData:
        """Convert search result metadata to VerseData schema.

        Args:
            metadata: Metadata from ChromaDB
            document: Document text from ChromaDB
            similarity: Similarity score (0.0-1.0)
            collection_type: Name of the collection

        Returns:
            VerseData conforming to frozen schema
        """
        # Extract or default values
        chapter = metadata.get("chapter", 1)
        verse = metadata.get("verse_number", metadata.get("verse", 1))

        # Try to parse chapter/verse from verse_id if available
        verse_id = metadata.get("verse_id", "")
        if verse_id and "BG" in verse_id:
            try:
                # Parse "BG2.47" format
                parts = verse_id.replace("BG", "").split(".")
                if len(parts) == 2:
                    chapter = int(parts[0])
                    verse = int(parts[1])
            except (ValueError, IndexError):
                pass  # Keep defaults

        # Determine content type
        content_type: Literal["verse", "commentary"] = "verse"
        if "commentary" in collection_type.lower() or metadata.get("type") == "commentary":
            content_type = "commentary"

        # Extract author
        author = metadata.get("author", "")
        if not author:
            author = "Original Verse" if content_type == "verse" else "Unknown"

        # Try to load actual verse data if we have chapter and verse
        sanskrit = ""
        transliteration = ""
        english = ""
        hindi = ""

        if chapter and verse:
            verse_data_raw = self.verse_loader.get_verse_data(chapter, verse)
            if verse_data_raw:
                fields = self.verse_loader.extract_verse_fields(verse_data_raw)
                sanskrit = fields["sanskrit"]
                transliteration = fields["transliteration"]
                english = fields["english"]
                hindi = fields["hindi"]

                # For commentaries, try to get specific author's commentary
                if content_type == "commentary" and author != "Original Verse":
                    # Try to match author to a key
                    author_key_map = {
                        "Swami Sivananda": "siva",
                        "Swami Tejomayananda": "tej",
                        "Swami Chinmayananda": "chinmay",
                        "Swami Ramsukhdas": "rams",
                        "Sri Ramanuja": "raman",
                        "Sri Madhavacharya": "madhav",
                        "Adi Shankaracharya": "adi",
                        "Sri Anandgiri": "anand",
                        "Swami Gambirananda": "gambir",
                        "Dr.S.Sankaranarayan": "san",
                        "Shri Purohit Swami": "purohit",
                        "Swami Adidevananda": "adi",
                    }

                    for author_name, key in author_key_map.items():
                        if author_name in author:
                            commentary_data = self.verse_loader.get_commentary_by_author(
                                chapter, verse, key
                            )
                            if commentary_data:
                                if commentary_data["english"]:
                                    english = commentary_data["english"]
                                if commentary_data["hindi"]:
                                    hindi = commentary_data["hindi"]
                                break

        # Fallback to metadata if still empty
        if not sanskrit:
            sanskrit = metadata.get("sanskrit", "")
        if not transliteration:
            transliteration = metadata.get("transliteration", "")
        if not english:
            english = metadata.get("english", document[:500] if document else "")
        if not hindi:
            hindi = metadata.get("hindi", "")

        # If document contains formatted text and we still don't have content
        if document and not (sanskrit or english):
            # Try to parse formatted document
            lines = document.split("|")
            for line in lines:
                line = line.strip()
                if line.startswith("Sanskrit:"):
                    sanskrit = line.replace("Sanskrit:", "").strip()
                elif line.startswith("English:"):
                    english = line.replace("English:", "").strip()
                elif line.startswith("Hindi:"):
                    hindi = line.replace("Hindi:", "").strip()
                elif line.startswith("Transliteration:"):
                    transliteration = line.replace("Transliteration:", "").strip()

        # Ensure all fields have at least empty strings
        verse_data: VerseData = {
            "chapter": chapter,
            "verse": verse,
            "sanskrit": sanskrit or "",
            "transliteration": transliteration or "",
            "english": english or "",
            "hindi": hindi or "",
            "similarity": similarity,
            "author": author,
            "type": content_type,
            "metadata": metadata,
        }

        return verse_data


# Module-level singleton instance
_search_engine: Optional[SearchEngine] = None


def search_verses(
    query: str,
    top_k: int = 5,
    collection: Optional[Literal["verses", "commentaries", "qa", "all"]] = "all",
    similarity_threshold: float = 0.0,
) -> List[VerseData]:
    """Main search function that returns list[VerseData].

    This is the primary interface for searching the Bhagavad Gita content.
    All results are guaranteed to conform to the VerseData TypedDict schema.

    Args:
        query: Search query in English or Hindi
        top_k: Maximum number of results to return (default: 5)
        collection: Specific collection to search or "all" (default: "all")
        similarity_threshold: Minimum similarity score 0.0-1.0 (default: 0.0)

    Returns:
        List of VerseData dictionaries sorted by similarity score

    Raises:
        ValueError: If query is empty or top_k is invalid
        RuntimeError: If search engine initialization or search fails

    Example:
        >>> results = search_verses("What is karma yoga?", top_k=3)
        >>> for verse in results:
        ...     print(f"Chapter {verse['chapter']}, Verse {verse['verse']}")
        ...     print(f"Similarity: {verse['similarity']:.2%}")
        ...     print(f"Text: {verse['english'][:100]}...")
    """
    global _search_engine

    # Initialize search engine if needed (singleton pattern)
    if _search_engine is None:
        try:
            _search_engine = SearchEngine()
        except Exception as e:
            logger.error(f"Failed to initialize search engine: {e}")
            raise RuntimeError(f"Search engine initialization failed: {e}") from e

    # Perform search
    return _search_engine.search(
        query=query,
        top_k=top_k,
        collection=collection,
        similarity_threshold=similarity_threshold,
    )