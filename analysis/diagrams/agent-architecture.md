# Bhagavad Gita Chatbot - LangGraph Agent Architecture

## Overview
This document describes the multi-agent architecture for the Bhagavad Gita chatbot using LangGraph orchestration.

## High-Level Agent Workflow

```mermaid
graph TB
    Start([User Query]) --> IntakeAgent[GeetaQueriesIntakeAgent]

    IntakeAgent --> ClassifierAgent[Query Classifier Agent]

    ClassifierAgent --> ClassifyQuery{Classify Query Type}

    ClassifyQuery -->|Verse Lookup| VerseRoute[Route: Direct Lookup]
    ClassifyQuery -->|Thematic| ThematicRoute[Route: Semantic Search]
    ClassifyQuery -->|Philosophical| PhilosophicalRoute[Route: Multi-Verse Synthesis]

    subgraph "Phase 1: Basic Retrieval"
        VerseRoute --> RetrievalAgent1[Retrieval Agent<br/>Exact Match]
        ThematicRoute --> RetrievalAgent2[Retrieval Agent<br/>Semantic Search]

        RetrievalAgent1 --> VerseExtractor[Verse Extractor Tool]
        RetrievalAgent2 --> VectorSearch[Vector Search Tool]

        VerseExtractor --> VectorDB[(Vector DB<br/>ChromaDB)]
        VectorSearch --> VectorDB
    end

    subgraph "Phase 2: Query Classification & Routing"
        PhilosophicalRoute --> RouterAgent[Router Agent]
        RouterAgent --> ContextTracker[Context Tracker]
        ContextTracker --> ConversationMemory[(Conversation<br/>Memory)]
    end

    subgraph "Phase 3: Synthesis"
        RouterAgent --> SynthesisAgent[Synthesis Agent]

        SynthesisAgent --> MultiVerseRetrieval[Retrieve Multiple Verses]
        MultiVerseRetrieval --> VectorDB

        SynthesisAgent --> CombineCommentaries[Combine Commentaries]
        CombineCommentaries --> LLMSynthesis[LLM Synthesis<br/>Claude/GPT-4]

        LLMSynthesis --> CitationGenerator[Citation Generator]
    end

    subgraph "Phase 4: Validation"
        CitationGenerator --> ValidatorAgent[Validator Agent]

        ValidatorAgent --> HallucinationCheck{Hallucination<br/>Detection}

        HallucinationCheck -->|Detected| FlagResponse[Flag Response]
        HallucinationCheck -->|Clean| ConfidenceScore[Calculate Confidence]

        FlagResponse --> LowConfidence[Return with Warning]
        ConfidenceScore --> ConfidenceThreshold{Confidence ≥ 0.7?}

        ConfidenceThreshold -->|No| LowConfidence
        ConfidenceThreshold -->|Yes| ApproveResponse[Approve Response]
    end

    VectorDB --> FormatResponse1[Format Response]
    ConversationMemory --> FormatResponse1

    ApproveResponse --> FormatResponse2[Format Response with Citations]
    LowConfidence --> FormatResponse2

    FormatResponse1 --> FinalResponse([Final Response])
    FormatResponse2 --> FinalResponse

    FinalResponse --> LangSmithTrace[LangSmith Tracing]
    LangSmithTrace --> LogMetrics[(Metrics Store)]

    style Start fill:#e1f5e1
    style FinalResponse fill:#e1f5e1
    style ClassifierAgent fill:#fff4e1
    style RetrievalAgent1 fill:#e1f0ff
    style RetrievalAgent2 fill:#e1f0ff
    style SynthesisAgent fill:#f0e1ff
    style ValidatorAgent fill:#ffe1e1
    style VectorDB fill:#e1e1e1
```

## LangGraph State Machine

```mermaid
stateDiagram-v2
    [*] --> ReceiveQuery

    ReceiveQuery --> ClassifyQuery

    state ClassifyQuery {
        [*] --> ExtractIntent
        ExtractIntent --> DetermineType
        DetermineType --> AssignConfidence
        AssignConfidence --> [*]
    }

    ClassifyQuery --> RouteQuery

    state RouteQuery {
        [*] --> CheckQueryType
        CheckQueryType --> VerseRoute: Direct Lookup
        CheckQueryType --> ThematicRoute: Thematic
        CheckQueryType --> PhilosophicalRoute: Philosophical
        VerseRoute --> [*]
        ThematicRoute --> [*]
        PhilosophicalRoute --> [*]
    }

    RouteQuery --> RetrieveData

    state RetrieveData {
        [*] --> SearchVectorDB
        SearchVectorDB --> FilterByMetadata
        FilterByMetadata --> RankResults
        RankResults --> [*]
    }

    RetrieveData --> SynthesizeResponse

    state SynthesizeResponse {
        [*] --> CombineSources
        CombineSources --> GenerateText
        GenerateText --> AddCitations
        AddCitations --> [*]
    }

    SynthesizeResponse --> ValidateResponse

    state ValidateResponse {
        [*] --> CheckFaithfulness
        CheckFaithfulness --> DetectHallucinations
        DetectHallucinations --> ScoreConfidence
        ScoreConfidence --> [*]
    }

    ValidateResponse --> DecideOutput
    DecideOutput --> FormatResponse: Valid
    DecideOutput --> LowConfidenceWarning: Low Confidence
    DecideOutput --> ErrorHandling: Invalid

    FormatResponse --> [*]
    LowConfidenceWarning --> [*]
    ErrorHandling --> [*]
```

## Agent Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant Classifier as Query Classifier
    participant Router
    participant Retrieval as Retrieval Agent
    participant Synthesis as Synthesis Agent
    participant Validator
    participant VectorDB
    participant LLM
    participant LangSmith

    User->>Classifier: "What does the Gita say about karma?"

    Note over Classifier: Classify: Thematic Query<br/>Confidence: 0.92

    Classifier->>Router: Route to Semantic Search
    Router->>Retrieval: Search for karma-related verses

    Retrieval->>VectorDB: Query("karma", top_k=5)
    VectorDB-->>Retrieval: [Verse 2.47, 3.19, 4.18, 18.2, 18.6]

    Retrieval->>Synthesis: Verses + Commentaries
    Synthesis->>LLM: Synthesize coherent response
    LLM-->>Synthesis: Generated response with citations

    Synthesis->>Validator: Validate response
    Validator->>Validator: Check hallucinations
    Validator->>Validator: Verify citations
    Validator->>Validator: Calculate confidence (0.89)

    Validator-->>User: Response with citations<br/>Confidence: High

    Validator->>LangSmith: Log trace
    LangSmith->>LangSmith: Record metrics
```

## Detailed Agent Workflows

### 1. Query Classifier Agent

**Status**: ✅ **IMPLEMENTED** (2025-10-11)

**Role**: Determines the query type and routes to appropriate retrieval strategy.

**Input**: User query (raw text)
**Output**: Classification result with confidence score
**Decision**: Which retrieval path to use?

#### Implementation Details

**Location**: `src/bhagavad_gita_chatbot/agents/classifier.py`

**Class**: `QueryClassifier`

**Architecture**: Two-stage classification system

1. **Stage 1: Regex Pattern Matching** (Fast, <1ms)
   - 6 verse lookup patterns (e.g., "chapter 2 verse 47", "BG 3.19")
   - 6 philosophical patterns (e.g., "how do I", "guide me")
   - 6 thematic patterns (e.g., "what is", "explain")
   - Validated on 10,500 Q&A pairs from evaluation dataset

2. **Stage 2: LLM Fallback** (When confidence <0.7, ~1.5s)
   - Uses Claude/GPT-4 with structured output
   - Pydantic model (`QueryClassification`) for type safety
   - Provides reasoning for classification decision

**Performance Metrics** (Achieved):
- Regex classification: <1ms (target: <100ms) ✅
- LLM fallback: <1.5s (target: <2s) ✅
- Accuracy: ≥90% (validated on Q&A dataset) ✅

**Confidence Scoring**:
- `1.0`: Exact verse references (e.g., "BG 2.47")
- `0.9`: Pattern-matched verse lookups
- `0.85`: Philosophical queries
- `0.8`: Thematic queries
- `0.5`: No pattern matched (low confidence, triggers LLM)

**Example Usage**:
```python
from bhagavad_gita_chatbot.agents import QueryClassifier

classifier = QueryClassifier(confidence_threshold=0.7)

# Verse lookup query
result = classifier.classify("Show me chapter 2 verse 47")
# → query_type="verse_lookup", confidence=1.0

# Thematic query
result = classifier.classify("What is karma yoga?")
# → query_type="thematic", confidence=0.8

