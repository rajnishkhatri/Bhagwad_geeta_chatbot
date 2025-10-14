"""Chainlit-integrated LangGraph workflow with mock agents for UI testing.

This module wraps the LangGraph workflow with Chainlit @cl.step decorators
to enable real-time visualization of agent execution during development.
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import chainlit as cl
from langchain_core.messages import HumanMessage

from bhagavad_gita_chatbot.agents.state import ChatbotState


# Update throttler to prevent UI flooding
class StateUpdateThrottler:
    """Throttles state updates to prevent flooding the Chainlit UI.

    Limits updates to max 10 per second as per requirements.
    """

    def __init__(self, max_updates_per_second: int = 10) -> None:
        """Initialize throttler.

        Args:
            max_updates_per_second: Maximum state updates per second (default: 10)
        """
        self.min_interval = 1.0 / max_updates_per_second  # 0.1 seconds
        self.last_update_time: float = 0.0

    async def throttle(self) -> None:
        """Throttle state updates by sleeping if needed."""
        current_time = datetime.now().timestamp()
        time_since_last_update = current_time - self.last_update_time

        if time_since_last_update < self.min_interval:
            # Need to wait before next update
            sleep_time = self.min_interval - time_since_last_update
            await asyncio.sleep(sleep_time)

        self.last_update_time = datetime.now().timestamp()


# Global throttler instance (max 10 updates/sec)
_throttler = StateUpdateThrottler(max_updates_per_second=10)


# Progress bar utility functions
def generate_progress_bar(current: int, total: int, width: int = 20) -> str:
    """Generate ASCII progress bar with filled and empty blocks.

    Args:
        current: Current step number (0 to total)
        total: Total number of steps
        width: Width of progress bar in characters (default: 20)

    Returns:
        Formatted progress bar string with percentage
    """
    if total == 0:
        return "░" * width + " 0%"

    filled = int(width * current / total)
    empty = width - filled
    bar = "▓" * filled + "░" * empty
    percentage = int(100 * current / total)
    return f"{bar} {percentage}%"


async def update_progress_message(
    progress_msg: cl.Message,
    current_step: int,
    total_steps: int,
    step_name: str,
    elapsed_time: float,
) -> None:
    """Update progress message with current workflow status.

    Args:
        progress_msg: Chainlit message to update
        current_step: Current step number (1 to total_steps)
        total_steps: Total number of steps in workflow
        step_name: Name of current step
        elapsed_time: Elapsed time in seconds since workflow start
    """
    bar = generate_progress_bar(current_step, total_steps)
    progress_msg.content = f"""⏳ **Processing Query...**

