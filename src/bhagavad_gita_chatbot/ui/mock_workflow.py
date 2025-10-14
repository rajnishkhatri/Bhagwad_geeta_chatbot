"""Mock workflow module for Chainlit UI testing with frozen schema types.

This module provides mock implementations of the multi-agent workflow
using ONLY the frozen schema types from core/types.py. It is intended
for UI testing and development, not production use.

Schema Contract:
- ALL types imported from bhagavad_gita_chatbot.core.types (READ ONLY)
- NO modifications to schema allowed without coordination
- ALL mock data MUST conform exactly to frozen schema definitions
"""

import asyncio
import random
import time
from typing import Any

import chainlit as cl

from bhagavad_gita_chatbot.core.types import (
    AgentMetrics,
    ClassificationResult,
    VerseData,
    WorkflowState,
)

# Mock verse database for testing
MOCK_VERSES: list[VerseData] = [
    {
        "chapter": 2,
        "verse": 47,
        "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन। मा कर्मफलहेतुर्भूर्मा ते सङ्गोऽस्त्वकर्मणि॥",
        "transliteration": "karmaṇy-evādhikāras-te mā phaleṣu kadācana | mā karma-phala-hetur bhūr mā te saṅgo 'stvakarmaṇi ||",
        "english": "You have a right to perform your prescribed duties, but you are not entitled to the fruits of your actions. Never consider yourself to be the cause of the results of your activities, nor be attached to inaction.",
        "hindi": "तुम्हारा अधिकार केवल कर्म में है, फल में नहीं। कर्म के फल का कारण मत बनो और न ही कर्म न करने में आसक्ति रखो॥",
        "similarity": 0.95,
        "author": "Original Verse",
        "type": "verse",
        "metadata": {"keywords": ["karma", "duty", "action", "detachment"], "source": "verses"},
    },
    {
        "chapter": 3,
        "verse": 19,
        "sanskrit": "तस्मादसक्तः सततं कार्यं कर्म समाचर। असक्तो ह्याचरन्कर्म परमाप्नोति पूरुषः॥",
        "transliteration": "tasmād asaktaḥ satataṁ kāryaṁ karma samācara | asakto hy ācharan karma param āpnoti pūruṣaḥ ||",
        "english": "Therefore, without attachment, always perform the work that has to be done, for by working without attachment, one attains the Supreme.",
        "hindi": "इसलिए आसक्ति रहित होकर सदा करने योग्य कर्म करते रहो, क्योंकि आसक्ति से रहित हुआ कर्म करता हुआ मनुष्य परमात्मा को प्राप्त हो जाता है॥",
        "similarity": 0.92,
        "author": "Original Verse",
        "type": "verse",
        "metadata": {"keywords": ["karma", "detachment", "supreme"], "source": "verses"},
    },
    {
        "chapter": 6,
        "verse": 5,
        "sanskrit": "उद्धरेदात्मनात्मानं नात्मानमवसादयेत्। आत्मैव ह्यात्मनो बन्धुरात्मैव रिपुरात्मनः॥",
        "transliteration": "uddhared ātmanātmānaṁ nātmānam avasādayet | ātmaiva hy ātmano bandhur ātmaiva ripur ātmanaḥ ||",
        "english": "One must elevate, not degrade, oneself by one's own mind. The mind alone is one's friend as well as one's enemy.",
        "hindi": "अपने द्वारा अपना उद्धार करे और अपना पतन न करे, क्योंकि आप ही अपना मित्र है और आप ही अपना शत्रु है॥",
        "similarity": 0.88,
        "author": "Original Verse",
        "type": "verse",
        "metadata": {"keywords": ["self", "mind", "elevation"], "source": "verses"},
    },
    {
        "chapter": 2,
        "verse": 14,
        "sanskrit": "मात्रास्पर्शास्तु कौन्तेय शीतोष्णसुखदुःखदाः। आगमापायिनोऽनित्यास्तांस्तितिक्षस्व भारत॥",
        "transliteration": "mātrā-sparśās tu kaunteya śītoṣṇa-sukha-duḥkha-dāḥ | āgamāpāyino 'nityās tāṁs titikṣasva bhārata ||",
        "english": "O son of Kunti, the contact between the senses and sense objects gives rise to fleeting perceptions of happiness and distress. These are non-permanent, and come and go like the winter and summer seasons. O descendent of Bharat, one must learn to tolerate them without being disturbed.",
        "hindi": "हे कुन्तीपुत्र! सर्दी-गर्मी और सुख-दुःख देने वाले इन्द्रिय और विषयों के संयोग तो उत्पत्ति-विनाशशील और अनित्य हैं, इसलिए हे भारत! उनको तू सहन कर॥",
        "similarity": 0.85,
        "author": "Original Verse",
        "type": "verse",
        "metadata": {"keywords": ["senses", "tolerance", "impermanence"], "source": "verses"},
    },
    {
        "chapter": 18,
        "verse": 66,
        "sanskrit": "सर्वधर्मान्परित्यज्य मामेकं शरणं व्रज। अहं त्वां सर्वपापेभ्यो मोक्षयिष्यामि मा शुचः॥",
        "transliteration": "sarva-dharmān parityajya mām ekaṁ śaraṇaṁ vraja | ahaṁ tvāṁ sarva-pāpebhyo mokṣayiṣyāmi mā śucaḥ ||",
        "english": "Abandon all varieties of dharmas and simply surrender unto Me alone. I shall liberate you from all sinful reactions; do not fear.",
        "hindi": "सम्पूर्ण धर्मों को अर्थात सम्पूर्ण कर्तव्य कर्मों को मुझमें त्यागकर तू केवल एक मुझ सर्वशक्तिमान, सर्वाधार परमेश्वर की ही शरण में आ जा। मैं तुझे सम्पूर्ण पापों से मुक्त कर दूँगा, तू शोक मत कर॥",
        "similarity": 0.90,
        "author": "Original Verse",
        "type": "verse",
        "metadata": {"keywords": ["surrender", "liberation", "dharma"], "source": "verses"},
    },
]