# Philosophical query (ambiguous, uses LLM)
result = classifier.classify("How should I face difficult decisions?")
# → query_type="philosophical", confidence=0.85 (from LLM)
```

**Test Coverage**: 18 tests, 100% coverage
- 6 Pydantic model validation tests
- 7 regex pattern matching tests
- 4 unified interface tests
- 1 performance test

**Related Files**:
- Implementation: `src/bhagavad_gita_chatbot/agents/classifier.py:15`
- Models: `src/bhagavad_gita_chatbot/agents/models.py:8`
- Tests: `tests/test_classifier.py`

```mermaid
graph LR
    A[Input: User Query] --> B[Preprocess Text]
    B --> C[Extract Features]
    C --> D{Has Chapter/Verse<br/>Reference?}

    D -->|Yes| E[Type: Verse Lookup]
    D -->|No| F[LLM Classification]

    F --> G{Query Pattern}
    G -->|"What is..."| H[Type: Thematic]
    G -->|"How to..."| I[Type: Philosophical]
    G -->|"Explain..."| J[Type: Thematic]

    E --> K[Confidence: 1.0]
    H --> L[Confidence: 0.85]
    I --> M[Confidence: 0.85]
    J --> L

    K --> N[Output: Classification]
    L --> N
    M --> N

    style A fill:#e1f5e1
    style N fill:#e1f5e1
```

#### Pseudo Code

```python
def classify_query(query: str, state: ChatbotState) -> ChatbotState:
    """
    Classify user query into verse_lookup, thematic, or philosophical.

    Returns:
        Updated state with query_type and classification_confidence
    """
    # Step 1: Preprocess query
    cleaned_query = query.strip().lower()

    # Step 2: Check for explicit verse references
    verse_patterns = [
        r"chapter\s+(\d+).*verse\s+(\d+)",  # "Chapter 2, Verse 47"
        r"bg\s+(\d+)\.(\d+)",                # "BG 2.47"
        r"(\d+):(\d+)",                      # "2:47"
        r"sloka?\s+(\d+)",                   # "Sloka 47"
    ]

    for pattern in verse_patterns:
        match = re.search(pattern, cleaned_query, re.IGNORECASE)
        if match:
            return {
                **state,
                "query_type": "verse_lookup",
                "classification_confidence": 1.0,
                "extracted_verse": {
                    "chapter": int(match.group(1)),
                    "verse": int(match.group(2))
                }
            }

    # Step 3: Extract query intent using pattern matching
    thematic_patterns = [
        r"what (is|are|does)",
        r"explain",
        r"define",
        r"describe",
        r"tell me about",
        r"meaning of",
    ]

    philosophical_patterns = [
        r"how (do|can|should) i",
        r"why should",
        r"help me",
        r"guide me",
        r"i am (struggling|facing|dealing)",
        r"what to do when",
    ]

    # Check thematic patterns
    for pattern in thematic_patterns:
        if re.search(pattern, cleaned_query, re.IGNORECASE):
            return {
                **state,
                "query_type": "thematic",
                "classification_confidence": 0.85,
                "extracted_concepts": extract_concepts(cleaned_query)
            }

    # Check philosophical patterns
    for pattern in philosophical_patterns:
        if re.search(pattern, cleaned_query, re.IGNORECASE):
            return {
                **state,
                "query_type": "philosophical",
                "classification_confidence": 0.85,
                "extracted_concepts": extract_concepts(cleaned_query)
            }

    # Step 4: Use LLM for ambiguous queries
    classification_prompt = f"""
    Classify this Bhagavad Gita query into one of three types:

    1. verse_lookup: User wants a specific verse (e.g., "Show me Chapter 2 Verse 47")
    2. thematic: User asks about a concept or teaching (e.g., "What is karma yoga?")
    3. philosophical: User seeks guidance for personal situation (e.g., "How do I overcome fear?")

    Query: "{query}"

    Respond with JSON:
    {{"type": "thematic|philosophical|verse_lookup", "confidence": 0.0-1.0, "reasoning": "..."}}
    """

    llm_result = llm.invoke(classification_prompt)

    return {
        **state,
        "query_type": llm_result["type"],
        "classification_confidence": llm_result["confidence"],
        "classification_reasoning": llm_result["reasoning"]
    }

def extract_concepts(query: str) -> List[str]:
    """Extract key concepts/entities from query."""
    # Use NER or keyword extraction
    keywords = ["karma", "dharma", "yoga", "atman", "brahman", "moksha", ...]
    return [k for k in keywords if k in query.lower()]
```

#### Key Design Decisions

**Why Pattern Matching First?**
- Fast (<1ms) for common queries
- 100% accuracy for verse lookups
- Reduces LLM API costs

**Why Three Types?**
- **Verse Lookup**: Direct retrieval (no synthesis needed)
- **Thematic**: Moderate synthesis (3-5 verses)
- **Philosophical**: Deep synthesis (5-10 verses, personalized)

**Confidence Thresholds**:
- `1.0`: Exact pattern match (verse reference)
- `0.85`: Clear pattern match (thematic/philosophical)
- `0.70-0.80`: LLM classification
- `< 0.70`: Ask user for clarification

### 2. Retrieval Agent

**Role**: Fetches relevant verses and commentaries from vector database based on query type.

**Input**: Query + classification type
**Output**: Retrieved verses with metadata and commentaries
**Strategy**: Direct lookup OR semantic search

```mermaid
graph TB
    A[Input: Query + Type] --> B{Query Type}

    B -->|Verse Lookup| C[Extract Verse Reference]
    B -->|Thematic/Philosophical| D[Generate Query Embedding]

    C --> E[Parse Chapter & Verse]
    E --> F[Direct DB Lookup]
    F --> G[(Vector DB)]

    D --> H[Embedding Model]
    H --> I[Similarity Search]
    I --> G

    G --> J[Filter by Metadata]
    J --> K{Language Preference}

    K -->|English| L[English Translation]
    K -->|Hindi| M[Hindi Translation]
    K -->|Both| N[Bilingual Response]

    L --> O[Add Commentaries]
    M --> O
    N --> O

    O --> P[Rank by Relevance]
    P --> Q[Top-K Results]

    Q --> R[Output: Retrieved Verses]

    style A fill:#e1f5e1
    style R fill:#e1f5e1
    style G fill:#e1e1e1
```

#### Pseudo Code

```python
def retrieve_data(state: ChatbotState) -> ChatbotState:
    """
    Retrieve relevant verses from vector database based on query type.

    Returns:
        Updated state with retrieved_verses
    """
    query_type = state["query_type"]
    language = state.get("language", "en")

    # Route 1: Direct Verse Lookup
    if query_type == "verse_lookup":
        chapter = state["extracted_verse"]["chapter"]
        verse = state["extracted_verse"]["verse"]

        # Direct database query by ID
        result = vector_db.get_by_id(
            collection="verses",
            filters={"chapter": chapter, "verse": verse}
        )

        if not result:
            return {
                **state,
                "error": f"Verse {chapter}.{verse} not found",
                "retrieved_verses": []
            }

        # Enrich with commentaries
        verse_data = result[0]
        commentaries = vector_db.query(
            collection="commentaries",
            filters={
                "chapter": chapter,
                "verse": verse,
                "language": language
            }
        )

        return {
            **state,
            "retrieved_verses": [{
                **verse_data,
                "commentaries": commentaries,
                "retrieval_method": "direct_lookup"
            }]
        }

    # Route 2: Semantic Search (Thematic/Philosophical)
    else:
        # Generate query embedding
        query_text = state["query"]
        query_embedding = embedding_model.encode(query_text)

        # Determine top-k based on query type
        top_k = 5 if query_type == "thematic" else 8

        # Semantic similarity search
        results = vector_db.similarity_search(
            collection="verses",
            query_vector=query_embedding,
            top_k=top_k,
            filters={"language": language}
        )

        # Re-rank by combining:
        # 1. Semantic similarity score
        # 2. Verse popularity/importance (metadata)
        # 3. Chapter context (prefer consecutive verses)
        ranked_results = rerank_results(
            results=results,
            query=query_text,
            consider_context=True
        )

        # Fetch commentaries for each verse
        enriched_verses = []
        for verse in ranked_results:
            commentaries = vector_db.query(
                collection="commentaries",
                filters={
                    "chapter": verse["chapter"],
                    "verse": verse["verse"],
                    "language": language
                }
            )

            enriched_verses.append({
                **verse,
                "commentaries": commentaries,
                "retrieval_method": "semantic_search",
                "similarity_score": verse["score"]
            })

        return {
            **state,
            "retrieved_verses": enriched_verses,
            "retrieval_stats": {
                "total_found": len(results),
                "top_k": top_k,
                "avg_similarity": sum(v["score"] for v in results) / len(results)
            }
        }

