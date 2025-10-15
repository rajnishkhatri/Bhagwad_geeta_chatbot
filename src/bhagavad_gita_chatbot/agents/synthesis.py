"""Synthesis Agent for multi-source response generation.

Architecture Reference: analysis/diagrams/agent-architecture.md:646-1019
Defensive Coding Pattern: CLAUDE.md:117-152
TDD Workflow: CLAUDE.md:34-115 (RED-GREEN-REFACTOR)

Task: 0001 Task 6.0 - Synthesis Agent & Multi-Source Responses
"""

import logging
from typing import Literal, Optional

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langsmith import traceable
from pydantic import BaseModel, Field

from bhagavad_gita_chatbot.core.config import Settings
from bhagavad_gita_chatbot.core.types import VerseData

logger = logging.getLogger(__name__)


class SynthesisResult(BaseModel):
    """Structured output for synthesis agent.

    Reference: agent-architecture.md:646
    """

    response_text: str = Field(..., description="Synthesized response")
    citations: list[str] = Field(..., description="Source citations (BG X.Y - Author)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Synthesis quality confidence")
    sources_used: int = Field(..., ge=0, description="Number of sources synthesized")
    synthesis_strategy: Literal["verse_lookup", "thematic", "philosophical"] = Field(
        ..., description="Strategy used for synthesis"
    )


