"""Tests for search wrapper that returns VerseData schema.

Following TDD approach - RED → GREEN → REFACTOR
Tests written first to define expected behavior.
"""

import pytest
from typing import Any
from bhagavad_gita_chatbot.core.types import VerseData


class TestSearchWrapper:
    """Tests for search wrapper conforming to VerseData schema."""

    def test_should_return_list_of_verse_data_when_searching(self) -> None:
        """Test that search returns list[VerseData] type."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        # Search for karma yoga
        results = search_verses("What is karma yoga?", top_k=5)

        # Should return a list
        assert isinstance(results, list)

        # Each item should be VerseData
        for result in results:
            assert isinstance(result, dict)
            # Check all required fields exist
            assert "chapter" in result
            assert "verse" in result
            assert "sanskrit" in result
            assert "transliteration" in result
            assert "english" in result
            assert "hindi" in result
            assert "similarity" in result
            assert "author" in result
            assert "type" in result
            assert "metadata" in result

    def test_should_validate_field_types_when_returning_verse_data(self) -> None:
        """Test that VerseData fields have correct types."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        results = search_verses("Tell me about dharma", top_k=3)

        for result in results:
            # Type validation
            assert isinstance(result["chapter"], int)
            assert isinstance(result["verse"], int)
            assert isinstance(result["sanskrit"], str)
            assert isinstance(result["transliteration"], str)
            assert isinstance(result["english"], str)
            assert isinstance(result["hindi"], str)
            assert isinstance(result["similarity"], float)
            assert isinstance(result["author"], str)
            assert result["type"] in ["verse", "commentary"]
            assert isinstance(result["metadata"], dict)

    def test_should_return_empty_list_when_no_matches_found(self) -> None:
        """Test that search returns empty list when no matches."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        # Very obscure query unlikely to match - use high similarity threshold
        results = search_verses("xyzabc123randomquery", top_k=5, similarity_threshold=0.9)

        assert isinstance(results, list)
        assert len(results) == 0  # Should be empty with 90% similarity threshold

    def test_should_respect_top_k_limit_when_searching(self) -> None:
        """Test that search respects top_k parameter."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        # Search with specific top_k
        results = search_verses("karma", top_k=3)

        assert len(results) <= 3

    def test_should_sort_by_similarity_score_descending(self) -> None:
        """Test that results are sorted by similarity (highest first)."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        results = search_verses("What is yoga?", top_k=5)

        if len(results) > 1:
            # Check similarity scores are in descending order
            similarities = [r["similarity"] for r in results]
            assert similarities == sorted(similarities, reverse=True)

    def test_should_include_verse_content_when_searching_verses(self) -> None:
        """Test that verse results include actual verse content."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        # Search in verses collection
        results = search_verses("Chapter 2 Verse 47", top_k=1, collection="verses")

        if results:
            result = results[0]
            # Should have actual content
            assert len(result["sanskrit"]) > 0
            assert len(result["english"]) > 0
            assert result["type"] == "verse"

    def test_should_include_commentary_author_when_searching_commentaries(self) -> None:
        """Test that commentary results include author information."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        # Search in commentaries collection
        results = search_verses("karma yoga", top_k=5, collection="commentaries")

        for result in results:
            if result["type"] == "commentary":
                # Should have author (not "Original Verse")
                assert result["author"] != ""
                assert result["author"] != "Original Verse" or result["type"] == "verse"

    def test_should_handle_hindi_query_when_searching(self) -> None:
        """Test cross-lingual search with Hindi query."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        # Hindi query for "What is karma?"
        results = search_verses("कर्म क्या है?", top_k=5)

        # Should return results
        assert len(results) > 0

        # Results should be relevant to karma
        relevant_count = sum(
            1 for r in results
            if "karma" in r["english"].lower() or "कर्म" in r.get("hindi", "")
        )
        assert relevant_count > 0

    def test_should_raise_error_when_negative_top_k(self) -> None:
        """Test that negative top_k raises ValueError."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        with pytest.raises(ValueError, match="top_k must be positive"):
            search_verses("test query", top_k=-1)

    def test_should_raise_error_when_empty_query(self) -> None:
        """Test that empty query raises ValueError."""
        from bhagavad_gita_chatbot.vector_db.search_wrapper import search_verses

        with pytest.raises(ValueError, match="Query cannot be empty"):
            search_verses("", top_k=5)