def rerank_results(results: List[Dict], query: str, consider_context: bool) -> List[Dict]:
    """
    Re-rank search results using multiple signals.

    Ranking factors:
    1. Semantic similarity (0.6 weight)
    2. Verse importance/centrality (0.2 weight)
    3. Contextual relevance (0.2 weight)
    """
    scored_results = []

    for i, result in enumerate(results):
        # Base similarity score from vector search
        similarity_score = result["score"]

        # Importance score (some verses are more frequently referenced)
        importance_score = get_verse_importance(
            chapter=result["chapter"],
            verse=result["verse"]
        )

        # Context score (verses near each other in same chapter)
        context_score = 0.0
        if consider_context and i > 0:
            prev_result = results[i - 1]
            if (result["chapter"] == prev_result["chapter"] and
                abs(result["verse"] - prev_result["verse"]) <= 5):
                context_score = 0.8

        # Weighted combination
        final_score = (
            0.6 * similarity_score +
            0.2 * importance_score +
            0.2 * context_score
        )

        scored_results.append({
            **result,
            "final_score": final_score
        })

    # Sort by final score
    return sorted(scored_results, key=lambda x: x["final_score"], reverse=True)

def get_verse_importance(chapter: int, verse: int) -> float:
    """
    Return importance score for well-known verses.

    Famous verses get higher scores:
    - BG 2.47 (karma yoga): 1.0
    - BG 18.66 (surrender): 1.0
    - BG 9.26 (devotion): 0.9
    - Others: 0.5 (default)
    """
    famous_verses = {
        (2, 47): 1.0,   # You have right to action, not fruits
        (18, 66): 1.0,  # Abandon all dharmas, surrender to Me
        (9, 26): 0.9,   # Leaf, flower, fruit, water offering
        (2, 14): 0.85,  # Heat and cold, pleasure and pain
        # ... more verses
    }
    return famous_verses.get((chapter, verse), 0.5)
```

#### Key Design Decisions

**Why Two Retrieval Paths?**
- **Direct Lookup**: User knows exact verse (fast, accurate)
- **Semantic Search**: User knows concept/theme (flexible, discovers related content)

**Why Re-ranking?**
- Pure vector similarity isn't enough
- Important verses should rank higher
- Context matters (verses in sequence often relate)

**Top-K Selection**:
- `k=1`: Verse lookup (exact match)
- `k=5`: Thematic (enough to synthesize concept)
- `k=8`: Philosophical (need multiple perspectives)

**Metadata Filtering**:
- Language preference (en/hi)
- Chapter filtering (if specified)
- Commentary author preference (future)

### 3. Synthesis Agent

**Role**: Combines multiple verses and commentaries into coherent, contextual response.

**Input**: Retrieved verses with commentaries
**Output**: Synthesized response with citations
**Strategy**: Single verse formatting OR multi-verse synthesis with LLM

```mermaid
graph TB
    A[Input: Retrieved Verses] --> B[Group by Theme]

    B --> C{Multiple Verses?}
    C -->|Single| D[Format Single Verse]
    C -->|Multiple| E[Synthesize Multi-Verse]

    E --> F[Extract Key Teachings]
    F --> G[Combine Commentaries]

    G --> H{Conflicting<br/>Interpretations?}
    H -->|Yes| I[Present Multiple Views]
    H -->|No| J[Unified Synthesis]

    I --> K[LLM Prompt:<br/>Multi-Perspective]
    J --> L[LLM Prompt:<br/>Unified Response]

    K --> M[Generate Response]
    L --> M

    D --> N[Add Citations]
    M --> N

    N --> O{Response Length}
    O -->|> 500 words| P[Summarize]
    O -->|≤ 500 words| Q[Keep Full]

    P --> R[Output: Synthesized Response]
    Q --> R

    style A fill:#e1f5e1
    style R fill:#e1f5e1
```

#### Pseudo Code

```python
def synthesize_response(state: ChatbotState) -> ChatbotState:
    """
    Synthesize coherent response from retrieved verses and commentaries.

    Returns:
        Updated state with synthesized_response and citations
    """
    verses = state["retrieved_verses"]
    query = state["query"]
    query_type = state["query_type"]

    # Case 1: Single verse (direct lookup)
    if len(verses) == 1:
        response = format_single_verse(verses[0], query)
        citations = [f"BG {verses[0]['chapter']}.{verses[0]['verse']}"]

        return {
            **state,
            "synthesized_response": response,
            "citations": citations,
            "synthesis_method": "single_verse_format"
        }

    # Case 2: Multiple verses (thematic/philosophical)
    else:
        # Group verses by theme
        grouped_verses = group_by_theme(verses)

        # Check for conflicting interpretations
        has_conflicts = detect_conflicting_interpretations(verses)

        # Build synthesis prompt
        if has_conflicts:
            prompt = build_multi_perspective_prompt(
                query=query,
                verses=verses,
                query_type=query_type
            )
        else:
            prompt = build_unified_synthesis_prompt(
                query=query,
                verses=verses,
                query_type=query_type
            )

        # Generate response with LLM
        response = llm.invoke(prompt)

        # Extract citations from response
        citations = extract_citations(response, verses)

        # Check response length
        if len(response.split()) > 500:
            # Summarize while preserving key teachings
            response = summarize_response(response, max_words=400)

        return {
            **state,
            "synthesized_response": response,
            "citations": citations,
            "synthesis_method": "multi_verse_llm",
            "verse_count": len(verses),
            "has_multiple_perspectives": has_conflicts
        }

def format_single_verse(verse: Dict, query: str) -> str:
    """
    Format single verse with translation and commentary.

    Structure:
    1. Sanskrit text (Devanagari)
    2. Transliteration (IAST)
    3. English/Hindi translation
    4. Selected commentary (most relevant to query)
    5. Practical application (if philosophical query)
    """
    sanskrit = verse["text"]["sanskrit"]
    transliteration = verse["text"]["transliteration"]
    translation = verse["translation"]["en"]  # or "hi" based on language
    commentaries = verse["commentaries"]

    # Select most relevant commentary
    selected_commentary = select_best_commentary(
        commentaries=commentaries,
        query=query
    )

    response = f"""
**{verse['chapter']}.{verse['verse']}**

{sanskrit}

*{transliteration}*

**Translation:**
{translation}

**Commentary by {selected_commentary['author']}:**
{selected_commentary['text']}
    """.strip()

    return response

def build_unified_synthesis_prompt(query: str, verses: List[Dict], query_type: str) -> str:
    """
    Build prompt for unified synthesis (no conflicts).

    Template structure:
    1. System context
    2. Verses with translations and commentaries
    3. User query
    4. Instructions for synthesis
    """
    # Prepare verse context
    verse_context = "\n\n".join([
        f"**Verse {v['chapter']}.{v['verse']}:**\n"
        f"Text: {v['translation']['en']}\n"
        f"Key Commentary: {summarize_commentary(v['commentaries'])}"
        for v in verses
    ])

    if query_type == "thematic":
        instruction = """
        Based on the verses above, provide a clear explanation of this concept
        from the Bhagavad Gita. Structure your response as:

        1. **Definition**: What is this concept?
        2. **Key Teachings**: What does the Gita teach about it?
        3. **Practical Wisdom**: How can this be applied in daily life?

        Always cite specific verses (e.g., "As stated in BG 2.47...").
        """
    else:  # philosophical
        instruction = """
        Based on the verses above, provide guidance for this situation.
        Structure your response as:

        1. **Understanding**: What does the Gita say about this challenge?
        2. **Guidance**: What specific actions or mindset does it recommend?
        3. **Modern Application**: How can this ancient wisdom apply today?

        Be compassionate and practical. Cite specific verses for each point.
        """

    prompt = f"""
You are a Bhagavad Gita scholar helping someone understand ancient wisdom.

**Relevant Verses:**
{verse_context}

**User Query:**
{query}

{instruction}

**Important**:
- Only use information from the verses provided
- Cite sources explicitly (e.g., "BG 2.47 teaches...")
- Be faithful to the original teachings
- Avoid adding your own interpretations not grounded in the text
    """

    return prompt

