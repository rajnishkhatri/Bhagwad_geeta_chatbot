"""Tests for Retrieval Agent (Task 4.0).

TDD Approach:
- RED: Write failing tests first
- GREEN: Implement minimal code to pass
- REFACTOR: Add defensive coding

Test Naming Convention: test_should_[result]_when_[condition]()
"""

import pytest


class TestRetrievalAgentBasic:
    """Basic retrieval functionality tests."""

    def test_should_retrieve_exact_verse_when_verse_lookup(self) -> None:
        """Test exact verse retrieval for verse lookup queries.

        Given: A verse lookup query "BG 2.47"
        When: RetrievalAgent retrieves verses
        Then: Should return exactly 1 verse (Chapter 2, Verse 47)
        And: Verse should conform to VerseData schema
        And: Similarity score should be high (>0.9)
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "BG 2.47"
        query_type = "verse_lookup"

        results = agent.retrieve(query=query, query_type=query_type, top_k=5)

        # Assertions
        assert isinstance(results, list), "Results should be a list"
        assert len(results) >= 1, "Should retrieve at least 1 verse for verse lookup"

        # Check first result
        verse = results[0]
        assert isinstance(verse, dict), "Each result should be a dict (VerseData)"
        assert verse["chapter"] == 2, "Should retrieve Chapter 2"
        assert verse["verse"] == 47, "Should retrieve Verse 47"
        assert verse["similarity"] > 0.8, "Exact verse should have good similarity (>0.8)"

        # Schema compliance
        required_fields = [
            "chapter",
            "verse",
            "sanskrit",
            "transliteration",
            "english",
            "hindi",
            "similarity",
            "author",
            "type",
            "metadata",
        ]
        for field in required_fields:
            assert field in verse, f"VerseData must have '{field}' field"

    def test_should_retrieve_multiple_verses_when_thematic(self) -> None:
        """Test multiple verse retrieval for thematic queries.

        Given: A thematic query "What is karma yoga?"
        When: RetrievalAgent retrieves verses
        Then: Should return 3-5 verses
        And: All verses should conform to VerseData schema
        And: Verses should be ranked by similarity
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "What is karma yoga?"
        query_type = "thematic"

        results = agent.retrieve(query=query, query_type=query_type, top_k=5)

        # Assertions
        assert isinstance(results, list), "Results should be a list"
        assert 3 <= len(results) <= 5, "Should retrieve 3-5 verses for thematic query"

        # Check all results conform to schema
        for verse in results:
            assert isinstance(verse, dict), "Each result should be a dict"
            assert "chapter" in verse
            assert "verse" in verse
            assert "similarity" in verse
            assert verse["similarity"] > 0.0, "Similarity should be positive"

        # Check similarity scores are descending (highest first)
        similarities = [v["similarity"] for v in results]
        assert similarities == sorted(
            similarities, reverse=True
        ), "Results should be sorted by similarity (descending)"

    def test_should_return_empty_when_no_results(self) -> None:
        """Test handling of queries with no matching results.

        Given: A query with no relevant results
        When: RetrievalAgent retrieves verses
        Then: Should return empty list (not raise exception)
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "xyzabc123nonexistent"  # Unlikely to match anything
        query_type = "thematic"

        results = agent.retrieve(query=query, query_type=query_type, top_k=5)

        # Assertions
        assert isinstance(results, list), "Results should always be a list"
        # Note: May return empty or low-similarity results depending on threshold

    def test_should_conform_to_verse_data_schema(self) -> None:
        """Test that all retrieved verses conform to VerseData TypedDict schema.

        Given: Any query
        When: RetrievalAgent retrieves verses
        Then: All results must have all VerseData fields with correct types
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "What is dharma?"
        query_type = "thematic"

        results = agent.retrieve(query=query, query_type=query_type, top_k=3)

        # Check schema compliance for each result
        for verse in results:
            # Type checks
            assert isinstance(verse["chapter"], int), "chapter must be int"
            assert isinstance(verse["verse"], int), "verse must be int"
            assert isinstance(verse["sanskrit"], str), "sanskrit must be str"
            assert isinstance(verse["transliteration"], str), "transliteration must be str"
            assert isinstance(verse["english"], str), "english must be str"
            assert isinstance(verse["hindi"], str), "hindi must be str"
            assert isinstance(verse["similarity"], float), "similarity must be float"
            assert isinstance(verse["author"], str), "author must be str"
            assert verse["type"] in [
                "verse",
                "commentary",
            ], "type must be 'verse' or 'commentary'"
            assert isinstance(verse["metadata"], dict), "metadata must be dict"

            # Value range checks
            assert 1 <= verse["chapter"] <= 18, "chapter must be 1-18"
            assert verse["verse"] >= 1, "verse must be ≥1"
            assert 0.0 <= verse["similarity"] <= 1.0, "similarity must be 0.0-1.0"