async def mock_classifier_agent(query: str) -> ClassificationResult:
    """Mock classifier agent for query classification.

    Args:
        query: User query string

    Returns:
        ClassificationResult conforming to frozen schema

    Raises:
        TypeError: If query is not a string
        ValueError: If query is empty
    """
    # Step 1: Type checking (defensive)
    if not isinstance(query, str):
        raise TypeError("query must be a string")

    # Step 2: Input validation (defensive)
    if not query.strip():
        raise ValueError("query must be non-empty")

    # Step 3: Edge case handling
    query_lower = query.lower()

    # Step 4: Main logic - Simple keyword-based classification
    if any(keyword in query_lower for keyword in ["bg", "chapter", "verse", "shloka", "श्लोक"]):
        query_type = "verse_lookup"
        confidence = 0.90 + random.uniform(0, 0.10)
        reasoning = "Query contains explicit verse or chapter reference (keywords: BG, chapter, verse, shloka)"
    elif any(keyword in query_lower for keyword in ["what is", "explain", "tell me about", "क्या है"]):
        query_type = "thematic"
        confidence = 0.80 + random.uniform(0, 0.15)
        reasoning = "Query asks about thematic concepts or teachings (keywords: what is, explain, tell me about)"
    else:
        query_type = "philosophical"
        confidence = 0.75 + random.uniform(0, 0.15)
        reasoning = "General philosophical question about life, purpose, or spiritual guidance"

    # Simulate processing time
    await asyncio.sleep(0.3)

    # Step 5: Return
    result: ClassificationResult = {
        "query_type": query_type,
        "confidence": confidence,
        "reasoning": reasoning,
    }

    return result