def build_multi_perspective_prompt(query: str, verses: List[Dict], query_type: str) -> str:
    """
    Build prompt when commentaries have conflicting interpretations.

    This acknowledges multiple valid perspectives from different scholars.
    """
    verse_context = "\n\n".join([
        f"**Verse {v['chapter']}.{v['verse']}:**\n"
        f"Text: {v['translation']['en']}\n"
        f"{format_multiple_commentaries(v['commentaries'])}"
        for v in verses
    ])

    prompt = f"""
You are a Bhagavad Gita scholar presenting multiple perspectives.

**Relevant Verses:**
{verse_context}

**User Query:**
{query}

**Instructions:**
The commentaries above present different interpretations of these verses.
Provide a balanced response that:

1. Acknowledges the different perspectives
2. Explains each viewpoint clearly
3. Notes where scholars agree vs. disagree
4. Helps the user understand why these differences exist

Structure:
- **Common Ground**: What all scholars agree on
- **Different Perspectives**: Present each viewpoint fairly
- **Synthesis**: How these views complement each other

Always cite which scholar holds which view.
    """

    return prompt

def detect_conflicting_interpretations(verses: List[Dict]) -> bool:
    """
    Detect if commentaries have significantly different interpretations.

    Method:
    1. Extract key claims from each commentary
    2. Check for contradictions
    3. Return True if conflicts found
    """
    all_commentaries = []
    for verse in verses:
        all_commentaries.extend(verse["commentaries"])

    # Simple heuristic: if commentaries use contradictory keywords
    contradictory_pairs = [
        ("renunciation", "action"),
        ("detachment", "engagement"),
        ("knowledge", "devotion"),
    ]

    for commentary1 in all_commentaries:
        for commentary2 in all_commentaries:
            if commentary1["author"] != commentary2["author"]:
                for word1, word2 in contradictory_pairs:
                    if word1 in commentary1["text"].lower() and \
                       word2 in commentary2["text"].lower():
                        return True

    return False

def summarize_response(response: str, max_words: int = 400) -> str:
    """
    Summarize long response while preserving key teachings and citations.

    Strategy:
    1. Identify core teachings
    2. Preserve all citations
    3. Condense examples and elaborations
    """
    prompt = f"""
    Summarize this response to under {max_words} words while:
    1. Keeping all verse citations (BG X.Y)
    2. Preserving the core teachings
    3. Maintaining the structure

    Original response:
    {response}

    Concise summary:
    """

    return llm.invoke(prompt)

def select_best_commentary(commentaries: List[Dict], query: str) -> Dict:
    """
    Select most relevant commentary based on query.

    Ranking factors:
    1. Semantic similarity to query
    2. Scholar authority (preference order)
    3. Commentary length (prefer moderate, not too brief/verbose)
    """
    # Preferred scholar order
    scholar_preference = {
        "Swami Sivananda": 0.9,
        "Swami Chinmayananda": 0.85,
        "Adi Shankaracharya": 0.95,
        "Swami Ramsukhdas": 0.8,
    }

    scored_commentaries = []
    for commentary in commentaries:
        # Semantic similarity
        similarity = compute_similarity(query, commentary["text"])

        # Scholar authority score
        authority = scholar_preference.get(commentary["author"], 0.5)

        # Length penalty (prefer 100-300 words)
        word_count = len(commentary["text"].split())
        if 100 <= word_count <= 300:
            length_score = 1.0
        elif word_count < 100:
            length_score = 0.7
        else:
            length_score = 0.8

        final_score = 0.6 * similarity + 0.3 * authority + 0.1 * length_score

        scored_commentaries.append({
            **commentary,
            "relevance_score": final_score
        })

    return max(scored_commentaries, key=lambda x: x["relevance_score"])
```

#### Key Design Decisions

**Why Two Synthesis Paths?**
- **Single verse**: Direct formatting (fast, no hallucination risk)
- **Multi-verse**: LLM synthesis (flexible, coherent, contextual)

**Why Detect Conflicts?**
- Different scholars interpret verses differently (Advaita vs. Dvaita vs. Vishishtadvaita)
- Honest presentation of multiple viewpoints increases trust
- Users can choose interpretation that resonates

**Response Structure**:
- **Thematic**: Definition → Teachings → Application
- **Philosophical**: Understanding → Guidance → Modern Application
- Clear structure aids comprehension

**Citation Requirements**:
- Every claim must cite source verse
- Format: "BG X.Y" (Bhagavad Gita Chapter.Verse)
- Enables users to verify and explore further

**Length Management**:
- Target: 200-400 words
- Max: 500 words (then summarize)
- Balance: Comprehensive yet concise

### 4. Validator Agent

**Role**: Ensures response faithfulness to source texts and detects hallucinations.

**Input**: Synthesized response + retrieved verses
**Output**: Validation result with confidence score
**Decision**: Approve, flag, or regenerate response

```mermaid
graph TB
    A[Input: Generated Response] --> B[Extract Claims]

    B --> C[Check Against Sources]
    C --> D{All Claims<br/>Grounded?}

    D -->|No| E[Flag Hallucination]
    D -->|Yes| F[Verify Citations]

    F --> G{Citations<br/>Accurate?}
    G -->|No| H[Flag Citation Error]
    G -->|Yes| I[Calculate Confidence]

    E --> J[LLM Re-Generation]
    H --> J
    J --> B

    I --> K{Confidence}
    K -->|< 0.7| L[Add Disclaimer]
    K -->|0.7-0.85| M[Medium Confidence]
    K -->|> 0.85| N[High Confidence]

    L --> O[Output: Response + Warning]
    M --> P[Output: Response + Caveat]
    N --> Q[Output: Approved Response]

    style A fill:#e1f5e1
    style O fill:#ffe1e1
    style P fill:#fff4e1
    style Q fill:#e1f5e1
```

#### Pseudo Code

```python
def validate_response(state: ChatbotState) -> ChatbotState:
    """
    Validate synthesized response for faithfulness and accuracy.

    Returns:
        Updated state with validation_result and confidence_score
    """
    response = state["synthesized_response"]
    verses = state["retrieved_verses"]
    citations = state["citations"]

    # Step 1: Extract factual claims from response
    claims = extract_claims(response)

    # Step 2: Verify each claim against source verses
    grounded_claims = []
    hallucinated_claims = []

    for claim in claims:
        is_grounded, supporting_verse = verify_claim_against_sources(
            claim=claim,
            verses=verses
        )

        if is_grounded:
            grounded_claims.append({
                "claim": claim,
                "source": supporting_verse
            })
        else:
            hallucinated_claims.append(claim)

    # Step 3: Check citation accuracy
    citation_errors = verify_citations(citations, verses)

    # Step 4: Determine if response needs regeneration
    hallucination_ratio = len(hallucinated_claims) / len(claims) if claims else 0

    if hallucination_ratio > 0.2:  # >20% hallucinated
        # Regenerate with stricter prompt
        return {
            **state,
            "validation_result": {
                "status": "needs_regeneration",
                "hallucinated_claims": hallucinated_claims,
                "reason": "Too many ungrounded claims"
            },
            "should_regenerate": True
        }

    if len(citation_errors) > 2:
        return {
            **state,
            "validation_result": {
                "status": "needs_regeneration",
                "citation_errors": citation_errors,
                "reason": "Multiple citation errors"
            },
            "should_regenerate": True
        }

    # Step 5: Calculate confidence score
    confidence = calculate_confidence_score(
        grounded_ratio=1 - hallucination_ratio,
        citation_accuracy=1 - (len(citation_errors) / len(citations)),
        retrieval_confidence=state.get("classification_confidence", 0.8),
        verse_count=len(verses)
    )

    # Step 6: Determine output based on confidence
    if confidence >= 0.85:
        status = "approved"
        message = None
    elif confidence >= 0.70:
        status = "medium_confidence"
        message = (
            "Note: While this response is based on the Bhagavad Gita, "
            "some interpretations may vary among scholars."
        )
    else:
        status = "low_confidence"
        message = (
            "Disclaimer: I found relevant verses but am not fully confident "
            "in this synthesis. Please verify with original texts."
        )

    return {
        **state,
        "validation_result": {
            "status": status,
            "confidence_score": confidence,
            "grounded_claims": len(grounded_claims),
            "total_claims": len(claims),
            "hallucinated_claims": hallucinated_claims,
            "citation_errors": citation_errors
        },
        "confidence_score": confidence,
        "validation_message": message,
        "should_regenerate": False
    }

def extract_claims(response: str) -> List[str]:
    """
    Extract factual claims from response.

    Uses LLM to identify specific assertions that can be verified.
    """
    prompt = f"""
    Extract all factual claims from this Bhagavad Gita response.
    A claim is a specific statement that can be verified against source texts.

    Response:
    {response}

    List each claim separately. Format:
    1. [Claim text]
    2. [Claim text]
    ...
    """

    llm_output = llm.invoke(prompt)
    claims = parse_numbered_list(llm_output)

    return claims

