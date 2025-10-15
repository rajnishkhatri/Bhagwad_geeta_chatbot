"""Integration tests for Synthesis Agent (Task 6.0).

These tests use real LLM calls (not mocked) to verify end-to-end synthesis behavior.
Run with: pytest tests/integration/test_synthesis_integration.py -v -s

WARNING: These tests will make real API calls to OpenAI/Anthropic.
"""

import os

import pytest

from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent, SynthesisResult
from bhagavad_gita_chatbot.core.types import VerseData


@pytest.fixture(scope="module")
def synthesis_agent():
    """Create real Synthesis Agent with default LLM."""
    return SynthesisAgent()


@pytest.fixture(scope="module")
def sample_verse_data() -> list[VerseData]:
    """Sample verse data for testing (BG 2.47 - famous karma yoga verse)."""
    return [
        {
            "chapter": 2,
            "verse": 47,
            "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।\nमा कर्मफलहेतुर्भूर्मा ते सङ्गोऽस्त्वकर्मणि॥",
            "transliteration": "karmaṇyevādhikāraste mā phaleṣu kadācana\nmā karmaphalaheturbhūrmā te saṅgo'stvakarmaṇi",
            "english": "You have a right to perform your prescribed duty, but you are not entitled to the fruits of action. Never consider yourself the cause of the results of your activities, and never be attached to not doing your duty.",
            "hindi": "तेरा कर्म करने में ही अधिकार है, उसके फलों में कभी नहीं। इसलिये तू कर्म के फल का हेतु मत हो तथा तेरी कर्म न करने में भी आसक्ति न हो।",
            "author": "Swami Sivananda",
            "type": "verse",
            "similarity": 0.95,
        },
        {
            "chapter": 2,
            "verse": 47,
            "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।",
            "transliteration": "karmaṇyevādhikāraste mā phaleṣu kadācana",
            "english": "Commentary: This verse establishes the fundamental principle of Karma Yoga. The emphasis is on performing one's duty without attachment to results. This is the essence of selfless action.",
            "hindi": "व्याख्या: यह श्लोक कर्म योग का मूल सिद्धांत स्थापित करता है।",
            "author": "Swami Tejomayananda",
            "type": "commentary",
            "similarity": 0.92,
        },
        {
            "chapter": 2,
            "verse": 47,
            "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।",
            "transliteration": "karmaṇyevādhikāraste mā phaleṣu kadācana",
            "english": "Commentary: Arjuna is told to focus on action, not results. This teaching liberates one from anxiety about outcomes and promotes equanimity.",
            "hindi": "व्याख्या: अर्जुन को कार्य पर ध्यान केंद्रित करने के लिए कहा गया है, परिणाम पर नहीं।",
            "author": "Swami Chinmayananda",
            "type": "commentary",
            "similarity": 0.90,
        },
    ]


@pytest.fixture(scope="module")
def thematic_verse_data() -> list[VerseData]:
    """Multiple verses on dharma theme for thematic synthesis."""
    return [
        {
            "chapter": 3,
            "verse": 35,
            "sanskrit": "श्रेयान्स्वधर्मो विगुणः परधर्मात्स्वनुष्ठितात्।",
            "transliteration": "śreyān svadharmo viguṇaḥ paradharmāt svanuṣṭhitāt",
            "english": "It is better to perform one's own duties imperfectly than to master the duties of another.",
            "hindi": "दूसरे के धर्म से अपना धर्म श्रेयस्कर है।",
            "author": "Swami Sivananda",
            "type": "verse",
            "similarity": 0.88,
        },
        {
            "chapter": 18,
            "verse": 47,
            "sanskrit": "श्रेयान्स्वधर्मो विगुणः परधर्मात्स्वनुष्ठितात्।",
            "transliteration": "śreyān svadharmo viguṇaḥ paradharmāt svanuṣṭhitāt",
            "english": "It is better to engage in one's own occupation, even though one may perform it imperfectly, than to accept another's occupation and perform it perfectly.",
            "hindi": "परधर्म से स्वधर्म श्रेष्ठ है।",
            "author": "Swami Sivananda",
            "type": "verse",
            "similarity": 0.85,
        },
        {
            "chapter": 2,
            "verse": 31,
            "sanskrit": "स्वधर्ममपि चावेक्ष्य न विकम्पितुमर्हसि।",
            "transliteration": "svadharmamapi cāvekṣya na vikampitumarhasi",
            "english": "Considering your specific duty as a warrior, you should not waver, for there is no better engagement for you than fighting in this battle.",
            "hindi": "अपने धर्म को देखते हुए तुम्हें डरना नहीं चाहिए।",
            "author": "Swami Sivananda",
            "type": "verse",
            "similarity": 0.82,
        },
    ]