async def mock_retrieval_agent(query: str, classification: ClassificationResult, top_k: int = 5) -> list[VerseData]:
    """Mock retrieval agent for verse retrieval.

    Args:
        query: User query string
        classification: Query classification result
        top_k: Number of verses to retrieve (default: 5)

    Returns:
        List of VerseData conforming to frozen schema

    Raises:
        TypeError: If inputs have wrong types
        ValueError: If query is empty or top_k is invalid
    """
    # Step 1: Type checking (defensive)
    if not isinstance(query, str):
        raise TypeError("query must be a string")
    if not isinstance(classification, dict):
        raise TypeError("classification must be a dict")
    if not isinstance(top_k, int):
        raise TypeError("top_k must be an integer")

    # Step 2: Input validation (defensive)
    if not query.strip():
        raise ValueError("query must be non-empty")
    if top_k < 1 or top_k > 20:
        raise ValueError("top_k must be between 1 and 20")

    # Step 3: Edge case handling
    query_type = classification.get("query_type", "thematic")

    # Step 4: Main logic - Retrieve verses based on query type
    if query_type == "verse_lookup":
        # For verse lookup, return specific verse (BG 2.47)
        verses = [MOCK_VERSES[0]]
    elif query_type == "thematic":
        # For thematic queries, return 3-5 verses
        count = min(top_k, 4)
        verses = MOCK_VERSES[:count]
    else:  # philosophical
        # For philosophical queries, return 2-3 verses
        count = min(top_k, 3)
        verses = MOCK_VERSES[:count]

    # Simulate processing time
    await asyncio.sleep(0.5)

    # Step 5: Return
    return verses


async def mock_synthesis_agent(query: str, verses: list[VerseData]) -> str:
    """Mock synthesis agent for response generation.

    Args:
        query: User query string
        verses: Retrieved verses for synthesis

    Returns:
        Synthesized response string

    Raises:
        TypeError: If inputs have wrong types
        ValueError: If query is empty
    """
    # Step 1: Type checking (defensive)
    if not isinstance(query, str):
        raise TypeError("query must be a string")
    if not isinstance(verses, list):
        raise TypeError("verses must be a list")

    # Step 2: Input validation (defensive)
    if not query.strip():
        raise ValueError("query must be non-empty")

    # Step 3: Edge case handling
    if not verses:
        return "I apologize, but I couldn't find relevant verses for your query. Please try rephrasing or asking about a specific concept from the Bhagavad Gita."

    # Step 4: Main logic - Build synthesized response
    response_parts = [f'Based on your question: "{query}"\n\nThe Bhagavad Gita teaches:\n\n']

    for verse in verses:
        verse_ref = f"BG {verse['chapter']}.{verse['verse']}"
        response_parts.append(f"**{verse_ref}** ({verse['author']}):\n")
        response_parts.append(f"*Sanskrit*: {verse['sanskrit']}\n\n")
        response_parts.append(f"*Translation*: {verse['english']}\n\n")
        response_parts.append(f"*Hindi*: {verse['hindi']}\n\n")

    response_parts.append(
        "\n**Summary**: These verses emphasize the core teachings of the Bhagavad Gita regarding "
        "selfless action, detachment from results, and spiritual elevation through wisdom and discipline."
    )

    response = "".join(response_parts)

    # Simulate processing time
    await asyncio.sleep(1.0)

    # Step 5: Return
    return response


async def mock_validator_agent(response: str, verses: list[VerseData]) -> float:
    """Mock validator agent for response validation.

    Args:
        response: Synthesized response to validate
        verses: Source verses used in synthesis

    Returns:
        Faithfulness confidence score (0.0-1.0)

    Raises:
        TypeError: If inputs have wrong types
        ValueError: If response is empty
    """
    # Step 1: Type checking (defensive)
    if not isinstance(response, str):
        raise TypeError("response must be a string")
    if not isinstance(verses, list):
        raise TypeError("verses must be a list")

    # Step 2: Input validation (defensive)
    if not response.strip():
        raise ValueError("response must be non-empty")

    # Step 3: Edge case handling
    if not verses:
        # No verses to validate against - lower confidence
        confidence = 0.60
    else:
        # Mock validation logic - high confidence for responses with citations
        has_bg_references = "BG" in response
        has_sanskrit = any(verse["sanskrit"][:10] in response for verse in verses)

        if has_bg_references and has_sanskrit:
            confidence = 0.95 + random.uniform(0, 0.05)
        elif has_bg_references:
            confidence = 0.90 + random.uniform(0, 0.05)
        else:
            confidence = 0.85 + random.uniform(0, 0.05)

    # Simulate processing time
    await asyncio.sleep(0.4)

    # Step 4: Return
    return confidence