{bar} | Step {current_step}/{total_steps}
**Current**: {step_name}
**Elapsed**: {elapsed_time:.1f}s
"""
    await progress_msg.update()


# Confidence score utility functions
def calculate_average_similarity(verses: list[dict[str, Any]]) -> float:
    """Calculate average similarity score from retrieved verses.

    Args:
        verses: List of verse dictionaries with similarity_score field

    Returns:
        Average similarity score, 0.0 if no verses

    Raises:
        TypeError: If verses is not a list
        ValueError: If verse missing similarity_score
    """
    # Guard clause: Check type
    if not isinstance(verses, list):
        raise TypeError("verses must be a list")

    # Guard clause: Handle empty list
    if len(verses) == 0:
        return 0.0

    # Defensive: Validate all verses have similarity_score
    scores: list[float] = []
    for verse in verses:
        if "similarity_score" not in verse:
            raise ValueError(f"verse missing similarity_score: {verse}")
        scores.append(verse["similarity_score"])

    return sum(scores) / len(scores)


def calculate_total_tokens(token_metrics: dict[str, dict[str, int]]) -> dict[str, int]:
    """Calculate total prompt and completion tokens across all agents.

    Args:
        token_metrics: Dict mapping agent names to token dicts (prompt, completion)

    Returns:
        Dict with total prompt and completion tokens

    Raises:
        TypeError: If token_metrics is not a dict
        ValueError: If token data is malformed
    """
    # Guard clause: Check type
    if not isinstance(token_metrics, dict):
        raise TypeError("token_metrics must be a dict")

    # Initialize totals
    total_prompt = 0
    total_completion = 0

    # Defensive: Sum tokens from each agent
    for agent_name, tokens in token_metrics.items():
        if not isinstance(tokens, dict):
            raise ValueError(f"tokens for {agent_name} must be a dict, got {type(tokens)}")

        if "prompt" not in tokens or "completion" not in tokens:
            raise ValueError(f"tokens for {agent_name} must have 'prompt' and 'completion' keys")

        total_prompt += tokens["prompt"]
        total_completion += tokens["completion"]

    return {"prompt": total_prompt, "completion": total_completion}


def calculate_cache_stats(query_history: list[str], current_query: str) -> dict[str, Any]:
    """Calculate cache statistics based on query history.

    Args:
        query_history: List of previously seen queries
        current_query: Current query being processed

    Returns:
        Dict with cache hit/miss status and hit rate

    Raises:
        TypeError: If query_history is not a list
    """
    # Defensive coding: Type check
    if query_history is None:
        query_history = []
    if not isinstance(query_history, list):
        raise TypeError("query_history must be a list")

    # Check if current query was seen before
    is_hit = current_query in query_history

    # Calculate hit rate (percentage of queries that were hits)
    total_queries = len(query_history) + 1  # Include current query
    hit_count = query_history.count(current_query)
    if is_hit:
        hit_count += 1
    hit_rate = (hit_count / total_queries) * 100 if total_queries > 0 else 0.0

    return {
        "is_cache_hit": is_hit,
        "hit_rate": hit_rate,
        "total_queries": total_queries,
    }


def aggregate_session_metrics(session_data: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate metrics across all queries in session.

    Args:
        session_data: List of state dicts from each query

    Returns:
        Dict with aggregated session metrics

    Raises:
        TypeError: If session_data is not a list
    """
    # Defensive: Type check
    if session_data is None:
        session_data = []
    if not isinstance(session_data, list):
        raise TypeError("session_data must be a list")

    if len(session_data) == 0:
        return {
            "total_queries": 0,
            "avg_response_time": 0.0,
            "avg_confidence": 0.0,
            "total_tokens": 0,
            "cache_hit_rate": 0.0,
            "slow_queries": 0,
        }

    # Calculate aggregates
    total_queries = len(session_data)
    avg_response_time = sum(s.get("total_time", 0) for s in session_data) / total_queries
    avg_confidence = sum(s.get("confidence_score", 0) for s in session_data) / total_queries

    # Count slow queries (>10s)
    slow_queries = sum(1 for s in session_data if s.get("total_time", 0) > 10.0)

    # Sum tokens
    total_tokens = 0
    for state in session_data:
        if "_metrics" in state and "tokens" in state["_metrics"]:
            token_total = calculate_total_tokens(state["_metrics"]["tokens"])
            total_tokens += token_total["prompt"] + token_total["completion"]

    # Calculate cache hit rate
    cache_hits = 0
    cache_total = 0
    for state in session_data:
        if "_metrics" in state and "cache" in state["_metrics"]:
            cache = state["_metrics"]["cache"]
            if cache.get("embedding_cache_status") == "hit":
                cache_hits += 1
            cache_total += 1
            if cache.get("response_cache_status") == "hit":
                cache_hits += 1
            cache_total += 1

    cache_hit_rate = (cache_hits / cache_total * 100) if cache_total > 0 else 0.0

    return {
        "total_queries": total_queries,
        "avg_response_time": avg_response_time,
        "avg_confidence": avg_confidence,
        "total_tokens": total_tokens,
        "cache_hit_rate": cache_hit_rate,
        "slow_queries": slow_queries,
    }


def format_dashboard_message(session_metrics: dict[str, Any], last_query_metrics: dict[str, Any] | None = None) -> str:
    """Format dashboard message with session and last query metrics.

    Args:
        session_metrics: Aggregated session metrics
        last_query_metrics: Metrics from most recent query (optional)

    Returns:
        Formatted Markdown string for dashboard
    """
    lines = ["# 📊 Session Metrics Dashboard\n\n"]

    # Session statistics
    lines.append("## 🔢 Session Statistics\n")
    lines.append(f"- **Total Queries**: {session_metrics['total_queries']}\n")
    lines.append(f"- **Average Response Time**: {session_metrics['avg_response_time']:.2f}s\n")
    lines.append(f"- **Average Confidence**: {session_metrics['avg_confidence']:.0%}\n")
    lines.append(f"- **Total Tokens Used**: {session_metrics['total_tokens']:,}\n")
    lines.append(f"- **Cache Hit Rate**: {session_metrics['cache_hit_rate']:.1f}%\n")

    # Performance alerts
    slow_count = session_metrics.get('slow_queries', 0)
    if slow_count > 0:
        lines.append(f"- ⚠️ **Slow Queries** (>10s): {slow_count}\n")

    # Last query details
    if last_query_metrics:
        lines.append("\n## 🔍 Last Query\n")
        lines.append(f"- **Response Time**: {last_query_metrics.get('total_time', 0):.2f}s\n")
        lines.append(f"- **Tokens**: {last_query_metrics.get('tokens', 0):,}\n")

        cache = last_query_metrics.get("cache", {})
        embedding_status = cache.get("embedding_cache_status", "unknown")
        response_status = cache.get("response_cache_status", "unknown")
        lines.append(f"- **Cache**: Embedding {'✅' if embedding_status == 'hit' else '❌'} | ")
        lines.append(f"Response {'✅' if response_status == 'hit' else '❌'}\n")

    lines.append("\n*Dashboard updates after each query*")

    return "".join(lines)