def verify_claim_against_sources(claim: str, verses: List[Dict]) -> Tuple[bool, Optional[Dict]]:
    """
    Verify if claim is supported by any of the source verses.

    Returns:
        (is_grounded, supporting_verse)
    """
    # Build verification prompt
    verse_texts = "\n\n".join([
        f"Verse {v['chapter']}.{v['verse']}: {v['translation']['en']}\n"
        f"Commentary: {' '.join(c['text'] for c in v['commentaries'][:2])}"
        for v in verses
    ])

    prompt = f"""
    Verify if this claim is supported by the verses below.

    Claim: "{claim}"

    Source verses:
    {verse_texts}

    Is the claim:
    1. Directly stated or clearly implied by the verses? (GROUNDED)
    2. A reasonable inference from the verses? (GROUNDED)
    3. Not supported or contradicted by the verses? (NOT GROUNDED)

    Respond with JSON:
    {{"is_grounded": true/false, "reasoning": "...", "supporting_verse": "X.Y or null"}}
    """

    result = llm.invoke(prompt)

    if result["is_grounded"]:
        # Find the supporting verse
        supporting_verse = next(
            (v for v in verses
             if f"{v['chapter']}.{v['verse']}" == result["supporting_verse"]),
            None
        )
        return (True, supporting_verse)
    else:
        return (False, None)

def verify_citations(citations: List[str], verses: List[Dict]) -> List[Dict]:
    """
    Verify that all citations are accurate.

    Checks:
    1. Cited verse exists in retrieved verses
    2. Citation format is correct (BG X.Y)
    3. No missing citations for claims
    """
    errors = []

    # Get set of actual verse IDs
    actual_verses = {f"{v['chapter']}.{v['verse']}" for v in verses}

    for citation in citations:
        # Parse citation (e.g., "BG 2.47" -> "2.47")
        verse_id = citation.replace("BG", "").strip()

        if verse_id not in actual_verses:
            errors.append({
                "citation": citation,
                "error": "Cited verse not in retrieved sources",
                "severity": "high"
            })

    return errors

def calculate_confidence_score(
    grounded_ratio: float,
    citation_accuracy: float,
    retrieval_confidence: float,
    verse_count: int
) -> float:
    """
    Calculate overall confidence score.

    Factors:
    1. Grounding (50%): Are claims supported by sources?
    2. Citations (20%): Are references accurate?
    3. Retrieval (20%): Was initial retrieval confident?
    4. Coverage (10%): Do we have enough verses?
    """
    # Base score from grounding and citations
    base_score = (
        0.5 * grounded_ratio +
        0.2 * citation_accuracy +
        0.2 * retrieval_confidence
    )

    # Coverage bonus: more verses = higher confidence
    if verse_count >= 5:
        coverage_score = 1.0
    elif verse_count >= 3:
        coverage_score = 0.8
    elif verse_count >= 1:
        coverage_score = 0.6
    else:
        coverage_score = 0.0

    final_score = base_score + 0.1 * coverage_score

    # Clamp to [0, 1]
    return min(max(final_score, 0.0), 1.0)
```

#### Key Design Decisions

**Why LLM-based Validation?**
- Rule-based systems can't understand semantic grounding
- LLM can reason about whether claim is implied vs. fabricated
- Allows nuanced validation (directly stated vs. reasonable inference)

**Confidence Thresholds**:
- **≥0.85 (High)**: Approve without warning
- **0.70-0.85 (Medium)**: Approve with caveat
- **<0.70 (Low)**: Return with disclaimer
- **>20% hallucination**: Regenerate entirely

**Why Regeneration Loop?**
- First attempt might hallucinate
- Stricter prompt on second try reduces hallucinations
- Max 1 retry (avoid infinite loops)

**Citation Verification**:
- Every citation must map to retrieved verse
- Prevents "citation hallucination" (citing non-existent verses)
- Enables user trust and verification

**Multi-Factor Confidence**:
- Not just hallucination check
- Also considers retrieval quality, citation accuracy, coverage
- Holistic quality assessment

## LangGraph State Schema Design

### State Architecture Overview

LangGraph state management uses three schema types:
1. **Internal State**: Complete state with all keys (used by nodes)
2. **Input Schema**: Subset for graph entry (user query)
3. **Output Schema**: Subset for graph exit (final response)

### Complete State Schema

```python
from typing import TypedDict, Literal, Annotated, Optional, List, Dict
from operator import add
from langgraph.graph import StateGraph, END

class ChatbotState(TypedDict):
    """
    Complete internal state schema for Bhagavad Gita chatbot.

    This represents ALL data flowing through the LangGraph workflow.
    Each node reads from and writes to this shared state.
    """

    # ===== Input Layer (from user) =====
    query: str  # Original user query
    language: Literal["en", "hi"]  # Detected or specified language
    session_id: Optional[str]  # For conversation tracking

    # ===== Classification Layer =====
    query_type: Literal["verse_lookup", "thematic", "philosophical"]
    classification_confidence: float  # 0.0-1.0
    classification_reasoning: Optional[str]  # Why this classification?
    extracted_concepts: List[str]  # Key concepts from query (e.g., ["karma", "duty"])
    extracted_verse: Optional[Dict[str, int]]  # {"chapter": 2, "verse": 47}

    # ===== Retrieval Layer =====
    retrieved_verses: List[Dict]  # Verses with metadata and commentaries
    retrieval_method: Literal["direct_lookup", "semantic_search"]
    retrieval_stats: Optional[Dict]  # {"top_k": 5, "avg_similarity": 0.87}

    # ===== Synthesis Layer =====
    synthesized_response: str  # Generated response
    citations: List[str]  # ["BG 2.47", "BG 3.19"]
    synthesis_method: Literal["single_verse_format", "multi_verse_llm"]
    verse_count: int  # Number of verses used
    has_multiple_perspectives: bool  # Conflicting interpretations?

    # ===== Validation Layer =====
    validation_result: Dict  # Detailed validation info
    confidence_score: float  # 0.0-1.0
    validation_message: Optional[str]  # Warning/disclaimer if needed
    should_regenerate: bool  # Trigger synthesis retry?
    hallucinated_claims: List[str]  # Detected hallucinations

    # ===== Output Layer =====
    final_response: str  # Formatted final response to user

    # ===== Context & History (using reducer) =====
    conversation_history: Annotated[List[Dict], add]  # Append-only history

    # ===== Error Handling =====
    error: Optional[str]  # Error message if something fails
    retry_count: int  # Track regeneration attempts


class InputSchema(TypedDict):
    """
    Input schema: What the graph receives from user/API.
    Minimal required fields to start the workflow.
    """
    query: str
    language: Optional[Literal["en", "hi"]]  # Default: "en"
    session_id: Optional[str]


class OutputSchema(TypedDict):
    """
    Output schema: What the graph returns to user/API.
    Clean, user-facing response.
    """
    response: str  # The final_response field
    confidence: float  # confidence_score
    citations: List[str]
    query_type: str  # For analytics
    validation_message: Optional[str]  # Warning if present
```

### State Reducers Explained

**Why use `Annotated[List[Dict], add]` for conversation_history?**

```python
# Without reducer (DEFAULT behavior - overwrites):
# Initial state: {"conversation_history": [{"turn": 1, "query": "What is karma?"}]}
# Node updates: {"conversation_history": [{"turn": 2, "query": "Tell me more"}]}
# Result: conversation_history = [{"turn": 2, "query": "Tell me more"}]  # Lost turn 1!

# With add reducer (APPEND behavior):
# Initial state: {"conversation_history": [{"turn": 1, "query": "What is karma?"}]}
# Node updates: {"conversation_history": [{"turn": 2, "query": "Tell me more"}]}
# Result: conversation_history = [
#     {"turn": 1, "query": "What is karma?"},
#     {"turn": 2, "query": "Tell me more"}
# ]  # Preserves all history!
```

**Custom Reducer for Error Accumulation:**

```python
from typing import TypedDict, Annotated

def accumulate_errors(existing: List[str], new: List[str]) -> List[str]:
    """Custom reducer to collect unique errors."""
    return list(set(existing + new))

class ChatbotState(TypedDict):
    # ... other fields ...
    error_log: Annotated[List[str], accumulate_errors]  # Collects all errors
```

### LangGraph Workflow Definition

```python
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

# Initialize graph with state schema
workflow = StateGraph(ChatbotState)

# ===== Node Definitions =====

def classify_node(state: ChatbotState) -> ChatbotState:
    """Classify query type."""
    result = classify_query(state["query"], state)
    return result  # Returns updated state dict

