"""Tests for Synthesis Agent (Task 6.0).

TDD Approach (CLAUDE.md:34-115):
- RED: Write failing tests first
- GREEN: Implement minimal code to pass
- REFACTOR: Add defensive coding

Test Naming Convention (CLAUDE.md:202-259): test_should_[result]_when_[condition]()

Architecture Reference: agent-architecture.md:646-1019
"""

from unittest.mock import patch

import pytest


class TestSynthesisAgentBasic:
    """Basic synthesis functionality tests."""

    def test_should_initialize_with_default_llm_when_no_llm_provided(self) -> None:
        """Test that Synthesis Agent initializes with default LLM from config."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()

        assert agent is not None
        assert agent.llm is not None

    def test_should_synthesize_verse_response_when_verse_lookup_query(self) -> None:
        """Test synthesis for verse lookup query type.

        Given: A verse lookup query with 1 verse retrieved
        When: SynthesisAgent synthesizes response
        Then: Should return response text, citations, and confidence
        And: Response should be concise (200-400 words target)
        """
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        query = "What does BG 2.47 mean?"
        query_type = "verse_lookup"
        verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
                "transliteration": "karmaṇy-evādhikāras-te mā phaleṣu kadācana",
                "english": "Your right is to work only, but never to its fruits.",
                "hindi": "तुम्हारा अधिकार केवल कर्म में है, फल में नहीं।",
                "similarity": 0.95,
                "author": "Original Verse",
                "type": "verse",
                "metadata": {},
            }
        ]

        result = agent.synthesize(query, query_type, verses)

        assert result.response_text is not None
        assert len(result.response_text) > 0
        assert len(result.citations) >= 1
        assert result.confidence > 0.0
        assert result.sources_used == 1
        assert result.synthesis_strategy == "verse_lookup"

    def test_should_synthesize_thematic_response_when_thematic_query(self) -> None:
        """Test synthesis for thematic query type.

        Given: A thematic query with 5 verses retrieved
        When: SynthesisAgent synthesizes response
        Then: Should combine multiple verses into coherent explanation
        And: Response should be moderate length (400-600 words target)
        """
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        query = "What is karma yoga?"
        query_type = "thematic"
        verses = [
            {
                "chapter": 3,
                "verse": i,
                "sanskrit": f"Sanskrit text {i}",
                "transliteration": f"transliteration {i}",
                "english": f"English translation {i}",
                "hindi": f"Hindi translation {i}",
                "similarity": 0.85 - (i * 0.02),
                "author": "Shankaracharya",
                "type": "commentary",
                "metadata": {},
            }
            for i in range(1, 6)
        ]

        result = agent.synthesize(query, query_type, verses)

        assert result.response_text is not None
        assert len(result.citations) >= 3  # Should cite multiple sources
        assert result.sources_used == 5
        assert result.synthesis_strategy == "thematic"

    def test_should_include_citations_when_synthesizing_response(self) -> None:
        """Test that all responses include proper citations.

        Given: Any query with retrieved verses
        When: SynthesisAgent synthesizes response
        Then: Citations should be in format "BG X.Y - Author"
        And: All retrieved verses should be cited
        """
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.9,
                "author": "Shankaracharya",
                "type": "commentary",
                "metadata": {},
            }
        ]

        result = agent.synthesize("test query", "verse_lookup", verses)

        assert len(result.citations) > 0
        assert "BG 2.47" in result.citations[0]
        assert "Shankaracharya" in result.citations[0]

    def test_should_raise_valueerror_when_query_empty(self) -> None:
        """Test that empty query raises ValueError (defensive coding)."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 1,
                "verse": 1,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.9,
                "author": "Author",
                "type": "verse",
                "metadata": {},
            }
        ]

        with pytest.raises(ValueError, match="query cannot be empty"):
            agent.synthesize("", "verse_lookup", verses)

        with pytest.raises(ValueError, match="query cannot be empty"):
            agent.synthesize("   ", "verse_lookup", verses)

    def test_should_raise_typeerror_when_query_not_string(self) -> None:
        """Test that non-string query raises TypeError (defensive coding)."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 1,
                "verse": 1,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.9,
                "author": "Author",
                "type": "verse",
                "metadata": {},
            }
        ]

        with pytest.raises(TypeError, match="query must be a string"):
            agent.synthesize(123, "verse_lookup", verses)  # type: ignore

    def test_should_return_low_confidence_when_no_verses_retrieved(self) -> None:
        """Test handling of empty retrieval results.

        Given: No verses retrieved (empty list)
        When: SynthesisAgent attempts synthesis
        Then: Should return error message with 0.0 confidence
        And: Should not attempt LLM synthesis
        """
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        result = agent.synthesize("test query", "thematic", [])

        assert result.confidence == 0.0
        assert result.sources_used == 0
        assert "couldn't find" in result.response_text.lower() or "rephrase" in result.response_text.lower()

    def test_should_handle_empty_retrieval_results(self) -> None:
        """Test that empty verses list returns graceful error."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        result = agent.synthesize("What is dharma?", "philosophical", [])

        assert result.response_text is not None
        assert result.confidence == 0.0
        assert len(result.citations) == 0