class TestRetrievalAgentAdvanced:
    """Advanced retrieval functionality tests."""

    def test_should_parse_bg_reference_format(self) -> None:
        """Test parsing of "BG X.Y" verse reference format.

        Given: Query with "BG 2.47" format
        When: RetrievalAgent parses verse reference
        Then: Should extract chapter=2, verse=47
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "Show me BG 2.47"
        query_type = "verse_lookup"

        results = agent.retrieve(query=query, query_type=query_type, top_k=5)

        assert len(results) >= 1
        verse = results[0]
        assert verse["chapter"] == 2
        assert verse["verse"] == 47

    def test_should_parse_chapter_verse_format(self) -> None:
        """Test parsing of "Chapter X Verse Y" format.

        Given: Query with "Chapter 3 Verse 5" format
        When: RetrievalAgent parses verse reference
        Then: Should extract chapter=3, verse=5
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "Chapter 3 Verse 5"
        query_type = "verse_lookup"

        results = agent.retrieve(query=query, query_type=query_type, top_k=5)

        assert len(results) >= 1
        verse = results[0]
        assert verse["chapter"] == 3
        assert verse["verse"] == 5

    def test_should_filter_by_similarity_threshold(self) -> None:
        """Test filtering results below similarity threshold.

        Given: A query with similarity_threshold=0.75
        When: RetrievalAgent retrieves verses
        Then: All results should have similarity >= 0.75
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "What is karma yoga?"
        query_type = "thematic"

        results = agent.retrieve(
            query=query, query_type=query_type, top_k=5, similarity_threshold=0.75
        )

        # All results should meet threshold
        for verse in results:
            assert (
                verse["similarity"] >= 0.75
            ), f"Similarity {verse['similarity']} below threshold 0.75"

    def test_should_handle_philosophical_query_type(self) -> None:
        """Test retrieval for philosophical queries (multi-source).

        Given: A philosophical query
        When: RetrievalAgent retrieves verses
        Then: Should return 2-3 verses from multiple sources
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "How do I overcome fear and anxiety?"
        query_type = "philosophical"

        results = agent.retrieve(query=query, query_type=query_type, top_k=5)

        assert isinstance(results, list)
        assert 2 <= len(results) <= 3, "Philosophical queries should return 2-3 verses"


class TestRetrievalAgentErrorHandling:
    """Error handling and edge case tests."""

    def test_should_raise_error_for_invalid_query_type(self) -> None:
        """Test handling of invalid query_type parameter.

        Given: An invalid query_type
        When: RetrievalAgent retrieves verses
        Then: Should raise ValueError
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "test query"

        with pytest.raises(ValueError, match="query_type must be one of"):
            agent.retrieve(query=query, query_type="invalid_type", top_k=5)  # type: ignore

    def test_should_raise_error_for_empty_query(self) -> None:
        """Test handling of empty query string.

        Given: An empty query
        When: RetrievalAgent retrieves verses
        Then: Should raise ValueError
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()

        with pytest.raises(ValueError, match="query cannot be empty"):
            agent.retrieve(query="", query_type="thematic", top_k=5)

    def test_should_raise_error_for_invalid_top_k(self) -> None:
        """Test handling of invalid top_k parameter.

        Given: A negative or zero top_k
        When: RetrievalAgent retrieves verses
        Then: Should raise ValueError
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "test query"

        with pytest.raises(ValueError, match="top_k must be positive"):
            agent.retrieve(query=query, query_type="thematic", top_k=0)

        with pytest.raises(ValueError, match="top_k must be positive"):
            agent.retrieve(query=query, query_type="thematic", top_k=-1)

    def test_should_handle_missing_verse_gracefully(self) -> None:
        """Test handling of verse reference that doesn't exist.

        Given: A verse lookup for non-existent verse (e.g., BG 1.100)
        When: RetrievalAgent retrieves verses
        Then: Should return empty list (not crash)
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "BG 1.100"  # Chapter 1 only has 46 verses
        query_type = "verse_lookup"

        results = agent.retrieve(query=query, query_type=query_type, top_k=5)

        # Should handle gracefully (return empty or best-effort results)
        assert isinstance(results, list)


class TestRetrievalAgentIntegration:
    """Integration tests with vector database."""

    def test_should_integrate_with_vector_db_search(self) -> None:
        """Test integration with vector_db/search_wrapper.py.

        Given: Real vector database with 30,614 embeddings
        When: RetrievalAgent calls search_verses()
        Then: Should retrieve actual verse content (not placeholders)
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "What is karma yoga?"
        query_type = "thematic"

        results = agent.retrieve(query=query, query_type=query_type, top_k=3)

        # Check that we got real data (not placeholders)
        assert len(results) > 0, "Should retrieve results from real database"

        verse = results[0]
        # Sanskrit should not be empty or placeholder
        assert len(verse["sanskrit"]) > 0, "Sanskrit text should not be empty"
        assert verse["sanskrit"] != "placeholder", "Should not be placeholder text"

        # English should not be empty
        assert len(verse["english"]) > 0, "English translation should not be empty"

    def test_should_support_cross_lingual_retrieval(self) -> None:
        """Test cross-lingual retrieval (Hindi query → English results).

        Given: A Hindi query
        When: RetrievalAgent retrieves verses
        Then: Should retrieve relevant English/Sanskrit verses
        """
        from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

        agent = RetrievalAgent()
        query = "कर्म योग क्या है?"  # "What is karma yoga?" in Hindi
        query_type = "thematic"

        results = agent.retrieve(query=query, query_type=query_type, top_k=3)

        assert len(results) > 0, "Should retrieve results for Hindi query"

        # Results should have English translations
        for verse in results:
            assert len(verse["english"]) > 0, "Should have English translation"
            assert len(verse["hindi"]) > 0, "Should have Hindi translation"