def check_performance_alert(state: dict[str, Any], threshold: float = 10.0) -> dict[str, Any]:
    """Check if query exceeds performance threshold and identify bottleneck.

    Args:
        state: Workflow state with timing metrics
        threshold: Time threshold in seconds (default: 10.0)

    Returns:
        Alert dictionary with is_slow flag and details

    Raises:
        TypeError: If state is not a dict
        ValueError: If threshold is negative
    """
    # Defensive: Type check
    if not isinstance(state, dict):
        raise TypeError("state must be a dict")
    if threshold < 0:
        raise ValueError("threshold must be non-negative")

    # Get total time
    total_time = state.get("total_time", 0.0)
    is_slow = total_time > threshold

    # Build alert dictionary
    alert = {
        "is_slow": is_slow,
        "threshold": threshold,
        "total_time": total_time,
    }

    if is_slow:
        alert["message"] = f"Query exceeded performance threshold ({total_time:.1f}s > {threshold}s)"

        # Identify slowest agent
        timing = state.get("_metrics", {}).get("timing", {})
        if timing:
            slowest_agent = max(timing.items(), key=lambda x: x[1])
            alert["slowest_agent"] = slowest_agent[0]
            alert["slowest_time"] = slowest_agent[1]
    else:
        alert["message"] = f"Query completed within threshold ({total_time:.1f}s ≤ {threshold}s)"

    return alert