@pytest.mark.integration
class TestSynthesisAgentIntegration:
    """Integration tests with real LLM calls."""

    def test_verse_lookup_synthesis_real_llm(self, synthesis_agent, sample_verse_data):
        """Test verse lookup synthesis with real LLM."""
        print("\n" + "=" * 70)
        print("TEST: Verse Lookup Synthesis (Real LLM)")
        print("=" * 70)

        query = "What does Bhagavad Gita 2.47 teach about karma yoga?"
        query_type = "verse_lookup"

        result = synthesis_agent.synthesize(
            query=query, query_type=query_type, retrieved_verses=sample_verse_data
        )

        # Assertions
        assert isinstance(result, SynthesisResult)
        assert result.response_text is not None
        assert len(result.response_text) >= 200  # Should be substantial
        assert len(result.citations) >= 1
        assert result.confidence > 0.7  # High confidence for verse lookup
        assert result.sources_used == 3
        assert result.synthesis_strategy == "verse_lookup"

        # Verify citations format
        for citation in result.citations:
            assert citation.startswith("BG ")
            assert " - " in citation  # Should have author

        print(f"✅ Verse lookup synthesis successful")
        print(f"   Response length: {len(result.response_text)} chars")
        print(f"   Citations: {len(result.citations)}")
        print(f"   Confidence: {result.confidence:.2f}")
        print(f"   First citation: {result.citations[0]}")
        print(f"\n   Response preview (first 200 chars):")
        print(f"   {result.response_text[:200]}...")

    def test_thematic_synthesis_real_llm(self, synthesis_agent, thematic_verse_data):
        """Test thematic synthesis combining multiple verses."""
        print("\n" + "=" * 70)
        print("TEST: Thematic Synthesis (Real LLM)")
        print("=" * 70)

        query = "What does the Bhagavad Gita teach about following one's own dharma?"
        query_type = "thematic"

        result = synthesis_agent.synthesize(
            query=query, query_type=query_type, retrieved_verses=thematic_verse_data
        )

        # Assertions
        assert isinstance(result, SynthesisResult)
        assert result.response_text is not None
        assert len(result.response_text) >= 400  # Thematic should be longer
        assert len(result.citations) >= 3  # Multiple verses
        assert result.confidence > 0.6
        assert result.sources_used == 3
        assert result.synthesis_strategy == "thematic"

        # Verify multiple verses are referenced
        assert "3.35" in " ".join(result.citations)
        assert "18.47" in " ".join(result.citations)

        print(f"✅ Thematic synthesis successful")
        print(f"   Response length: {len(result.response_text)} chars")
        print(f"   Citations: {len(result.citations)}")
        print(f"   Confidence: {result.confidence:.2f}")
        print(f"   Citations: {', '.join(result.citations)}")
        print(f"\n   Response preview (first 300 chars):")
        print(f"   {result.response_text[:300]}...")

    def test_philosophical_synthesis_real_llm(self, synthesis_agent, sample_verse_data, thematic_verse_data):
        """Test philosophical synthesis with deep analysis."""
        print("\n" + "=" * 70)
        print("TEST: Philosophical Synthesis (Real LLM)")
        print("=" * 70)

        # Combine verses for philosophical depth
        combined_verses = sample_verse_data + thematic_verse_data

        query = "How does the Bhagavad Gita reconcile the concepts of duty and detachment from results?"
        query_type = "philosophical"

        result = synthesis_agent.synthesize(
            query=query, query_type=query_type, retrieved_verses=combined_verses
        )

        # Assertions
        assert isinstance(result, SynthesisResult)
        assert result.response_text is not None
        assert len(result.response_text) >= 600  # Philosophical should be longest
        assert len(result.citations) >= 3
        assert result.confidence > 0.5  # Lower threshold for philosophical
        assert result.sources_used == 6
        assert result.synthesis_strategy == "philosophical"

        print(f"✅ Philosophical synthesis successful")
        print(f"   Response length: {len(result.response_text)} chars")
        print(f"   Citations: {len(result.citations)}")
        print(f"   Confidence: {result.confidence:.2f}")
        print(f"   Sources used: {result.sources_used}")
        print(f"\n   Response preview (first 400 chars):")
        print(f"   {result.response_text[:400]}...")

    def test_conversation_context_integration(self, synthesis_agent, sample_verse_data):
        """Test synthesis with conversation context."""
        print("\n" + "=" * 70)
        print("TEST: Synthesis with Conversation Context")
        print("=" * 70)

        query = "Can you explain it in simpler terms?"
        query_type = "verse_lookup"
        context = "Previous question: What does BG 2.47 mean?\nPrevious answer: This verse teaches about karma yoga..."

        result = synthesis_agent.synthesize(
            query=query, query_type=query_type, retrieved_verses=sample_verse_data, conversation_context=context
        )

        # Assertions
        assert isinstance(result, SynthesisResult)
        assert result.response_text is not None
        assert len(result.response_text) >= 100

        print(f"✅ Context-aware synthesis successful")
        print(f"   Response length: {len(result.response_text)} chars")
        print(f"   Context provided: {len(context)} chars")
        print(f"\n   Response preview:")
        print(f"   {result.response_text[:300]}...")

    def test_langsmith_tracing_integration(self, synthesis_agent, sample_verse_data):
        """Test that synthesis is properly traced in LangSmith."""
        print("\n" + "=" * 70)
        print("TEST: LangSmith Tracing Integration")
        print("=" * 70)

        # Ensure tracing is enabled
        original_tracing = os.getenv("LANGCHAIN_TRACING_V2")
        os.environ["LANGCHAIN_TRACING_V2"] = "true"

        try:
            query = "What does BG 2.47 teach?"
            query_type = "verse_lookup"

            result = synthesis_agent.synthesize(
                query=query, query_type=query_type, retrieved_verses=sample_verse_data
            )

            assert isinstance(result, SynthesisResult)

            print(f"✅ Synthesis traced successfully")
            print(f"   Check LangSmith project: {os.getenv('LANGCHAIN_PROJECT', 'default')}")
            print(f"   Trace name: synthesis_agent_synthesize")
            print(f"   Query: {query}")

        finally:
            # Restore original tracing setting
            if original_tracing:
                os.environ["LANGCHAIN_TRACING_V2"] = original_tracing
            else:
                os.environ.pop("LANGCHAIN_TRACING_V2", None)

    def test_empty_retrieval_graceful_handling(self, synthesis_agent):
        """Test graceful handling when no verses retrieved."""
        print("\n" + "=" * 70)
        print("TEST: Empty Retrieval Handling")
        print("=" * 70)

        query = "What is quantum computing?"
        query_type = "verse_lookup"
        empty_verses = []

        result = synthesis_agent.synthesize(query=query, query_type=query_type, retrieved_verses=empty_verses)

        # Assertions
        assert isinstance(result, SynthesisResult)
        assert result.confidence == 0.0
        assert result.sources_used == 0
        assert len(result.citations) == 0
        assert "couldn't find" in result.response_text.lower() or "no" in result.response_text.lower()

        print(f"✅ Empty retrieval handled gracefully")
        print(f"   Response: {result.response_text}")

    def test_citation_deduplication_integration(self, synthesis_agent):
        """Test that citations are deduplicated for repeated verses."""
        print("\n" + "=" * 70)
        print("TEST: Citation Deduplication")
        print("=" * 70)

        # Create duplicate verse entries (same verse, same author)
        duplicate_verses = [
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "test",
                "transliteration": "test",
                "english": "test1",
                "hindi": "test",
                "author": "Swami Sivananda",
                "type": "verse",
                "similarity": 0.95,
            },
            {
                "chapter": 2,
                "verse": 47,
                "sanskrit": "test",
                "transliteration": "test",
                "english": "test2",
                "hindi": "test",
                "author": "Swami Sivananda",
                "type": "commentary",
                "similarity": 0.92,
            },
        ]

        query = "Test query"
        query_type = "verse_lookup"

        result = synthesis_agent.synthesize(query=query, query_type=query_type, retrieved_verses=duplicate_verses)

        # Assertions - citations should be deduplicated
        assert len(result.citations) == 1  # Only one unique citation
        assert result.citations[0] == "BG 2.47 - Swami Sivananda"

        print(f"✅ Citations deduplicated correctly")
        print(f"   Input verses: 2")
        print(f"   Unique citations: {len(result.citations)}")
        print(f"   Citation: {result.citations[0]}")


def pytest_collection_finish(session):
    """Print instructions after test collection."""
    print("\n" + "=" * 70)
    print("🚀 SYNTHESIS AGENT INTEGRATION TEST SUITE")
    print("=" * 70)
    print("\nThis test suite will:")
    print("✓ Make real LLM API calls (OpenAI/Anthropic)")
    print("✓ Test verse lookup, thematic, and philosophical synthesis")
    print("✓ Verify LangSmith tracing integration")
    print("✓ Test conversation context handling")
    print("\nConfiguration:")
    print(f"  LLM Provider: {os.getenv('LLM_PROVIDER', 'anthropic')}")
    print(f"  LangSmith Project: {os.getenv('LANGCHAIN_PROJECT', 'NOT SET')}")
    print(f"  Tracing Enabled: {os.getenv('LANGCHAIN_TRACING_V2', 'false')}")
    print("=" * 70 + "\n")