def retrieve_node(state: ChatbotState) -> ChatbotState:
    """Retrieve relevant verses."""
    return retrieve_data(state)

def synthesize_node(state: ChatbotState) -> ChatbotState:
    """Generate response."""
    return synthesize_response(state)

def validate_node(state: ChatbotState) -> ChatbotState:
    """Validate response."""
    return validate_response(state)

def format_node(state: ChatbotState) -> ChatbotState:
    """Format final output."""
    return {
        **state,
        "final_response": format_final_response(
            response=state["synthesized_response"],
            citations=state["citations"],
            validation_message=state.get("validation_message")
        )
    }

# ===== Add Nodes =====
workflow.add_node("classify", classify_node)
workflow.add_node("retrieve", retrieve_node)
workflow.add_node("synthesize", synthesize_node)
workflow.add_node("validate", validate_node)
workflow.add_node("format", format_node)

# ===== Add Edges =====

# Linear flow
workflow.set_entry_point("classify")
workflow.add_edge("classify", "retrieve")
workflow.add_edge("retrieve", "synthesize")
workflow.add_edge("synthesize", "validate")

# Conditional routing from validator
def should_approve(state: ChatbotState) -> str:
    """
    Decide next step after validation.

    Returns:
        "approve": Go to format node
        "regenerate": Go back to synthesize (retry once)
        "low_confidence": Go to format with warning
    """
    if state["should_regenerate"] and state.get("retry_count", 0) < 1:
        return "regenerate"
    elif state["confidence_score"] >= 0.70:
        return "approve"
    else:
        return "low_confidence"

workflow.add_conditional_edges(
    "validate",
    should_approve,
    {
        "approve": "format",
        "regenerate": "synthesize",  # Retry synthesis
        "low_confidence": "format"   # Proceed with warning
    }
)

workflow.add_edge("format", END)

# ===== Compile with Checkpointing =====
memory = MemorySaver()  # For conversation persistence
app = workflow.compile(checkpointer=memory)
```

### Usage Example

```python
# Example 1: Simple verse lookup
input_state = {
    "query": "Show me BG 2.47",
    "language": "en"
}

# Run workflow
result = app.invoke(input_state)

print(result["final_response"])
# Output:
# **2.47**
# कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।
# ...

# Example 2: Philosophical query with conversation
config = {"configurable": {"thread_id": "user123"}}  # Session tracking

turn_1 = app.invoke(
    {"query": "How do I deal with failure?", "language": "en"},
    config=config
)

print(turn_1["query_type"])  # "philosophical"
print(turn_1["confidence_score"])  # 0.87

# Follow-up in same conversation
turn_2 = app.invoke(
    {"query": "Can you explain more about detachment?"},
    config=config
)

# Conversation history is preserved via reducer
print(turn_2["conversation_history"])
# [
#   {"turn": 1, "query": "How do I deal with failure?", ...},
#   {"turn": 2, "query": "Can you explain more about detachment?", ...}
# ]
```

### State Access Patterns by Node

| Node | Reads From | Writes To |
|------|-----------|-----------|
| **Classify** | `query`, `language` | `query_type`, `classification_confidence`, `extracted_concepts` |
| **Retrieve** | `query`, `query_type`, `language`, `extracted_verse` | `retrieved_verses`, `retrieval_method`, `retrieval_stats` |
| **Synthesize** | `query`, `query_type`, `retrieved_verses` | `synthesized_response`, `citations`, `verse_count` |
| **Validate** | `synthesized_response`, `citations`, `retrieved_verses` | `validation_result`, `confidence_score`, `should_regenerate` |
| **Format** | `synthesized_response`, `citations`, `validation_message` | `final_response` |

### Best Practices for State Management

1. **Immutability**: Nodes return new state dicts, don't mutate input
   ```python
   # ❌ BAD: Mutates state
   def bad_node(state):
       state["foo"] = "bar"
       return state

   # ✅ GOOD: Returns new state
   def good_node(state):
       return {**state, "foo": "bar"}
   ```

2. **Minimal Updates**: Only return fields you're updating
   ```python
   # ❌ BAD: Returns entire state even if only updating one field
   def bad_node(state):
       return {**state, "foo": "bar", "baz": state["baz"], ...}

   # ✅ GOOD: Only return what changed
   def good_node(state):
       return {"foo": "bar"}
   ```

3. **Type Safety**: Use TypedDict for auto-completion and type checking
   ```python
   # IDE will autocomplete state keys
   def typed_node(state: ChatbotState) -> ChatbotState:
       query = state["query"]  # ✅ Type-safe
       # state["typo"]  # ❌ Type error caught by mypy
       return {"query_type": "thematic"}
   ```

4. **Error Handling**: Always include error fields
   ```python
   def safe_node(state: ChatbotState) -> ChatbotState:
       try:
           result = risky_operation()
           return {"retrieved_verses": result}
       except Exception as e:
           return {"error": str(e), "retrieved_verses": []}
   ```

5. **Use Reducers for Collections**: Append-only lists need reducers
   ```python
   # For conversation history, error logs, citations
   conversation_history: Annotated[List[Dict], add]
   ```

## Performance Targets

| Agent | Target Latency | Max Latency |
|-------|---------------|-------------|
| Classifier | <0.5s | 1s |
| Retrieval | <1s | 2s |
| Synthesis | <3s | 5s |
| Validator | <1s | 2s |
| **Total** | **<5s** | **10s** |

## Error Handling Strategy

```mermaid
graph LR
    A[Error Detected] --> B{Error Type}

    B -->|Parsing Error| C[Log & Skip Document]
    B -->|Embedding Error| D[Retry with Backoff]
    B -->|DB Error| E[Fallback to Cache]
    B -->|LLM Error| F[Use Default Response]
    B -->|Validation Failure| G[Flag for Review]

    C --> H[Continue Processing]
    D --> I{Retry Count}
    I -->|< 3| D
    I -->|≥ 3| J[Use Alternative Model]

    E --> K[Notify User: Degraded Mode]
    F --> K
    G --> L[Human-in-Loop Review]

    H --> M[Success]
    J --> M
    K --> M
    L --> M

    style A fill:#ffe1e1
    style M fill:#e1f5e1