def calculate_source_counts(verses: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate source statistics from retrieved verses.

    Args:
        verses: List of verse dictionaries with chapter, verse, author fields

    Returns:
        Dict with unique_verses, total_chunks, by_author breakdown

    Raises:
        TypeError: If verses is not a list
    """
    # Defensive: Type check
    if not isinstance(verses, list):
        raise TypeError("verses must be a list")

    if len(verses) == 0:
        return {
            "unique_verses": 0,
            "total_chunks": 0,
            "by_author": {},
            "total_authors": 0,
        }

    # Count unique verses by (chapter, verse) tuple
    unique_verses: set[tuple[int, int]] = set()
    author_counts: dict[str, int] = {}

    for verse in verses:
        chapter = verse.get("chapter")
        verse_num = verse.get("verse")
        if chapter is not None and verse_num is not None:
            unique_verses.add((chapter, verse_num))

        author = verse.get("commentary_author")
        if author:
            author_counts[author] = author_counts.get(author, 0) + 1

    return {
        "unique_verses": len(unique_verses),
        "total_chunks": len(verses),
        "by_author": author_counts,
        "total_authors": len(author_counts),
    }


def extract_similarity_scores(verses: list[dict[str, Any]]) -> list[float]:
    """Extract similarity scores from verse list.

    Args:
        verses: List of verses with similarity_score field

    Returns:
        List of similarity scores

    Raises:
        TypeError: If verses is not a list
        ValueError: If verse missing similarity_score
    """
    if not isinstance(verses, list):
        raise TypeError("verses must be a list")

    scores: list[float] = []
    for verse in verses:
        if "similarity_score" not in verse:
            raise ValueError(f"verse missing similarity_score: {verse}")
        scores.append(verse["similarity_score"])

    return scores


def calculate_similarity_stats(verses: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate statistics on similarity scores.

    Args:
        verses: List of verses with similarity_score field

    Returns:
        Dict with avg, min, max, high_confidence_count

    Raises:
        TypeError: If verses is not a list
    """
    if not isinstance(verses, list):
        raise TypeError("verses must be a list")

    if len(verses) == 0:
        return {
            "avg": 0.0,
            "min": 0.0,
            "max": 0.0,
            "high_confidence_count": 0,
        }

    scores = extract_similarity_scores(verses)
    high_confidence = sum(1 for s in scores if s >= 0.85)

    return {
        "avg": sum(scores) / len(scores),
        "min": min(scores),
        "max": max(scores),
        "high_confidence_count": high_confidence,
    }


def format_similarity_score(score: float) -> str:
    """Format similarity score with confidence indicator.

    Args:
        score: Similarity score (0.0-1.0)

    Returns:
        Formatted string with emoji indicator

    Raises:
        TypeError: If score is not a number
        ValueError: If score not in [0, 1]
    """
    if not isinstance(score, (int, float)):
        raise TypeError("score must be a number")
    if score < 0 or score > 1:
        raise ValueError("score must be between 0 and 1")

    percentage = int(score * 100)

    # Confidence indicators
    if score >= 0.85:
        indicator = "🟢"  # High confidence
    elif score >= 0.70:
        indicator = "🟡"  # Medium confidence
    else:
        indicator = "🔴"  # Low confidence

    return f"{indicator} {percentage}%"


def export_session_metrics(session_data: list[dict[str, Any]], output_dir: str = "outputs") -> Path:
    """Export session metrics to JSON file.

    Args:
        session_data: List of query states from session
        output_dir: Output directory path (default: "outputs")

    Returns:
        Path to exported JSON file

    Raises:
        TypeError: If session_data is not a list
        OSError: If output directory cannot be created
    """
    # Defensive: Type check
    if not isinstance(session_data, list):
        raise TypeError("session_data must be a list")

    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
    filename = f"session_metrics_{timestamp}.json"
    filepath = output_path / filename

    # Aggregate session summary
    summary = aggregate_session_metrics(session_data)

    # Build export structure
    export_data = {
        "exported_at": datetime.now().isoformat(),
        "session_id": "unknown",  # Would come from Chainlit session
        "summary": summary,
        "queries": [],
    }

    # Add each query with full metrics
    for state in session_data:
        query_export = {
            "query": state.get("query", ""),
            "query_type": state.get("query_type", ""),
            "total_time": state.get("total_time", 0),
            "confidence_score": state.get("confidence_score", 0),
            "verse_count": state.get("verse_count", 0),
            "metrics": state.get("_metrics", {}),
        }
        export_data["queries"].append(query_export)

    # Write to file
    with open(filepath, "w") as f:
        json.dump(export_data, f, indent=2)

    return filepath


# Mock agent implementations for UI testing
class MockClassifierAgent:
    """Mock classifier agent for testing Chainlit UI visualization."""

    async def classify(self, query: str) -> dict[str, Any]:
        """Classify query and return mock results.

        Args:
            query: User query text

        Returns:
            Classification results with type, confidence, and reasoning
        """
        # Simulate processing time
        await asyncio.sleep(0.5)

        # Simple keyword-based mock classification
        query_lower = query.lower()

        if any(word in query_lower for word in ["verse", "shloka", "chapter"]):
            query_type = "verse_lookup"
            confidence = 0.95
            reasoning = "Query contains verse/chapter references (keywords: verse, shloka, chapter)"
        elif any(word in query_lower for word in ["yoga", "karma", "dharma", "bhakti"]):
            query_type = "thematic"
            confidence = 0.85
            reasoning = "Query asks about thematic concepts (keywords: yoga, karma, dharma, bhakti)"
        else:
            query_type = "philosophical"
            confidence = 0.75
            reasoning = "General philosophical question about life, purpose, or spiritual teachings"

        return {
            "query_type": query_type,
            "confidence": confidence,
            "reasoning": reasoning,
            "tokens": {"prompt": 85, "completion": 45},  # Mock realistic token usage for classification
        }


class MockRetrievalAgent:
    """Mock retrieval agent for testing Chainlit UI visualization."""

    async def retrieve(self, query: str, query_type: str, query_history: list[str] | None = None) -> dict[str, Any]:
        """Retrieve relevant verses and return mock results.

        Args:
            query: User query text
            query_type: Classification type from classifier
            query_history: List of previously seen queries for cache simulation

        Returns:
            Retrieved verses with metadata
        """
        # Simulate processing time
        await asyncio.sleep(0.8)

        # Mock verses based on query type
        if query_type == "verse_lookup":
            verses = [
                {
                    "chapter": 2,
                    "verse": 47,
                    "text": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।",
                    "translation": "You have a right to perform your prescribed duty, but you are not entitled to the fruits of action.",
                    "commentary_author": "Shankaracharya",
                    "similarity_score": 0.92,
                },
                {
                    "chapter": 3,
                    "verse": 19,
                    "text": "तस्मादसक्तः सततं कार्यं कर्म समाचर।",
                    "translation": "Therefore, without being attached to the fruits of activities, one should act as a matter of duty.",
                    "commentary_author": "Madhvacharya",
                    "similarity_score": 0.88,
                },
            ]
        elif query_type == "thematic":
            verses = [
                {
                    "chapter": 6,
                    "verse": 5,
                    "text": "उद्धरेदात्मनात्मानं नात्मानमवसादयेत्।",
                    "translation": "One must deliver himself with the help of his mind, and not degrade himself.",
                    "commentary_author": "Ramanuja",
                    "similarity_score": 0.85,
                },
                {
                    "chapter": 18,
                    "verse": 66,
                    "text": "सर्वधर्मान्परित्यज्य मामेकं शरणं व्रज।",
                    "translation": "Abandon all varieties of religion and just surrender unto Me.",
                    "commentary_author": "Vallabhacharya",
                    "similarity_score": 0.83,
                },
            ]
        else:
            verses = [
                {
                    "chapter": 2,
                    "verse": 14,
                    "text": "मात्रास्पर्शास्तु कौन्तेय शीतोष्णसुखदुःखदाः।",
                    "translation": "The contact between the senses and sense objects gives rise to sensations of cold and heat, pleasure and pain.",
                    "commentary_author": "Shankaracharya",
                    "similarity_score": 0.78,
                },
            ]

        # Simulate embedding cache
        if query_history is None:
            query_history = []

        if query in query_history:
            cache_status = "hit"  # Embeddings cached
        else:
            cache_status = "miss"  # Generate fresh embeddings

        return {
            "verses": verses,
            "verse_count": len(verses),
            "retrieval_time": 0.8,
            "cache_status": cache_status,
        }


class MockSynthesisAgent:
    """Mock synthesis agent for testing Chainlit UI visualization."""

    async def synthesize(
        self, query: str, verses: list[dict[str, Any]], query_type: str, query_history: list[str] | None = None
    ) -> dict[str, Any]:
        """Synthesize response from retrieved verses.

        Args:
            query: User query text
            verses: Retrieved verses with metadata
            query_type: Classification type
            query_history: List of previously seen queries for cache simulation

        Returns:
            Synthesized response with citations
        """
        # Simulate processing time
        await asyncio.sleep(1.0)

        # Build response based on verses
        if not verses:
            response = "I apologize, but I couldn't find relevant verses for your query. Please try rephrasing or asking about a specific concept from the Bhagavad Gita."
            citations = []
            confidence = 0.60  # Low confidence when no verses found
        else:
            # Build structured response
            intro = "Based on the Bhagavad Gita's teachings:\n\n"

            verse_texts = []
            citations = []
            for _i, verse in enumerate(verses, 1):
                verse_ref = f"{verse['chapter']}.{verse['verse']}"
                citations.append(verse_ref)

                verse_texts.append(
                    f"**Verse {verse_ref}**: {verse['translation']}\n"
                    f"*Commentary by {verse['commentary_author']}*\n"
                    f"(Similarity: {verse['similarity_score']:.0%})\n"
                )

            response = intro + "\n".join(verse_texts)

            # Add synthesis summary
            response += "\n\n**Summary**: "
            if query_type == "verse_lookup":
                response += "These verses directly address your query about specific teachings in the Gita."
            elif query_type == "thematic":
                response += "These verses explore the thematic concept you asked about across different chapters."
            else:
                response += "These verses provide philosophical guidance relevant to your question."

            confidence = 0.92  # High confidence when verses found

        # Simulate response cache
        if query_history is None:
            query_history = []

        if query in query_history:
            cache_status = "hit"  # Response cached
        else:
            cache_status = "miss"  # Synthesize fresh response

        return {
            "response": response,
            "citations": citations,
            "synthesis_time": 1.0,
            "confidence": confidence,
            "tokens": {"prompt": 450, "completion": 380},  # Higher token usage for response generation
            "cache_status": cache_status,
        }

    async def synthesize_streaming(
        self, query: str, verses: list[dict[str, Any]], query_type: str
    ):
        """Synthesize response with token-by-token streaming.

        Args:
            query: User query text
            verses: Retrieved verses with metadata
            query_type: Classification type

        Yields:
            Individual tokens to stream
        """
        if not verses:
            tokens = [
                "I ",
                "apologize, ",
                "but ",
                "I ",
                "couldn't ",
                "find ",
                "relevant ",
                "verses ",
                "for ",
                "your ",
                "query. ",
                "Please ",
                "try ",
                "rephrasing.",
            ]
            for token in tokens:
                yield token
                await asyncio.sleep(0.05)  # Simulate token generation delay
            return

        # Stream response token by token
        intro_tokens = ["Based ", "on ", "the ", "Bhagavad ", "Gita's ", "teachings:\n\n"]
        for token in intro_tokens:
            yield token
            await asyncio.sleep(0.05)

        # Stream verse information
        for verse in verses:
            verse_ref = f"{verse['chapter']}.{verse['verse']}"

            verse_tokens = [
                "**Verse ",
                f"{verse_ref}**: ",
                f"{verse['translation']}\n",
                f"*Commentary by {verse['commentary_author']}*\n",
                f"(Similarity: {verse['similarity_score']:.0%})\n\n",
            ]
            for token in verse_tokens:
                yield token
                await asyncio.sleep(0.05)

        # Stream summary
        summary_parts = ["\n**Summary**: "]
        if query_type == "verse_lookup":
            summary_parts.extend(
                ["These ", "verses ", "directly ", "address ", "your ", "query."]
            )
        elif query_type == "thematic":
            summary_parts.extend(
                ["These ", "verses ", "explore ", "the ", "thematic ", "concept."]
            )
        else:
            summary_parts.extend(["These ", "verses ", "provide ", "philosophical ", "guidance."])

        for token in summary_parts:
            yield token
            await asyncio.sleep(0.05)


class MockValidatorAgent:
    """Mock validator agent for testing Chainlit UI visualization."""

    async def validate(self, response: str, verses: list[dict[str, Any]]) -> dict[str, Any]:
        """Validate response for faithfulness and hallucination detection.

        Args:
            response: Synthesized response text
            verses: Source verses used in synthesis

        Returns:
            Validation results with scores and flags
        """
        # Simulate processing time
        await asyncio.sleep(0.6)

        # Simple mock validation logic
        has_citations = bool(verses)

        # Mock faithfulness score based on presence of citations
        if has_citations:
            faithfulness_score = 0.95
            hallucination_detected = False
            validation_passed = True
            issues = []
        else:
            faithfulness_score = 0.60
            hallucination_detected = False
            validation_passed = True
            issues = ["No citations available - could not verify against source"]

        return {
            "faithfulness_score": faithfulness_score,
            "hallucination_detected": hallucination_detected,
            "validation_passed": validation_passed,
            "issues": issues,
            "validation_time": 0.6,
            "tokens": {"prompt": 320, "completion": 55},  # Moderate token usage for validation
        }


# Chainlit-integrated workflow functions
async def run_mock_workflow(query: str) -> ChatbotState:
    """Run mock LangGraph workflow with Chainlit step visualization.

    Args:
        query: User query text

    Returns:
        Final state after workflow completion
    """
    start_time = datetime.now()

    # Get Chainlit session context and pass through state
    session_id = cl.user_session.get("id", "unknown")
    user_env = cl.user_session.get("env", {})

    # Initialize state with Chainlit session context and metrics tracking
    state: ChatbotState = {
        "messages": [HumanMessage(content=query)],
        "query": query,
        "language": "en",
        # Store Chainlit session info for agent access
        "_chainlit_session_id": session_id,
        "_chainlit_user_env": user_env,
        # Initialize metrics tracking
        "_metrics": {
            "timing": {},
            "tokens": {},
            "cache": {},
            "sources": {},
        },
    }

    # Create progress message
    progress_msg = await cl.Message(content="⏳ **Initializing workflow...**").send()

    # Step 1: Classification
    async with cl.Step(name="🔍 Query Classifier", type="tool") as step:
        await _throttler.throttle()  # Throttle state updates
        step_start = datetime.now()

        step.input = query

        classifier = MockClassifierAgent()
        result = await classifier.classify(query)

        state["query_type"] = result["query_type"]
        state["classification_confidence"] = result["confidence"]
        state["classification_reasoning"] = result["reasoning"]

        # Track tokens
        state["_metrics"]["tokens"]["classifier"] = result.get("tokens", {})

        # Track timing
        step_end = datetime.now()
        state["_metrics"]["timing"]["classifier"] = (step_end - step_start).total_seconds()

        step.output = f"""**Query Type**: {result['query_type']}
**Confidence**: {result['confidence']:.0%}
**Reasoning**: {result['reasoning']}"""

        # Update progress (1/5 complete)
        await update_progress_message(
            progress_msg, 1, 5, "Classifier", (datetime.now() - start_time).total_seconds()
        )

    # Step 2: Routing Decision (with custom routing diagram)
    async with cl.Step(name="🔀 Router", type="tool") as step:
        await _throttler.throttle()  # Throttle state updates
        step_start = datetime.now()

        await asyncio.sleep(0.2)

        routing_decision = f"Route to Retrieval Agent (query type: {state['query_type']})"

        # Create custom routing diagram as text element
        routing_diagram = f"""
```mermaid
graph LR
    A[Classifier] -->|{state['query_type']}| B[Router]
    B --> C[Retrieval Agent]
    C --> D[Synthesis Agent]
    D --> E[Validator]
    E --> F[Response]
    style B fill:#ffd700
    style C fill:#90EE90
```
        """

        # Track timing
        step_end = datetime.now()
        state["_metrics"]["timing"]["router"] = (step_end - step_start).total_seconds()

        # Display routing decision and diagram
        step.output = f"""**Decision**: {routing_decision}

**Workflow Path**:
{routing_diagram}"""

        # Update progress (2/5 complete)
        await update_progress_message(
            progress_msg, 2, 5, "Router", (datetime.now() - start_time).total_seconds()
        )

    # Step 3: Retrieval (with nested steps)
    async with cl.Step(name="📚 Retrieval Agent", type="retrieval") as step:
        await _throttler.throttle()  # Throttle state updates
        step_start = datetime.now()

        step.input = {"query": query, "query_type": state["query_type"]}

        # Nested step: Generate query embedding
        async with cl.Step(name="Generate Query Embedding", type="embedding", parent_id=step.id) as substep:
            await _throttler.throttle()  # Throttle nested step updates
            await asyncio.sleep(0.3)
            substep.output = "✓ Query embedded using multilingual-e5-large (dimension: 1024)"

        # Nested step: Vector similarity search
        async with cl.Step(name="Vector Similarity Search", type="retrieval", parent_id=step.id) as substep:
            await _throttler.throttle()  # Throttle nested step updates
            await asyncio.sleep(0.5)
            substep.output = f"✓ Searched vector database (query_type: {state['query_type']})"

        # Get query history for cache simulation
        query_history = cl.user_session.get("query_history", [])

        retrieval = MockRetrievalAgent()
        result = await retrieval.retrieve(query, state["query_type"], query_history)

        state["retrieved_verses"] = result["verses"]
        state["verse_count"] = result["verse_count"]

        # Track cache status
        state["_metrics"]["cache"]["embedding_cache_status"] = result.get("cache_status", "miss")

        # Track timing
        step_end = datetime.now()
        state["_metrics"]["timing"]["retrieval"] = (step_end - step_start).total_seconds()

        verse_list = "\n".join(
            [f"- Verse {v['chapter']}.{v['verse']} ({v['similarity_score']:.0%})" for v in result["verses"]]
        )
        step.output = f"""**Retrieved Verses**: {result['verse_count']}
**Retrieval Time**: {result['retrieval_time']:.2f}s

{verse_list}"""

        # Update progress (3/5 complete)
        await update_progress_message(
            progress_msg, 3, 5, "Retrieval", (datetime.now() - start_time).total_seconds()
        )

    # Step 4: Synthesis (with nested steps)
    async with cl.Step(name="✨ Synthesis Agent", type="llm") as step:
        await _throttler.throttle()  # Throttle state updates
        step_start = datetime.now()

        step.input = {"query": query, "verses": state["verse_count"]}

        # Nested step: Analyze verse context
        async with cl.Step(name="Analyze Verse Context", type="tool", parent_id=step.id) as substep:
            await _throttler.throttle()  # Throttle nested step updates
            await asyncio.sleep(0.4)
            substep.output = f"✓ Analyzed {state['verse_count']} verses for contextual relevance"

        # Nested step: Generate response with LLM
        async with cl.Step(name="Generate Response (LLM)", type="llm", parent_id=step.id) as substep:
            await _throttler.throttle()  # Throttle nested step updates
            await asyncio.sleep(0.6)
            substep.output = "✓ Generated response using GPT-4 (mock)"

        synthesis = MockSynthesisAgent()
        result = await synthesis.synthesize(query, state["retrieved_verses"], state["query_type"], query_history)

        state["response_text"] = result["response"]
        state["citations"] = result["citations"]
        state["synthesis_confidence"] = result["confidence"]

        # Calculate retrieval confidence from retrieved verses
        state["retrieval_confidence"] = calculate_average_similarity(state.get("retrieved_verses", []))

        # Track cache status
        state["_metrics"]["cache"]["response_cache_status"] = result.get("cache_status", "miss")

        # Add current query to history (after processing)
        if query not in query_history:
            query_history.append(query)
            cl.user_session.set("query_history", query_history)

        # Track tokens
        state["_metrics"]["tokens"]["synthesis"] = result.get("tokens", {})

        # Track timing
        step_end = datetime.now()
        state["_metrics"]["timing"]["synthesis"] = (step_end - step_start).total_seconds()

        step.output = f"""**Synthesis Time**: {result['synthesis_time']:.2f}s
**Citations**: {len(result['citations'])}

{result['response'][:200]}..."""

        # Update progress (4/5 complete)
        await update_progress_message(
            progress_msg, 4, 5, "Synthesis", (datetime.now() - start_time).total_seconds()
        )

    # Step 5: Validation
    async with cl.Step(name="✅ Validator Agent", type="tool") as step:
        await _throttler.throttle()  # Throttle state updates
        step_start = datetime.now()

        step.input = {"response_length": len(state["response_text"]), "verses": state["verse_count"]}

        validator = MockValidatorAgent()
        result = await validator.validate(state["response_text"], state["retrieved_verses"])

        state["hallucination_detected"] = result["hallucination_detected"]
        state["confidence_score"] = result["faithfulness_score"]
        state["validation_passed"] = result["validation_passed"]

        # Track tokens
        state["_metrics"]["tokens"]["validator"] = result.get("tokens", {})

        # Track timing
        step_end = datetime.now()
        state["_metrics"]["timing"]["validator"] = (step_end - step_start).total_seconds()

        issues_text = "\n".join([f"- {issue}" for issue in result["issues"]]) if result["issues"] else "None"

        step.output = f"""**Faithfulness Score**: {result['faithfulness_score']:.0%}
**Hallucination Detected**: {result['hallucination_detected']}
**Validation Passed**: ✅ {result['validation_passed']}
**Issues**: {issues_text}"""

        # Update progress (5/5 complete)
        await update_progress_message(
            progress_msg, 5, 5, "Validator", (datetime.now() - start_time).total_seconds()
        )

    # Calculate total time
    end_time = datetime.now()
    total_time = (end_time - start_time).total_seconds()

    # Add metrics to state (for display)
    state["total_time"] = total_time

    # Check for performance alerts
    alert = check_performance_alert(state)
    if alert["is_slow"]:
        # Display warning message for slow queries
        alert_msg_content = f"""⚠️ **Performance Alert**

{alert['message']}

**Slowest Agent**: {alert.get('slowest_agent', 'N/A')} ({alert.get('slowest_time', 0):.2f}s)

Consider optimizing the bottleneck or checking for issues."""
        await cl.Message(content=alert_msg_content).send()

    # Remove progress message now that workflow is complete
    await progress_msg.remove()

    return state


async def run_real_workflow(query: str) -> ChatbotState:
    """Run real LangGraph workflow with Chainlit step visualization.

    Args:
        query: User's query string

    Returns:
        ChatbotState with workflow results and metrics

    Raises:
        RuntimeError: If workflow execution fails
    """
    from bhagavad_gita_chatbot.agents.graph import graph

    start_time = datetime.now()

    # Initialize state
    state: ChatbotState = {
        "query": query,
        "language": "en",
        "_metrics": {
            "timing": {},
            "tokens": {},
            "cache": {},
        },
    }

    # Create progress message
    progress_msg = await cl.Message(content="⏳ **Initializing workflow...**").send()

    try:
        # Execute graph with streaming
        node_start_times = {}
        async for event in graph.astream({"query": query, "language": "en"}):
            # Event format: {"node_name": {output_dict}}
            for node_name, output in event.items():
                if not isinstance(output, dict):
                    continue

                # Track node start time
                if node_name not in node_start_times:
                    node_start_times[node_name] = datetime.now()

                # Update state with node output
                state.update(output)

                # Create Chainlit step for node
                async with cl.Step(name=f"🔵 {node_name}", type="tool") as step:
                    await _throttler.throttle()

                    step.input = {"query": query}

                    # Format output for display
                    output_text = json.dumps(output, indent=2, default=str)
                    elapsed = (datetime.now() - node_start_times[node_name]).total_seconds()

                    step.output = f"""```json\n{output_text}\n```\n\n⏱️ Elapsed: {elapsed:.2f}s"""

                    # Track timing
                    state["_metrics"]["timing"][node_name] = elapsed

        # Calculate total time
        end_time = datetime.now()
        total_time = (end_time - start_time).total_seconds()
        state["total_time"] = total_time

        # Update progress message
        progress_msg.content = f"✅ **Workflow completed in {total_time:.2f}s**"
        await progress_msg.update()

    except Exception as e:
        # Error handling
        error_msg = f"❌ **Workflow Error**: {str(e)}"
        progress_msg.content = error_msg
        await progress_msg.update()
        raise RuntimeError(f"Real workflow execution failed: {e}") from e
    finally:
        # Remove progress message
        await progress_msg.remove()

    return state
