# Agents Module

Multi-agent orchestration for the Bhagavad Gita Chatbot using LangGraph.

## Overview

This module implements the agent architecture for intelligent query handling:
- **Query Classifier**: Categorizes queries (verse lookup, thematic, philosophical)
- **Router**: Routes queries to appropriate retrieval strategies
- **Retrieval Agent**: Fetches relevant verses and commentaries
- **Synthesis Agent**: Generates coherent responses
- **Validator Agent**: Ensures faithfulness to source texts

## Implemented Agents

### ✅ Query Classifier (Implemented)

**Status**: Production-ready

**Location**: `classifier.py`

**Purpose**: Two-stage classification system (regex + LLM fallback)

**Performance**:
- Regex: <1ms (target: <100ms) ✅
- LLM fallback: <1.5s (target: <2s) ✅
- Accuracy: ≥90% ✅

**Usage**:
```python
from bhagavad_gita_chatbot.agents import QueryClassifier

classifier = QueryClassifier()
result = classifier.classify("Show me chapter 2 verse 47")
# result.query_type = "verse_lookup"
# result.confidence = 1.0
```

### 🔄 Router (Planned)

**Status**: Next priority

**Purpose**: Route queries to appropriate retrieval strategies based on classification

**Planned Features**:
- Verse lookup → Exact retrieval
- Thematic → Semantic search
- Philosophical → Multi-verse synthesis

### ✅ Retrieval Agent (Implemented)

**Status**: Production-ready (Task 4.0 complete)

**Location**: `retrieval.py`

**Purpose**: Semantic search and exact verse lookup from vector database (30,614 embeddings)

**Features**:
- **Exact verse lookup**: Parse "BG 2.47", "Chapter 3 Verse 5" formats
- **Semantic search**: Query 30,614 embeddings for thematic queries
- **Query type handling**:
  - `verse_lookup`: Return 1 exact verse
  - `thematic`: Return 3-5 relevant verses
  - `philosophical`: Return 2-3 highly relevant verses
- **Cross-lingual retrieval**: Hindi ↔ English queries
- **Confidence scoring**: Filter by similarity threshold (default: 0.7)

**Performance**:
- Search time: <300ms (development), target <100ms (production)
- Similarity scores: 81-84% for relevant results
- Schema compliance: 100% (returns `list[VerseData]`)

**Usage**:
```python
from bhagavad_gita_chatbot.agents import RetrievalAgent

agent = RetrievalAgent()

# Exact verse lookup
verses = agent.retrieve(
    query="BG 2.47",
    query_type="verse_lookup",
    top_k=5
)

# Thematic search
verses = agent.retrieve(
    query="What is karma yoga?",
    query_type="thematic",
    top_k=5,
    similarity_threshold=0.75
)

# Cross-lingual (Hindi query)
verses = agent.retrieve(
    query="कर्म योग क्या है?",
    query_type="thematic",
    top_k=3
)
```

### 🔄 Synthesis Agent (Planned)

**Purpose**: Generate coherent responses from multiple sources

### 🔄 Validator Agent (Planned)

**Purpose**: Ensure response faithfulness and detect hallucinations

## Models

### QueryClassification

Pydantic model for structured classification output.

**Fields**:
- `query_type`: Literal["verse_lookup", "thematic", "philosophical"]
- `confidence`: float (0.0-1.0)
- `reasoning`: str
- `patterns_matched`: List[str]

## Testing

**Test files**:
- `tests/test_classifier.py` - Query classification tests (18 tests)
- `tests/test_agents/test_retrieval.py` - Retrieval agent tests (14 tests)

**Coverage**: 32 tests total, ≥90% coverage

```bash
# Run all agent tests
pytest tests/test_classifier.py tests/test_agents/test_retrieval.py -v

# Run with coverage
pytest tests/test_agents/ --cov=src/bhagavad_gita_chatbot/agents

# Run specific agent tests
pytest tests/test_agents/test_retrieval.py -v  # Retrieval agent only
pytest tests/test_classifier.py -v             # Classifier only
```

## Architecture

The agents module follows LangGraph's multi-agent pattern:

1. **Input**: User query (raw text)
2. **Classification**: Determine query type and confidence
3. **Routing**: Select retrieval strategy
4. **Retrieval**: Fetch relevant content
5. **Synthesis**: Generate response
6. **Validation**: Check faithfulness
7. **Output**: Final response with citations

## Related Documentation

- [API Reference](../../../docs/api-reference.md#agents-module)
- [Developer Guide](../../../docs/developer-guide.md)
- [Architecture Diagram](../../../analysis/diagrams/agent-architecture.md)
- [Usage Examples](../../../docs/examples/query-classification-example.py)

---

**Last Updated**: 2025-10-14 (Task 4.0: Retrieval Agent complete)
