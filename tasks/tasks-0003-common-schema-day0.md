# Task List: Common Schema Definition (Day 0 Pre-Flight)

**Parent PRD**: 0001-prd-bhagavad-gita-chatbot.md, 0002-prd-chainlit-langgraph-integration.md
**Duration**: 1-2 hours
**Goal**: Define shared TypedDicts to prevent schema mismatch between parallel subagents
**Critical**: BLOCKS both Task Lists 0004 and 0005 - must complete first
**Status**: Ready for execution

---

## Relevant Files

### New Files to Create

- `src/bhagavad_gita_chatbot/core/types.py` - Shared type definitions (FROZEN after Day 0)
- `tests/test_types.py` - Type validation tests

### Notes

- **FROZEN SCHEMA Protocol**: After Day 0 completion, this schema is FROZEN
  - No modifications without explicit team agreement
  - Both subagents READ ONLY (import and use, do not modify)
  - Any schema change requires both subagents to pause and coordinate
- **Type Hints Required**: All TypedDicts must have explicit types (no `Any`)
- **Documentation Required**: Comprehensive docstrings with usage examples
- **Test Coverage**: 100% of defined types must have validation tests
- **Defensive Coding**: Include field descriptions, type constraints, examples

---

## Tasks

- [ ] **1.0 Define Shared Type System** (1-2 hours)
  - [ ] 1.1 Create `src/bhagavad_gita_chatbot/core/types.py` with imports
    - [ ] Import `TypedDict`, `Literal` from `typing`
    - [ ] Import `NotRequired` for optional fields (Python 3.11+)
    - [ ] Add module docstring explaining FROZEN SCHEMA protocol
  - [ ] 1.2 Define `VerseData` TypedDict
    ```python
    class VerseData(TypedDict):
        """Single verse or commentary chunk retrieved from vector database.

        Used by:
        - Retrieval Agent: Returns list[VerseData]
        - Chainlit UI: Displays verse information
        - Vector DB: Search results format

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
                "metadata": {"keywords": ["karma", "duty"], "source": "verses"}
            }
        """
        chapter: int  # Chapter number (1-18)
        verse: int  # Verse number (1-78, varies by chapter)
        sanskrit: str  # Original Sanskrit text
        transliteration: str  # IAST transliteration
        english: str  # English translation
        hindi: str  # Hindi translation
        similarity: float  # Cosine similarity score (0.0-1.0)
        author: str  # Commentary author or "Original Verse"
        type: Literal["verse", "commentary"]  # Content type
        metadata: dict[str, Any]  # Additional metadata (keywords, source collection, etc.)
    ```
  - [ ] 1.3 Define `ClassificationResult` TypedDict
    ```python
    class ClassificationResult(TypedDict):
        """Query classification output from Classifier Agent.

        Used by:
        - Classifier Agent: Returns classification decision
        - Router: Routes based on query_type
        - Chainlit UI: Displays classification reasoning

        Example:
            {
                "query_type": "verse_lookup",
                "confidence": 0.95,
                "reasoning": "Query contains chapter/verse reference: 'BG 2.47'"
            }
        """
        query_type: Literal["verse_lookup", "thematic", "philosophical"]
        confidence: float  # Confidence score (0.0-1.0)
        reasoning: str  # Explanation of classification decision
    ```
  - [ ] 1.4 Define `AgentMetrics` TypedDict
    ```python
    class AgentMetrics(TypedDict):
        """Performance metrics for agent execution.

        Used by:
        - All agents: Return timing/token metrics
        - Chainlit UI: Display performance dashboard
        - Evaluation: Track performance over time

        Example:
            {
                "timing": {"classifier": 0.3, "retrieval": 0.5, "synthesis": 2.1, "validator": 0.4, "total": 3.3},
                "tokens": {"classifier": 150, "synthesis": 800, "validator": 200, "total": 1150},
                "cache": {"retrieval_cache": "hit", "synthesis_cache": "miss"},
                "confidence": {"retrieval": 0.92, "synthesis": 0.88, "validator": 0.95}
            }
        """
        timing: dict[str, float]  # Agent execution times in seconds
        tokens: dict[str, int]  # Token usage per agent
        cache: dict[str, Literal["hit", "miss"]]  # Cache hit/miss status
        confidence: dict[str, float]  # Confidence scores per agent
    ```
  - [ ] 1.5 Define `WorkflowState` TypedDict
    ```python
    class WorkflowState(TypedDict):
        """Complete workflow state passed between agents.

        Used by:
        - LangGraph: Workflow state management
        - All agents: Read/write workflow data
        - Chainlit UI: Display complete workflow state

        Example:
            {
                "query": "What is karma yoga?",
                "language": "en",
                "classification": {...},  # ClassificationResult
                "retrieved_verses": [...],  # list[VerseData]
                "final_response": "Karma yoga is the path of selfless action...",
                "total_time": 3.3,
                "_metrics": {...}  # AgentMetrics (internal, not displayed to user)
            }
        """
        query: str  # Original user query
        language: Literal["en", "hi"]  # Query/response language
        classification: ClassificationResult  # Classification results
        retrieved_verses: list[VerseData]  # Retrieved verses/commentaries
        final_response: str  # Synthesized response to user
        total_time: float  # Total workflow execution time (seconds)
        _metrics: AgentMetrics  # Internal metrics (prefix _ indicates internal use)
    ```
  - [ ] 1.6 Write type validation tests (`tests/test_types.py`)
    - [ ] `test_should_validate_verse_data_structure()`
      - Create valid `VerseData` instance
      - Verify all required fields present
      - Verify field types correct
    - [ ] `test_should_validate_classification_result_structure()`
      - Create valid `ClassificationResult` instance
      - Verify query_type is valid Literal
      - Verify confidence in range 0.0-1.0
    - [ ] `test_should_validate_agent_metrics_structure()`
      - Create valid `AgentMetrics` instance
      - Verify timing dictionary format
      - Verify tokens dictionary format
    - [ ] `test_should_validate_workflow_state_structure()`
      - Create valid `WorkflowState` instance
      - Verify language is valid Literal
      - Verify nested TypedDicts (classification, retrieved_verses)
    - [ ] `test_should_reject_invalid_query_type()`
      - Test invalid query_type raises error
    - [ ] `test_should_reject_invalid_language()`
      - Test invalid language raises error
  - [ ] 1.7 Add comprehensive docstrings with usage examples
    - [ ] Module-level docstring explaining FROZEN SCHEMA
    - [ ] Each TypedDict has docstring with:
      - Purpose and usage
      - Example data structure
      - Fields used by which components
  - [ ] 1.8 Run tests to validate structure
    ```bash
    pytest tests/test_types.py -v
    ```
  - [ ] 1.9 Run type checker to verify definitions
    ```bash
    mypy src/bhagavad_gita_chatbot/core/types.py
    ```
  - [ ] 1.10 Run Ruff to verify code quality
    ```bash
    ruff check src/bhagavad_gita_chatbot/core/types.py
    ```
  - [ ] 1.11 Commit with "FROZEN SCHEMA" message
    ```bash
    git add src/bhagavad_gita_chatbot/core/types.py tests/test_types.py
    git commit -m "feat: define shared type system for parallel execution" \
      -m "FROZEN SCHEMA - Do not modify without team agreement" \
      -m "" \
      -m "Defines shared TypedDicts:" \
      -m "- VerseData: Vector DB search results format" \
      -m "- ClassificationResult: Query classification output" \
      -m "- AgentMetrics: Performance tracking structure" \
      -m "- WorkflowState: Complete workflow state" \
      -m "" \
      -m "Both subagents (Chainlit UI + Data Pipeline) READ ONLY" \
      -m "No schema changes allowed during parallel execution" \
      -m "" \
      -m "Related to Tasks 0004, 0005 (Parallel Execution)" \
      -m "" \
      -m "🤖 Generated with [Claude Code](https://claude.com/claude-code)" \
      -m "" \
      -m "Co-Authored-By: Claude <noreply@anthropic.com>"
    ```
  - [ ] 1.12 Subagent 1 (Chainlit) acknowledges schema
    - [ ] Reads `core/types.py`
    - [ ] Confirms mock data will conform to schema
    - [ ] Commits to READ ONLY (no modifications)
    - [ ] Record acknowledgment: "Subagent 1 acknowledged - [timestamp]"
  - [ ] 1.13 Subagent 2 (Data Pipeline) acknowledges schema
    - [ ] Reads `core/types.py`
    - [ ] Confirms vector DB output will conform to `VerseData`
    - [ ] Commits to READ ONLY (no modifications)
    - [ ] Record acknowledgment: "Subagent 2 acknowledged - [timestamp]"