class TestPromptEngineering:
    """Test prompt engineering and strategy selection."""

    def test_should_use_verse_prompt_when_verse_lookup(self) -> None:
        """Test that verse lookup queries use appropriate prompt strategy."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()

        # Verify VERSE_LOOKUP_PROMPT exists and contains appropriate guidance
        assert hasattr(agent, "VERSE_LOOKUP_PROMPT")
        assert "verse" in agent.VERSE_LOOKUP_PROMPT.lower() or "200-400" in agent.VERSE_LOOKUP_PROMPT

    def test_should_use_thematic_prompt_when_thematic_query(self) -> None:
        """Test that thematic queries use appropriate prompt strategy."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()

        # Verify THEMATIC_PROMPT exists and contains appropriate guidance
        assert hasattr(agent, "THEMATIC_PROMPT")
        assert "thematic" in agent.THEMATIC_PROMPT.lower() or "400-600" in agent.THEMATIC_PROMPT

    def test_should_emphasize_source_attribution_in_all_prompts(self) -> None:
        """Test that system prompt enforces source attribution.

        Reference: agent-architecture.md:847-851 (faithfulness requirements)
        """
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()

        # Verify SYSTEM_PROMPT_BASE emphasizes citations
        assert hasattr(agent, "SYSTEM_PROMPT_BASE")
        assert "cite" in agent.SYSTEM_PROMPT_BASE.lower() or "citation" in agent.SYSTEM_PROMPT_BASE.lower()
        assert "source" in agent.SYSTEM_PROMPT_BASE.lower()

    def test_should_include_conversation_context_when_followup(self) -> None:
        """Test that follow-up queries include conversation context."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.9,
                "author": "Author",
                "type": "verse",
                "metadata": {},
            }
        ]
        context = "Previous conversation about karma yoga"

        result = agent.synthesize("Tell me more", "thematic", verses, conversation_context=context)

        # Should successfully synthesize with context
        assert result.response_text is not None

    def test_should_prohibit_fabrication_in_system_prompt(self) -> None:
        """Test that system prompt prohibits hallucination/fabrication.

        Reference: agent-architecture.md:847-851
        """
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()

        # Verify prompt prohibits fabrication
        assert "NEVER fabricate" in agent.SYSTEM_PROMPT_BASE or "only" in agent.SYSTEM_PROMPT_BASE.lower()

    def test_should_format_sources_with_all_metadata(self) -> None:
        """Test that _format_sources includes all verse metadata."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "Sanskrit text",
                "transliteration": "transliteration text",
                "english": "English text",
                "hindi": "Hindi text",
                "similarity": 0.92,
                "author": "Shankaracharya",
                "type": "commentary",
                "metadata": {},
            }
        ]

        formatted = agent._format_sources(verses)

        assert "Chapter 2" in formatted
        assert "Verse 47" in formatted
        assert "Sanskrit text" in formatted
        assert "English text" in formatted
        assert "0.92" in formatted or "92" in formatted