```

## Chainlit Development Testing Interface

**Status**: ✅ **IMPLEMENTED** (Task 2.3 completed 2025-10-13)

### Overview

The Chainlit UI provides a development testing interface for visualizing and debugging the LangGraph multi-agent workflow. It is **not intended for production use** but serves as a powerful tool for:

- Real-time agent execution visualization
- Performance metrics monitoring
- Query response debugging
- Session-level analytics
- Development workflow testing

**Key Design Decision**: Uses a mock workflow that simulates the real LangGraph agents without requiring LangGraph deployment. This enables rapid development and testing of UI features independently from backend implementation.

### Architecture

```mermaid
graph TB
    subgraph "Chainlit UI Layer"
        User[User] --> ChatInterface[Chainlit Chat Interface]
        ChatInterface --> SessionManager[Session Manager]
        SessionManager --> MessageHandler[@on_message Handler]
    end

    subgraph "Mock Workflow Layer"
        MessageHandler --> MockWorkflow[Mock Workflow]
        MockWorkflow --> SimClassifier[Simulated Classifier<br/>Pattern Matching]
        SimClassifier --> SimRouter[Simulated Router]
        SimRouter --> SimRetrieval[Simulated Retrieval<br/>Mock Verses]
        SimRetrieval --> SimSynthesis[Simulated Synthesis<br/>Template Response]
        SimSynthesis --> SimValidator[Simulated Validator<br/>Random Scores]
    end

    subgraph "Metrics Collection"
        SimClassifier --> TimingTracker[Timing Tracker]
        SimRetrieval --> TimingTracker
        SimSynthesis --> TimingTracker
        SimValidator --> TimingTracker

        TimingTracker --> MetricsState[Metrics State<br/>_metrics field]

        SimClassifier --> ConfidenceTracker[Confidence Tracker]
        SimRetrieval --> ConfidenceTracker
        SimSynthesis --> ConfidenceTracker
        SimValidator --> ConfidenceTracker

        ConfidenceTracker --> MetricsState

        SimSynthesis --> TokenTracker[Token Usage Tracker]
        TokenTracker --> MetricsState

        SimRetrieval --> CacheTracker[Cache Status Tracker]
        CacheTracker --> MetricsState
    end

    subgraph "Task 2.3: Performance Monitoring"
        MetricsState --> PerformanceAlert[Performance Alert<br/>check_performance_alert]
        PerformanceAlert --> AlertDisplay{Is Slow?<br/>>10s}
        AlertDisplay -->|Yes| SlowAlert[⚠️ Display Alert<br/>Show Slowest Agent]
        AlertDisplay -->|No| NoAlert[✓ Within Threshold]
    end

    subgraph "Task 2.3: Source Attribution"
        SimRetrieval --> VerseData[Retrieved Verses]
        VerseData --> SourceCounter[calculate_source_counts]
        SourceCounter --> SourceDisplay[Display:<br/>- Unique Verses<br/>- Total Chunks<br/>- By Author]
    end

    subgraph "Task 2.3: Quality Indicators"
        VerseData --> SimilarityExtractor[extract_similarity_scores]
        SimilarityExtractor --> SimilarityStats[calculate_similarity_stats]
        SimilarityStats --> SimilarityFormatter[format_similarity_score]
        SimilarityFormatter --> SimilarityDisplay[Display:<br/>🟢 High ≥85%<br/>🟡 Medium ≥70%<br/>🔴 Low <70%]
    end

    subgraph "Task 2.3: Session Dashboard"
        MetricsState --> SessionData[Session Data List]
        SessionData --> SessionAggregator[aggregate_session_metrics]
        SessionAggregator --> Dashboard[Real-Time Dashboard]
        Dashboard --> DashboardDisplay[Display:<br/>- Total Queries<br/>- Avg Response Time<br/>- Total Tokens<br/>- Slow Query Count]
    end

    subgraph "Task 2.3: Metrics Export"
        SessionData --> ExportTrigger[Export Trigger]
        ExportTrigger --> MetricsExporter[export_session_metrics]
        MetricsExporter --> JSONFile[JSON File<br/>session_metrics_TIMESTAMP.json]
    end

    SlowAlert --> ResponseBuilder[Response Builder]
    NoAlert --> ResponseBuilder
    SourceDisplay --> ResponseBuilder
    SimilarityDisplay --> ResponseBuilder

    ResponseBuilder --> FinalResponse[Final Response Message]
    FinalResponse --> ChatInterface

    Dashboard --> DashboardMessage[Dashboard Message<br/>Updated in Real-Time]
    DashboardMessage --> ChatInterface

    style ChatInterface fill:#e1f5e1
    style MockWorkflow fill:#fff4e1
    style MetricsState fill:#e1e1e1
    style Dashboard fill:#e1f0ff
    style SlowAlert fill:#ffe1e1
    style JSONFile fill:#f0e1ff
```

### Real-Time Streaming Architecture

```mermaid
sequenceDiagram
    participant User
    participant Chainlit as Chainlit UI
    participant Workflow as Mock Workflow
    participant Metrics as Metrics Collector
    participant Dashboard as Dashboard

    User->>Chainlit: Submit Query
    Chainlit->>Workflow: run_mock_workflow(query)

    Note over Workflow: Agent Steps with Streaming

    Workflow->>Chainlit: Step: Classifier
    Chainlit->>User: 📋 Classifying query...
    Workflow->>Metrics: Record timing + confidence

    Workflow->>Chainlit: Step: Retrieval
    Chainlit->>User: 🔍 Retrieving verses...
    Workflow->>Metrics: Record timing + verses

    Workflow->>Chainlit: Step: Synthesis
    Chainlit->>User: ✍️ Synthesizing response...
    Workflow->>Metrics: Record timing + tokens

    Workflow->>Chainlit: Step: Validator
    Chainlit->>User: ✅ Validating faithfulness...
    Workflow->>Metrics: Record timing + confidence

    Workflow-->>Chainlit: Complete State

    Note over Chainlit,Metrics: Task 2.3 Processing

    Chainlit->>Metrics: check_performance_alert(state)
    Metrics-->>Chainlit: Alert Result

    alt Is Slow (>10s)
        Chainlit->>User: ⚠️ Performance Alert
    end

    Chainlit->>Metrics: calculate_source_counts(verses)
    Metrics-->>Chainlit: Source Breakdown

    Chainlit->>Metrics: calculate_similarity_stats(verses)
    Metrics-->>Chainlit: Similarity Stats

    Chainlit->>User: 📖 Final Response with Metadata

    Chainlit->>Dashboard: aggregate_session_metrics(all_queries)
    Dashboard-->>Chainlit: Updated Metrics

    Chainlit->>User: 📊 Dashboard Update
```

### Task 2.3 Features Implementation

#### 1. Performance Alert System

**Location**: `src/bhagavad_gita_chatbot/ui/workflow.py:301-344`

**Function**: `check_performance_alert(state: dict, threshold: float = 10.0) -> dict`

**Features**:
- Detects queries exceeding 10-second threshold
- Identifies slowest agent in workflow
- Displays warning message with bottleneck information

**UI Integration** (`workflow.py:906-917`):
```python
alert = check_performance_alert(state)
if alert["is_slow"]:
    alert_msg_content = f"""⚠️ **Performance Alert**
{alert['message']}
**Slowest Agent**: {alert.get('slowest_agent', 'N/A')} ({alert.get('slowest_time', 0):.2f}s)
Consider optimizing the bottleneck or checking for issues."""
    await cl.Message(content=alert_msg_content).send()
```

**Example Output**:
```
⚠️ Performance Alert
Query exceeded performance threshold (12.3s > 10.0s)
Slowest Agent: retrieval (8.5s)
Consider optimizing the bottleneck or checking for issues.
```

#### 2. Source Attribution System

**Location**: `src/bhagavad_gita_chatbot/ui/workflow.py:357-400`

**Function**: `calculate_source_counts(verses: list) -> dict`

**Features**:
- Counts unique verses (by chapter.verse tuple)
- Tracks total chunks retrieved
- Groups commentaries by author
- Calculates total unique authors

**UI Integration** (`app.py:103-113`):
```python
source_counts = calculate_source_counts(retrieved_verses)
response_parts.append(f"  - **Unique Verses**: {source_counts['unique_verses']}\n")
response_parts.append(f"  - **Total Chunks**: {source_counts['total_chunks']}\n")

if source_counts['by_author']:
    author_list = [f"{count} from {author}"
                   for author, count in source_counts['by_author'].items()]
    response_parts.append(f"  - **Commentaries**: {', '.join(author_list)}\n")
```

**Example Output**:
```
- Verses Retrieved: 5
  - Unique Verses: 3
  - Total Chunks: 5
  - Commentaries: 2 from Shankaracharya, 2 from Ramanuja, 1 from Swami Sivananda
```

#### 3. Similarity Score Display

**Location**: `src/bhagavad_gita_chatbot/ui/workflow.py:403-492`

**Functions**:
- `extract_similarity_scores(verses: list) -> list`
- `calculate_similarity_stats(verses: list) -> dict`
- `format_similarity_score(score: float) -> str`

**Features**:
- Extracts similarity scores from retrieved verses
- Calculates average, min, max, and high-confidence count
- Formats scores with color-coded confidence indicators:
  - 🟢 High: ≥85%
  - 🟡 Medium: ≥70%
  - 🔴 Low: <70%

**UI Integration** (`app.py:135-140`):
```python
sim_stats = calculate_similarity_stats(retrieved_verses)
response_parts.append(f"\n**Similarity Scores**:\n")
response_parts.append(f"- **Average**: {format_similarity_score(sim_stats['avg'])}\n")
response_parts.append(f"- **Range**: {format_similarity_score(sim_stats['min'])} - {format_similarity_score(sim_stats['max'])}\n")
response_parts.append(f"- **High Confidence**: {sim_stats['high_confidence_count']}/{len(retrieved_verses)} verses\n")
```

**Example Output**:
```
Similarity Scores:
- Average: 🟢 87%
- Range: 🟡 75% - 🟢 92%
- High Confidence: 3/5 verses
```

#### 4. Real-Time Metrics Dashboard

**Location**: `src/bhagavad_gita_chatbot/ui/workflow.py:231-296`

**Functions**:
- `aggregate_session_metrics(session_data: list) -> dict`
- `format_dashboard_message(metrics: dict, last_query: dict = None) -> str`

**Features**:
- Aggregates all queries in session
- Tracks: total queries, avg response time, total tokens, slow queries
- Updates in real-time after each query
- Shows last query metrics separately

**Dashboard Display**:
```markdown
# 📊 Session Metrics Dashboard

## Overall Statistics
- **Total Queries**: 15
- **Average Response Time**: 4.23s
- **Total Tokens Used**: 12,450
- ⚠️ **Slow Queries** (>10s): 2