---

## Success Criteria

- ✅ All TypedDicts defined with explicit types (no `Any` in required fields)
- ✅ Documentation complete with usage examples in docstrings
- ✅ Tests validate structure and required fields (100% of types tested)
- ✅ Type checker passes: `mypy src/bhagavad_gita_chatbot/core/types.py`
- ✅ All tests pass: `pytest tests/test_types.py -v`
- ✅ 0 Ruff issues: `ruff check src/bhagavad_gita_chatbot/core/types.py`
- ✅ Schema frozen (commit message contains "FROZEN SCHEMA")
- ✅ Both subagents acknowledged (recorded in task list)
- ✅ Task marked complete: `[x] 1.0 Define Shared Type System`

---

## Dependencies

**Blocks**:
- Task List 0004 (Phase 1: Chainlit UI) - cannot start until schema defined
- Task List 0005 (Phase 2: Data Pipeline) - cannot start until schema defined

**Critical**: This is the FIRST task in parallel execution workflow. Must complete before launching subagents.

---

## Coordination Protocol

After completion:
1. **Announce** schema availability to both subagents
2. **Launch** parallel execution (Days 1-5)
3. **Monitor** for any schema change requests (escalate immediately if needed)

---

**Estimated Time**: 1-2 hours
**Priority**: HIGHEST (blocks everything)
**Status**: Ready to execute