async def run_mock_workflow(query: str) -> WorkflowState:
    """Run complete mock workflow with all agents.

    This function orchestrates the full multi-agent workflow:
    1. Classifier Agent: Classify query type
    2. Retrieval Agent: Retrieve relevant verses
    3. Synthesis Agent: Generate response
    4. Validator Agent: Validate faithfulness

    Args:
        query: User query string

    Returns:
        WorkflowState conforming to frozen schema

    Raises:
        TypeError: If query is not a string
        ValueError: If query is empty
    """
    # Step 1: Type checking (defensive)
    if not isinstance(query, str):
        raise TypeError("query must be a string")

    # Step 2: Input validation (defensive)
    if not query.strip():
        raise ValueError("query must be non-empty")

    # Step 3: Initialize timing
    start_time = time.time()
    timing: dict[str, float] = {}

    # Step 4: Main logic - Execute workflow

    # Agent 1: Classifier with Chainlit visualization
    async with cl.Step(name="🔍 Classifier Agent", type="tool") as step:
        step.input = query
        agent_start = time.time()

        classification = await mock_classifier_agent(query)

        timing["classifier"] = time.time() - agent_start
        step.output = f"**Type**: {classification['query_type']} | **Confidence**: {classification['confidence']:.0%}\n**Reasoning**: {classification['reasoning']}"

    # Agent 2: Retrieval with Chainlit visualization
    async with cl.Step(name="📚 Retrieval Agent", type="retrieval") as step:
        step.input = f"Query Type: {classification['query_type']}"
        agent_start = time.time()

        verses = await mock_retrieval_agent(query, classification)

        timing["retrieval"] = time.time() - agent_start
        verse_list = "\n".join(
            [f"- BG {v['chapter']}.{v['verse']} (similarity: {v['similarity']:.0%})" for v in verses]
        )
        step.output = f"**Retrieved**: {len(verses)} verses\n\n{verse_list}"

    # Agent 3: Synthesis with Chainlit visualization
    async with cl.Step(name="✍️ Synthesis Agent", type="llm") as step:
        step.input = f"Synthesizing from {len(verses)} verses"
        agent_start = time.time()

        response = await mock_synthesis_agent(query, verses)

        timing["synthesis"] = time.time() - agent_start
        preview = response[:200] + "..." if len(response) > 200 else response
        step.output = f"**Response Length**: {len(response)} chars\n\n{preview}"

    # Agent 4: Validator with Chainlit visualization
    async with cl.Step(name="✅ Validator Agent", type="tool") as step:
        step.input = f"Validating {len(response)} char response"
        agent_start = time.time()

        validation_score = await mock_validator_agent(response, verses)

        timing["validator"] = time.time() - agent_start
        status = "PASSED ✓" if validation_score > 0.85 else "WARNING ⚠"
        step.output = f"**Status**: {status}\n**Faithfulness Score**: {validation_score:.0%}"

    # Step 5: Build final state
    total_time = time.time() - start_time
    timing["total"] = total_time

    # Mock token counts
    tokens: dict[str, int] = {
        "classifier": 120,
        "synthesis": 850,
        "validator": 220,
        "total": 1190,
    }

    # Mock cache status
    cache: dict[str, Any] = {
        "retrieval_cache": "miss",
        "synthesis_cache": "miss",
    }

    # Mock confidence scores
    confidence: dict[str, float] = {
        "retrieval": sum(v["similarity"] for v in verses) / len(verses) if verses else 0.0,
        "synthesis": 0.88,
        "validator": validation_score,
    }

    metrics: AgentMetrics = {
        "timing": timing,
        "tokens": tokens,
        "cache": cache,
        "confidence": confidence,
    }

    state: WorkflowState = {
        "query": query,
        "language": "en",  # Mock: always English for now
        "classification": classification,
        "retrieved_verses": verses,
        "final_response": response,
        "total_time": total_time,
        "_metrics": metrics,
    }

    # Step 6: Return
    return state