class SynthesisAgent:
    """Agent for synthesizing multi-source responses with citations.

    Architecture Reference: agent-architecture.md:646-1019
    Defensive Coding: CLAUDE.md:117-152

    Synthesis Strategies (agent-architecture.md:690-856):
    - verse_lookup: Single verse + top 3 commentaries (200-400 words)
    - thematic: 3-5 verses unified synthesis (400-600 words)
    - philosophical: 5-8 verses deep analysis (600-1000 words)

    Performance Targets (agent-architecture.md:1640-1646):
    - Verse lookup synthesis: <2s
    - Thematic synthesis: <5s
    - Philosophical synthesis: <10s
    - Faithfulness: ≥95% (validated by Validator Agent)
    """

    # System prompts (per agent-architecture.md:757-855)
    SYSTEM_PROMPT_BASE = """You are a scholarly assistant for the Bhagavad Gita.

CRITICAL RULES:
1. Use ONLY information from provided sources - NEVER fabricate
2. ALWAYS cite sources: [Chapter X.Y - Author]
3. Acknowledge different interpretations when present
4. Be respectful of religious and philosophical content
5. If sources are insufficient, say "I don't have enough information"
"""

    VERSE_LOOKUP_PROMPT = """Synthesize response for VERSE LOOKUP query.

Focus:
- Provide original verse (Sanskrit + Transliteration + Translation)
- Explain meaning using 2-3 key commentaries
- Keep response concise (200-400 words)
- Cite each commentary used
"""

    THEMATIC_PROMPT = """Synthesize response for THEMATIC query.

Focus:
- Combine 3-5 related verses addressing the theme
- Integrate multiple scholarly perspectives
- Provide coherent thematic explanation (400-600 words)
- Show how different verses complement each other
- Cite all sources
"""

    PHILOSOPHICAL_PROMPT = """Synthesize response for PHILOSOPHICAL query.

Focus:
- Integrate 5-8 verses with deep commentary analysis
- Acknowledge different philosophical schools (Advaita, Vishishtadvaita, etc.)
- Provide practical guidance for modern life when appropriate
- Present multiple perspectives if interpretations differ
- Comprehensive response (600-1000 words)
- Extensive citations
"""

    def __init__(self, llm: Optional[ChatAnthropic | ChatOpenAI] = None):
        """Initialize synthesis agent.

        Defensive Pattern: CLAUDE.md:117-152 (Step 1: Type checking)

        Args:
            llm: LLM for synthesis (optional, uses config default if None)

        Raises:
            TypeError: If llm is not ChatAnthropic or ChatOpenAI
        """
        # Step 1: Type checking (defensive)
        if llm is not None and not isinstance(llm, (ChatAnthropic, ChatOpenAI)):
            raise TypeError("llm must be ChatAnthropic or ChatOpenAI")

        settings = Settings()

        if llm is None:
            if settings.llm_provider == "anthropic":
                llm = ChatAnthropic(
                    model=settings.anthropic_model,
                    temperature=0.3,  # Slight creativity for synthesis
                )
            else:  # openai
                llm = ChatOpenAI(
                    model=settings.openai_model,
                    temperature=0.3,
                )

        self.llm = llm

    @traceable(name="synthesis_agent_synthesize", run_type="chain")
    def synthesize(
        self,
        query: str,
        query_type: Literal["verse_lookup", "thematic", "philosophical"],
        retrieved_verses: list[VerseData],
        conversation_context: Optional[str] = None,
    ) -> SynthesisResult:
        """Synthesize coherent response from retrieved verses.

        Defensive Pattern: CLAUDE.md:117-152 (5-step function template)
        Architecture: agent-architecture.md:692-756

        Args:
            query: Original user query
            query_type: Type of query (determines synthesis strategy)
            retrieved_verses: Retrieved verses from Retrieval Agent
            conversation_context: Optional conversation history for follow-ups

        Returns:
            SynthesisResult with response, citations, and confidence

        Raises:
            TypeError: If argument types are invalid
            ValueError: If query is empty or query_type is invalid
            RuntimeError: If LLM synthesis fails
        """
        # Step 1: Type checking (defensive - CLAUDE.md:135-137)
        if not isinstance(query, str):
            raise TypeError("query must be a string")
        if not isinstance(query_type, str):
            raise TypeError("query_type must be a string")
        if not isinstance(retrieved_verses, list):
            raise TypeError("retrieved_verses must be a list")

        # Step 2: Input validation (defensive - CLAUDE.md:139-141)
        if not query or not query.strip():
            raise ValueError("query cannot be empty")

        valid_query_types = ["verse_lookup", "thematic", "philosophical"]
        if query_type not in valid_query_types:
            raise ValueError(f"query_type must be one of {valid_query_types}")

        # Step 3: Edge case handling - no retrieval results
        if not retrieved_verses:
            return SynthesisResult(
                response_text="I couldn't find relevant verses for your query. Please try rephrasing.",
                citations=[],
                confidence=0.0,
                sources_used=0,
                synthesis_strategy=query_type,
            )

        # Step 4: Main logic - build prompt and synthesize
        prompt = self._build_synthesis_prompt(query, query_type, retrieved_verses, conversation_context)

        try:
            response = self.llm.invoke(prompt)
            response_text = response.content
        except Exception as e:
            logger.error(f"LLM synthesis failed: {e}")
            raise RuntimeError(f"Synthesis generation failed: {e}") from e

        # Extract citations and calculate confidence
        citations = self._extract_citations(retrieved_verses)
        confidence = self._calculate_confidence(query_type, retrieved_verses, response_text)

        # Step 5: Return
        return SynthesisResult(
            response_text=response_text,
            citations=citations,
            confidence=confidence,
            sources_used=len(retrieved_verses),
            synthesis_strategy=query_type,
        )

    def _build_synthesis_prompt(
        self,
        query: str,
        query_type: str,
        verses: list[VerseData],
        context: Optional[str],
    ) -> list[SystemMessage | HumanMessage]:
        """Build LLM prompt for synthesis.

        Reference: agent-architecture.md:795-855

        Args:
            query: User query
            query_type: Query type (verse_lookup/thematic/philosophical)
            verses: Retrieved verses
            context: Conversation context

        Returns:
            List of LangChain messages for LLM
        """
        # Select strategy-specific prompt
        if query_type == "verse_lookup":
            strategy_prompt = self.VERSE_LOOKUP_PROMPT
        elif query_type == "thematic":
            strategy_prompt = self.THEMATIC_PROMPT
        else:  # philosophical
            strategy_prompt = self.PHILOSOPHICAL_PROMPT

        # Format sources
        sources_text = self._format_sources(verses)

        # Build user message
        user_content = f"""User Query: {query}

{strategy_prompt}

Retrieved Sources:
{sources_text}
"""

        if context:
            user_content = f"Conversation Context:\n{context}\n\n" + user_content

        return [
            SystemMessage(content=self.SYSTEM_PROMPT_BASE),
            HumanMessage(content=user_content),
        ]

    def _format_sources(self, verses: list[VerseData]) -> str:
        """Format retrieved verses for LLM prompt.

        Args:
            verses: List of VerseData

        Returns:
            Formatted string with all sources
        """
        formatted = []
        for i, verse in enumerate(verses, 1):
            formatted.append(
                f"Source {i}:\n"
                f"Chapter {verse['chapter']}, Verse {verse['verse']}\n"
                f"Author: {verse['author']}\n"
                f"Sanskrit: {verse['sanskrit']}\n"
                f"Transliteration: {verse['transliteration']}\n"
                f"English: {verse['english']}\n"
                f"Hindi: {verse['hindi']}\n"
                f"Type: {verse['type']}\n"
                f"Similarity: {verse['similarity']:.2f}\n"
            )
        return "\n---\n".join(formatted)

    def _extract_citations(self, verses: list[VerseData]) -> list[str]:
        """Extract citation strings from verses.

        Citation Format: "BG X.Y - Author" (agent-architecture.md:1010-1013)

        Args:
            verses: List of VerseData

        Returns:
            List of formatted citations (deduplicated)
        """
        citations = []
        for verse in verses:
            citation = f"BG {verse['chapter']}.{verse['verse']} - {verse['author']}"
            if citation not in citations:  # Deduplicate
                citations.append(citation)
        return citations

    def _calculate_confidence(self, query_type: str, verses: list[VerseData], response: str) -> float:
        """Calculate synthesis confidence score.

        Reference: agent-architecture.md:1260-1295

        Args:
            query_type: Query type
            verses: Retrieved verses
            response: Synthesized response text

        Returns:
            Confidence score (0.0-1.0)
        """
        # Base confidence from average retrieval similarity
        avg_similarity = sum(v["similarity"] for v in verses) / len(verses)

        # Adjust by query type expectations
        if query_type == "verse_lookup" and len(verses) >= 1:
            confidence = avg_similarity * 0.95  # High confidence for exact lookup
        elif query_type == "thematic" and len(verses) >= 3:
            confidence = avg_similarity * 0.85  # Good confidence for thematic
        elif query_type == "philosophical" and len(verses) >= 5:
            confidence = avg_similarity * 0.75  # Moderate for philosophical
        else:
            confidence = avg_similarity * 0.6  # Lower if insufficient sources

        # Adjust by response length (too short = low effort)
        if len(response) < 100:
            confidence *= 0.7

        return min(confidence, 1.0)  # Cap at 1.0