class TestMultiSourceIntegration:
    """Test multi-source commentary integration."""

    def test_should_combine_verse_and_commentaries_coherently(self) -> None:
        """Test combining verse with multiple commentaries.

        Given: 1 verse + 3 commentaries from different scholars
        When: SynthesisAgent synthesizes
        Then: Should integrate all perspectives coherently
        """
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "verse text",
                "transliteration": "trans",
                "english": "Your right is to work only",
                "hindi": "hindi",
                "similarity": 0.95,
                "author": "Original Verse",
                "type": "verse",
                "metadata": {},
            },
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "",
                "transliteration": "",
                "english": "Commentary by Shankara",
                "hindi": "",
                "similarity": 0.90,
                "author": "Shankaracharya",
                "type": "commentary",
                "metadata": {},
            },
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "",
                "transliteration": "",
                "english": "Commentary by Ramanuja",
                "hindi": "",
                "similarity": 0.88,
                "author": "Ramanuja",
                "type": "commentary",
                "metadata": {},
            },
        ]

        result = agent.synthesize("Explain BG 2.47", "verse_lookup", verses)

        assert result.sources_used == 3
        assert len(result.citations) >= 1  # Should cite sources

    def test_should_track_all_sources_used_in_citations(self) -> None:
        """Test that all sources are tracked in citations list."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": i,
                "verse": 1,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.85,
                "author": f"Author{i}",
                "type": "commentary",
                "metadata": {},
            }
            for i in range(1, 4)
        ]

        result = agent.synthesize("test", "thematic", verses)

        # Should have citations for different chapters
        assert len(result.citations) >= 3

    def test_should_deduplicate_citations_when_same_verse_multiple_times(self) -> None:
        """Test citation deduplication for same verse from multiple authors."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.9,
                "author": "Shankaracharya",
                "type": "commentary",
                "metadata": {},
            },
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.88,
                "author": "Ramanuja",
                "type": "commentary",
                "metadata": {},
            },
        ]

        citations = agent._extract_citations(verses)

        # Should have 2 citations (different authors, same verse)
        assert len(citations) == 2
        assert any("Shankaracharya" in c for c in citations)
        assert any("Ramanuja" in c for c in citations)

    def test_should_calculate_confidence_based_on_similarity(self) -> None:
        """Test confidence calculation based on retrieval similarity scores.

        Reference: agent-architecture.md:1260-1295
        """
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        high_sim_verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.95,
                "author": "Author",
                "type": "verse",
                "metadata": {},
            }
        ]
        low_sim_verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.50,
                "author": "Author",
                "type": "verse",
                "metadata": {},
            }
        ]

        high_conf = agent._calculate_confidence("verse_lookup", high_sim_verses, "A long response" * 20)
        low_conf = agent._calculate_confidence("verse_lookup", low_sim_verses, "A long response" * 20)

        assert high_conf > low_conf

    def test_should_lower_confidence_when_response_too_short(self) -> None:
        """Test confidence penalty for short responses."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.90,
                "author": "Author",
                "type": "verse",
                "metadata": {},
            }
        ]

        conf_long = agent._calculate_confidence("verse_lookup", verses, "Long response" * 50)
        conf_short = agent._calculate_confidence("verse_lookup", verses, "Short")

        assert conf_long > conf_short


class TestResponseFormatting:
    """Test response formatting and output structure."""

    def test_should_format_citations_as_bg_chapter_verse_author(self) -> None:
        """Test citation format: 'BG X.Y - Author'.

        Reference: agent-architecture.md:1010-1013
        """
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "text",
                "transliteration": "trans",
                "english": "eng",
                "hindi": "hi",
                "similarity": 0.9,
                "author": "Shankaracharya",
                "type": "commentary",
                "metadata": {},
            }
        ]

        citations = agent._extract_citations(verses)

        assert len(citations) == 1
        assert citations[0] == "BG 2.47 - Shankaracharya"

    def test_should_return_pydantic_model_with_all_fields(self) -> None:
        """Test that SynthesisResult is a Pydantic model with all required fields."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisResult

        result = SynthesisResult(
            response_text="Test response",
            citations=["BG 2.47 - Author"],
            confidence=0.85,
            sources_used=1,
            synthesis_strategy="verse_lookup",
        )

        assert result.response_text == "Test response"
        assert result.citations == ["BG 2.47 - Author"]
        assert result.confidence == 0.85
        assert result.sources_used == 1
        assert result.synthesis_strategy == "verse_lookup"

    def test_should_calculate_sources_used_count(self) -> None:
        """Test that sources_used matches number of input verses."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": i,
                "verse": 1,
                "sanskrit": "t",
                "transliteration": "t",
                "english": "e",
                "hindi": "h",
                "similarity": 0.8,
                "author": "A",
                "type": "verse",
                "metadata": {},
            }
            for i in range(1, 6)
        ]

        result = agent.synthesize("test", "thematic", verses)

        assert result.sources_used == 5

    def test_should_include_synthesis_strategy_in_result(self) -> None:
        """Test that synthesis strategy is tracked in result."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 1,
                "verse": 1,
                "sanskrit": "t",
                "transliteration": "t",
                "english": "e",
                "hindi": "h",
                "similarity": 0.9,
                "author": "A",
                "type": "verse",
                "metadata": {},
            }
        ]

        result_verse = agent.synthesize("test", "verse_lookup", verses)
        result_thematic = agent.synthesize("test", "thematic", verses)
        result_phil = agent.synthesize("test", "philosophical", verses)

        assert result_verse.synthesis_strategy == "verse_lookup"
        assert result_thematic.synthesis_strategy == "thematic"
        assert result_phil.synthesis_strategy == "philosophical"


