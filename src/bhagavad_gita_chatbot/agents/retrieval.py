"""Retrieval Agent for semantic search and verse lookup.

This module implements the Retrieval Agent that searches the vector database
for relevant verses based on user queries. It supports:
- Exact verse lookup (e.g., "BG 2.47")
- Semantic search for thematic queries
- Multi-source retrieval for philosophical queries
- Cross-lingual retrieval (Hindi ↔ English)

Task: 0001 Task 4.0 - Retrieval Agent
"""

import re
from typing import Literal

from langsmith import traceable

from bhagavad_gita_chatbot.core.types import VerseData
from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses


class RetrievalAgent:
    """Agent for retrieving relevant verses from vector database.

    This agent provides semantic search and exact verse lookup capabilities,
    integrating with the vector database that contains 30,614 embeddings.

    Usage:
        agent = RetrievalAgent()
        results = agent.retrieve(
            query="What is karma yoga?",
            query_type="thematic",
            top_k=5
        )
    """

    def __init__(self) -> None:
        """Initialize the Retrieval Agent."""
        # No initialization needed - search_wrapper is a singleton
        pass

    @traceable(name="retrieval_agent_retrieve", run_type="retriever")
    def retrieve(
        self,
        query: str,
        query_type: Literal["verse_lookup", "thematic", "philosophical"],
        top_k: int = 5,
        similarity_threshold: float = 0.0,
    ) -> list[VerseData]:
        """Retrieve relevant verses from vector database.

        Args:
            query: User query string
            query_type: Type of query (verse_lookup, thematic, philosophical)
            top_k: Maximum number of results to return (default: 5)
            similarity_threshold: Minimum similarity score (0.0-1.0, default: 0.0)

        Returns:
            List of VerseData dictionaries conforming to frozen schema

        Raises:
            ValueError: If query is empty
            ValueError: If query_type is invalid
            ValueError: If top_k is not positive
        """
        # Step 1: Type checking (defensive)
        if not isinstance(query, str):
            raise TypeError("query must be a string")
        if not isinstance(query_type, str):
            raise TypeError("query_type must be a string")
        if not isinstance(top_k, int):
            raise TypeError("top_k must be an integer")
        if not isinstance(similarity_threshold, (int, float)):
            raise TypeError("similarity_threshold must be a number")

        # Step 2: Input validation (defensive)
        if not query or not query.strip():
            raise ValueError("query cannot be empty")

        valid_query_types = ["verse_lookup", "thematic", "philosophical"]
        if query_type not in valid_query_types:
            raise ValueError(
                f"query_type must be one of {valid_query_types}, got '{query_type}'"
            )

        if top_k <= 0:
            raise ValueError(f"top_k must be positive, got {top_k}")

        if not (0.0 <= similarity_threshold <= 1.0):
            raise ValueError(
                f"similarity_threshold must be 0.0-1.0, got {similarity_threshold}"
            )

        # Step 3: Handle different query types
        if query_type == "verse_lookup":
            return self._retrieve_exact_verse(query, top_k, similarity_threshold)
        elif query_type == "thematic":
            return self._retrieve_thematic(query, top_k, similarity_threshold)
        elif query_type == "philosophical":
            return self._retrieve_philosophical(query, similarity_threshold)

        # Should never reach here due to validation above
        return []

    def _parse_verse_reference(self, query: str) -> tuple[int | None, int | None]:
        """Parse verse reference from query string.

        Supports formats:
        - "BG 2.47"
        - "BG2.47"
        - "Chapter 2 Verse 47"
        - "2.47"

        Args:
            query: Query string that may contain verse reference

        Returns:
            Tuple of (chapter, verse) or (None, None) if not found
        """
        # Try "BG X.Y" or "BG X Y" format
        bg_pattern = r"BG\s*(\d+)[.\s]+(\d+)"
        match = re.search(bg_pattern, query, re.IGNORECASE)
        if match:
            return int(match.group(1)), int(match.group(2))

        # Try "Chapter X Verse Y" format
        chapter_verse_pattern = r"Chapter\s+(\d+)\s+Verse\s+(\d+)"
        match = re.search(chapter_verse_pattern, query, re.IGNORECASE)
        if match:
            return int(match.group(1)), int(match.group(2))

        # Try "X.Y" format (less reliable, only if clearly a verse reference)
        simple_pattern = r"^(\d+)\.(\d+)$"
        match = re.search(simple_pattern, query.strip())
        if match:
            return int(match.group(1)), int(match.group(2))

        return None, None

    def _retrieve_exact_verse(
        self, query: str, top_k: int, similarity_threshold: float
    ) -> list[VerseData]:
        """Retrieve exact verse by reference.

        Args:
            query: Query containing verse reference
            top_k: Maximum results
            similarity_threshold: Minimum similarity

        Returns:
            List containing the exact verse (or empty if not found)
        """
        chapter, verse = self._parse_verse_reference(query)

        if chapter is not None and verse is not None:
            # Use metadata filtering for exact verse lookup
            # Search with high top_k to ensure we get the exact verse
            results = search_verses(
                query=f"Chapter {chapter} Verse {verse}",
                top_k=20,  # Get more results to filter
                collection="all",
                similarity_threshold=0.0,  # Don't filter by similarity initially
            )

            # Filter for exact chapter/verse match
            exact_matches = [
                r for r in results if r["chapter"] == chapter and r["verse"] == verse
            ]

            if exact_matches:
                # Sort by similarity and return top result
                exact_matches.sort(key=lambda x: x["similarity"], reverse=True)
                # For exact verse lookup, return just the best match
                return exact_matches[:1]

        # If no verse reference found or no exact match, fall back to semantic search
        return search_verses(
            query=query,
            top_k=top_k,
            collection="all",
            similarity_threshold=similarity_threshold,
        )

    def _retrieve_thematic(
        self, query: str, top_k: int, similarity_threshold: float
    ) -> list[VerseData]:
        """Retrieve verses for thematic queries.

        Thematic queries ask about concepts, themes, or topics in the Gita.

        Args:
            query: Thematic query
            top_k: Maximum results (3-5 typical)
            similarity_threshold: Minimum similarity

        Returns:
            List of relevant verses
        """
        # For thematic queries, search across all collections
        results = search_verses(
            query=query,
            top_k=top_k,
            collection="all",
            similarity_threshold=similarity_threshold,
        )

        return results

    def _retrieve_philosophical(
        self, query: str, similarity_threshold: float
    ) -> list[VerseData]:
        """Retrieve verses for philosophical queries.

        Philosophical queries ask for guidance, life advice, or practical application.
        Return 2-3 highly relevant verses from multiple sources.

        Args:
            query: Philosophical query
            similarity_threshold: Minimum similarity

        Returns:
            List of 2-3 verses
        """
        # For philosophical queries, return fewer but highly relevant verses
        results = search_verses(
            query=query,
            top_k=3,  # Fixed at 2-3 for philosophical queries
            collection="all",
            similarity_threshold=max(similarity_threshold, 0.75),  # Higher threshold
        )

        # Return only top 2-3 results
        return results[:3]
