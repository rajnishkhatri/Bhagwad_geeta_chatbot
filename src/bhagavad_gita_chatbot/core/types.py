"""Shared type definitions for Bhagavad Gita Chatbot.

FROZEN SCHEMA PROTOCOL
======================
After Day 0 completion, this schema is FROZEN and cannot be modified without
explicit team agreement between both subagents (Chainlit UI + Data Pipeline).

Both subagents must:
1. Import and use these types (READ ONLY)
2. NOT modify field names, types, or structure
3. Escalate any schema change requests immediately
4. Pause parallel execution if schema modification is required

Any schema change requires coordination meeting and both subagents' approval.

Related Tasks:
- Task 0003: Common Schema Definition (Day 0)
- Task 0004: Phase 1 Chainlit UI (Subagent 1)
- Task 0005: Phase 2 Data Pipeline (Subagent 2)
"""

from typing import Any, Literal, TypedDict


class VerseData(TypedDict):
    """Single verse or commentary chunk retrieved from vector database.

    Used by:
    - Retrieval Agent: Returns list[VerseData] from vector search
    - Chainlit UI: Displays verse information to user
    - Vector DB: Standard output format for search results
    - Data Pipeline: Must conform output to this structure

    Field Descriptions:
        chapter: Chapter number (1-18) from Bhagavad Gita
        verse: Verse number (1-78, varies by chapter)
        sanskrit: Original Sanskrit text in Devanagari script
        transliteration: IAST romanization of Sanskrit
        english: English translation
        hindi: Hindi translation
        similarity: Cosine similarity score from vector search (0.0-1.0)
        author: Commentary author name or "Original Verse" for base text
        type: Content type - "verse" for original text, "commentary" for interpretations
        metadata: Additional metadata (keywords, source collection name, etc.)

    Example:
        {
            "chapter": 2,
            "verse": 47,
            "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
            "transliteration": "karmaṇy-evādhikāras-te mā phaleṣu kadācana",
            "english": "Your right is to work only, but never to its fruits.",
            "hindi": "तुम्हारा अधिकार केवल कर्म में है, फल में नहीं।",
            "similarity": 0.92,
            "author": "Shankaracharya",
            "type": "commentary",
            "metadata": {"keywords": ["karma", "duty"], "source": "commentaries"}
        }
    """

    chapter: int
    verse: int
    sanskrit: str
    transliteration: str
    english: str
    hindi: str
    similarity: float
    author: str
    type: Literal["verse", "commentary"]
    metadata: dict[str, Any]


class ClassificationResult(TypedDict):
    """Query classification output from Classifier Agent.

    Used by:
    - Classifier Agent: Returns classification decision
    - Router: Routes workflow based on query_type
    - Chainlit UI: Displays classification reasoning to user
    - Evaluation: Tracks classification accuracy

    Field Descriptions:
        query_type: Type of query detected
            - "verse_lookup": Specific verse reference (e.g., "BG 2.47", "Chapter 3 Verse 5")
            - "thematic": Theme-based query (e.g., "What is karma yoga?")
            - "philosophical": Complex philosophical question (e.g., "What is the nature of self?")
        confidence: Confidence score of classification (0.0-1.0)
        reasoning: Human-readable explanation of classification decision

    Example:
        {
            "query_type": "verse_lookup",
            "confidence": 0.95,
            "reasoning": "Query contains explicit chapter/verse reference: 'BG 2.47'"
        }
    """

    query_type: Literal["verse_lookup", "thematic", "philosophical"]
    confidence: float
    reasoning: str


class AgentMetrics(TypedDict):
    """Performance metrics for agent execution and monitoring.

    Used by:
    - All agents: Return timing and resource usage metrics
    - Chainlit UI: Display performance dashboard to user
    - Evaluation: Track performance over time and identify bottlenecks
    - Monitoring: Alert on slow queries or high token usage

    Field Descriptions:
        timing: Agent execution times in seconds
            Keys: "classifier", "retrieval", "synthesis", "validator", "total"
        tokens: Token usage per agent (LLM calls only)
            Keys: "classifier", "synthesis", "validator", "total"
            Note: Retrieval agent uses no LLM tokens
        cache: Cache hit/miss status per agent
            Keys: Agent names with "_cache" suffix
            Values: "hit" or "miss"
        confidence: Confidence scores per agent (0.0-1.0)
            Keys: "retrieval", "synthesis", "validator"

    Example:
        {
            "timing": {
                "classifier": 0.3,
                "retrieval": 0.5,
                "synthesis": 2.1,
                "validator": 0.4,
                "total": 3.3
            },
            "tokens": {
                "classifier": 150,
                "synthesis": 800,
                "validator": 200,
                "total": 1150
            },
            "cache": {
                "retrieval_cache": "hit",
                "synthesis_cache": "miss"
            },
            "confidence": {
                "retrieval": 0.92,
                "synthesis": 0.88,
                "validator": 0.95
            }
        }
    """

    timing: dict[str, float]
    tokens: dict[str, int]
    cache: dict[str, Literal["hit", "miss"]]
    confidence: dict[str, float]


class WorkflowState(TypedDict):
    """Complete workflow state passed between agents in LangGraph.

    Used by:
    - LangGraph: Manages workflow state transitions
    - All agents: Read input state and write output state
    - Chainlit UI: Displays complete workflow state to user
    - Evaluation: Captures end-to-end workflow data

    Field Descriptions:
        query: Original user query (untranslated, as entered)
        language: Query/response language
            - "en": English
            - "hi": Hindi
        classification: Classification results from Classifier Agent
        retrieved_verses: List of retrieved verses/commentaries from Retrieval Agent
        final_response: Synthesized response to user from Synthesis Agent
        total_time: Total workflow execution time in seconds
        _metrics: Internal performance metrics (prefix _ indicates internal use only)

    Note:
        The _metrics field is for internal monitoring and is not displayed to users.
        All other fields may be shown in UI or returned via API.

    Example:
        {
            "query": "What is karma yoga?",
            "language": "en",
            "classification": {
                "query_type": "thematic",
                "confidence": 0.89,
                "reasoning": "Query asks about a major Gita theme"
            },
            "retrieved_verses": [
                {
                    "chapter": 3,
                    "verse": 3,
                    "sanskrit": "...",
                    "transliteration": "...",
                    "english": "...",
                    "hindi": "...",
                    "similarity": 0.92,
                    "author": "Original Verse",
                    "type": "verse",
                    "metadata": {"keywords": ["karma", "yoga"]}
                }
            ],
            "final_response": "Karma yoga is the path of selfless action...",
            "total_time": 3.3,
            "_metrics": {
                "timing": {"classifier": 0.3, "retrieval": 0.5, "synthesis": 2.1, "validator": 0.4, "total": 3.3},
                "tokens": {"classifier": 150, "synthesis": 800, "validator": 200, "total": 1150},
                "cache": {"retrieval_cache": "hit", "synthesis_cache": "miss"},
                "confidence": {"retrieval": 0.92, "synthesis": 0.88, "validator": 0.95}
            }
        }
    """

    query: str
    language: Literal["en", "hi"]
    classification: ClassificationResult
    retrieved_verses: list[VerseData]
    final_response: str
    total_time: float
    _metrics: AgentMetrics


# Export all types for easy import
__all__ = [
    "VerseData",
    "ClassificationResult",
    "AgentMetrics",
    "WorkflowState",
]