class TestDefensiveCoding:
    """Test defensive coding patterns (CLAUDE.md:117-152)."""

    def test_should_raise_valueerror_for_invalid_query_type(self) -> None:
        """Test that invalid query_type raises ValueError."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 1,
                "verse": 1,
                "sanskrit": "t",
                "transliteration": "t",
                "english": "e",
                "hindi": "h",
                "similarity": 0.9,
                "author": "A",
                "type": "verse",
                "metadata": {},
            }
        ]

        with pytest.raises(ValueError, match="query_type must be one of"):
            agent.synthesize("test", "invalid_type", verses)  # type: ignore

    def test_should_handle_llm_error_gracefully(self) -> None:
        """Test that LLM errors are caught and re-raised with context."""
        from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent

        agent = SynthesisAgent()
        verses = [
            {
                "chapter": 1,
                "verse": 1,
                "sanskrit": "t",
                "transliteration": "t",
                "english": "e",
                "hindi": "h",
                "similarity": 0.9,
                "author": "A",
                "type": "verse",
                "metadata": {},
            }
        ]

        # Patch the synthesize method's LLM call
        with patch("bhagavad_gita_chatbot.agents.synthesis.SynthesisAgent._build_synthesis_prompt"):
            # Make the LLM.invoke fail by patching at a lower level
            def mock_invoke(*args, **kwargs):
                raise Exception("LLM API error")

            # Temporarily replace invoke
            original_method = type(agent.llm).invoke
            type(agent.llm).invoke = mock_invoke

            try:
                with pytest.raises(RuntimeError, match="Synthesis generation failed"):
                    agent.synthesize("test", "verse_lookup", verses)
            finally:
                type(agent.llm).invoke = original_method