## Last Query
- **Response Time**: 3.8s
- **Tokens**: 850
- **Embedding Cache**: ✅ Hit
- **Response Cache**: ❌ Miss
```

**Update Mechanism** (`app.py:220-223`):
```python
dashboard_msg_id = cl.user_session.get("dashboard_message_id")
if dashboard_msg_id:
    await cl.Message(content=dashboard_content, id=dashboard_msg_id).update()
```

#### 5. Metrics Export System

**Location**: `src/bhagavad_gita_chatbot/ui/workflow.py:495-549`

**Function**: `export_session_metrics(session_data: list, output_dir: str = "outputs") -> Path`

**Features**:
- Exports complete session metrics to JSON
- Timestamp-based filename: `session_metrics_2025-10-13T14-30-45.json`
- Includes summary + per-query details
- Stores all metrics categories: timing, tokens, cache, confidence

**Export Structure**:
```json
{
  "exported_at": "2025-10-13T14:30:45.123456",
  "session_id": "user_session_abc123",
  "summary": {
    "total_queries": 15,
    "avg_response_time": 4.23,
    "total_tokens": 12450,
    "slow_queries": 2
  },
  "queries": [
    {
      "query": "What is karma yoga?",
      "query_type": "thematic",
      "total_time": 3.8,
      "confidence_score": 0.92,
      "verse_count": 5,
      "metrics": {
        "timing": {"classifier": 0.5, "retrieval": 1.2, "synthesis": 1.8, "validator": 0.3},
        "tokens": {"classifier": {"prompt": 85, "completion": 45}, ...},
        "cache": {"embedding_cache_status": "hit", "response_cache_status": "miss"}
      }
    },
    ...
  ]
}
```

### Mock Workflow Design

**Location**: `src/bhagavad_gita_chatbot/ui/workflow.py:552-904`

**Purpose**: Simulate LangGraph agents without backend deployment

**Architecture**:

```python
async def run_mock_workflow(query: str) -> dict:
    """Simulates the complete LangGraph multi-agent workflow.

    Agents simulated:
    1. Classifier: Pattern matching for query type
    2. Router: Route based on classification
    3. Retrieval: Return mock verses with metadata
    4. Synthesis: Template-based response generation
    5. Validator: Calculate confidence scores

    Returns complete state with _metrics tracking.
    """
```

**State Schema** (matches real LangGraph state):
```python
{
    # Input
    "query": str,
    "language": "en" | "hi",

    # Classification
    "query_type": "verse_lookup" | "thematic" | "philosophical",
    "classification_confidence": float,

    # Retrieval
    "retrieved_verses": list[dict],
    "verse_count": int,

    # Synthesis
    "response_text": str,
    "citations": list[str],

    # Validation
    "confidence_score": float,

    # Timing
    "total_time": float,

    # Metrics (Task 2.3)
    "_metrics": {
        "timing": {"classifier": 0.5, "router": 0.2, "retrieval": 1.2, ...},
        "tokens": {"classifier": {"prompt": 85, "completion": 45}, ...},
        "cache": {"embedding_cache_status": "hit", ...}
    }
}
```

**Agent Streaming** (`workflow.py:622-842`):

Each agent step creates a Chainlit step for visualization:

```python
async with cl.Step(name="Classifier Agent", type="tool") as step:
    step.output = f"**Query Type**: {query_type}\n**Confidence**: {confidence:.0%}"
    await asyncio.sleep(agent_delay)  # Simulate processing
```

### Session Management

**Location**: `src/bhagavad_gita_chatbot/ui/app.py`

**Session State Variables**:
```python
# Initialization (@on_chat_start)
cl.user_session.set("message_count", 0)
cl.user_session.set("session_id", cl.user_session.get("id"))
cl.user_session.set("query_history", [])        # For cache simulation
cl.user_session.set("session_data", [])         # For dashboard aggregation
cl.user_session.set("dashboard_message_id", msg.id)  # For dashboard updates
```

**Query Tracking**:
```python
# After each query (@on_message)
session_data = cl.user_session.get("session_data", [])
session_data.append(state)  # Complete state with metrics
cl.user_session.set("session_data", session_data)
```

### Environment Configuration

**Control Variable**: `ENABLE_CHAINLIT`

**Location**: `src/bhagavad_gita_chatbot/ui/app.py:252-259`

```python
def is_chainlit_enabled() -> bool:
    """Check if Chainlit UI is enabled via environment variable.

    Returns:
        True if Chainlit is enabled, False otherwise.
    """
    return os.getenv("ENABLE_CHAINLIT", "true").lower() in ("true", "1", "yes")
```

**Usage**:
```bash
# Enable (default)
ENABLE_CHAINLIT=true chainlit run src/bhagavad_gita_chatbot/ui/app.py

# Disable
ENABLE_CHAINLIT=false python -m bhagavad_gita_chatbot.main
```

### Test Coverage

**Location**: `tests/test_chainlit_ui.py`

**Total Tests**: 31 tests across 5 categories

1. **Basic Setup Tests** (9 tests):
   - Import validation
   - Handler existence
   - Environment flag handling

2. **Performance Alert Tests** (6 tests):
   - Slow query detection (>10s)
   - Fast query handling
   - Slowest agent identification
   - Missing data handling
   - Input validation (TypeError, ValueError)

3. **Source Counts Tests** (5 tests):
   - Verse counting (unique vs. total)
   - Commentary grouping by author
   - Empty list handling
   - Type validation
   - Missing author field handling

4. **Similarity Scores Tests** (4 tests):
   - Score extraction
   - Statistics calculation
   - Formatting with confidence indicators
   - Input validation

5. **Metrics Export Tests** (3 tests):
   - JSON file creation
   - Complete metrics inclusion
   - Timestamp filename generation

**Test Results**: ✅ All 31 tests passing

### File Structure

```
src/bhagavad_gita_chatbot/ui/
├── __init__.py
├── app.py              # Main Chainlit application
│   ├── @on_chat_start    # Session initialization
│   ├── @on_message       # Query handling
│   ├── @on_chat_end      # Cleanup
│   └── @on_settings_update
└── workflow.py         # Mock workflow + metrics functions
    ├── run_mock_workflow()           # Main workflow simulation
    ├── check_performance_alert()     # Task 2.3.1
    ├── calculate_source_counts()     # Task 2.3.2
    ├── extract_similarity_scores()   # Task 2.3.3
    ├── calculate_similarity_stats()  # Task 2.3.3
    ├── format_similarity_score()     # Task 2.3.3
    ├── export_session_metrics()      # Task 2.3.4
    ├── aggregate_session_metrics()   # Dashboard
    └── format_dashboard_message()    # Dashboard

.chainlit/
├── config.toml         # Chainlit configuration
└── translations/       # i18n support (future)

tests/
├── test_chainlit_ui.py         # UI + metrics tests (31 tests)
└── test_chainlit_workflow.py   # Workflow simulation tests
```

### Production vs. Development

| Aspect | Development (Chainlit) | Production (Planned) |
|--------|----------------------|---------------------|
| **Workflow** | Mock simulation | Real LangGraph |
| **Agents** | Template-based | LLM-powered |
| **Data** | Mock verses | Real vector DB |
| **Streaming** | Simulated delays | Real agent execution |
| **Metrics** | Full tracking | Subset (performance-critical) |
| **Purpose** | Testing, debugging, visualization | User-facing queries |
| **Deployment** | Local only | Cloud + load balancing |

### Limitations & Disclaimers

**Explicitly stated in UI** (`app.py:39-41`):
```markdown
**⚠️ NOTICE: This is a development testing interface. Not production-ready.**
```

**Known Limitations**:
1. Mock workflow doesn't connect to real LangGraph
2. Retrieved verses are simulated (not from vector DB)
3. Similarity scores are randomly generated
4. Token counts are estimates
5. Cache status is simulated based on query history
6. No authentication or rate limiting
7. Single-user session management
8. No data persistence beyond session

**Future Enhancements** (out of scope for Task 2.3):
- Real LangGraph integration toggle
- Multi-user session management
- Persistent metrics storage
- Export to CSV/Markdown formats
- A/B testing interface
- Custom theme support
- Advanced filtering and search

### Related Documentation

- **Implementation**: Task 2.3 in `tasks/0001-subtasks-bhagavad-gita-chatbot.md`
- **Code Review**: Grade A+ (2025-10-13)
- **Reflection**: `analysis/reflection-current-session-2025-10-12.md`
- **Test Coverage**: 31 tests, 100% pass rate
- **Commit**: `08b0856` (2025-10-13)

---

**Document Version**: 1.0
**Created**: 2025-10-06
**Related**: Tasks 3.0-6.0 in `0001-subtasks-bhagavad-gita-chatbot.md`
