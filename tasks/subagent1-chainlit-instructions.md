# Subagent 1: Chainlit UI Developer - Instructions

**Role**: Chainlit Developer (UI/UX focus, frontend visualization)
**Duration**: 5 days (parallel execution)
**Task List**: `tasks-0004-phase1-chainlit-ui.md`
**Goal**: Build minimal Chainlit UI for visual LangGraph agent testing with mock workflows

---

## Prerequisites

Before starting, ensure:
- ✅ Task List 0003 (Common Schema) is **COMPLETE**
- ✅ `src/bhagavad_gita_chatbot/core/types.py` exists and is **FROZEN**
- ✅ You have acknowledged the schema (cannot modify it during execution)
- ✅ Subagent 2 (Data Pipeline) has also acknowledged schema

---

## Your Role & Responsibilities

### What You Own

**File Ownership** (you create/modify these ONLY):
```
src/bhagavad_gita_chatbot/ui/
├── __init__.py
├── app.py
└── mock_workflow.py

.chainlit/
└── config.toml

tests/
└── test_chainlit_ui.py
```

**Configuration Files** (you modify specific sections):
- `pyproject.toml` - Add `chainlit>=1.0.0` dependency ONLY
- `.env.example` - Add Chainlit UI flags ONLY (lines for `ENABLE_CHAINLIT_UI`, `CHAINLIT_PORT`)
- `.gitignore` - Add `.chainlit/.chainlit.toml`

### What You DON'T Own

**DO NOT modify these** (owned by Subagent 2):
```
src/bhagavad_gita_chatbot/embeddings/  ❌
src/bhagavad_gita_chatbot/vector_db/   ❌
tests/test_embed*.py                    ❌
tests/test_vector_db.py                 ❌
```

**DO NOT modify this** (shared, FROZEN):
```
src/bhagavad_gita_chatbot/core/types.py  ❌ READ ONLY
```

---

## Schema Contract (CRITICAL)

### You MUST Import Types From

```python
from bhagavad_gita_chatbot.core.types import (
    WorkflowState,      # Complete workflow state
    VerseData,          # Vector DB search results
    ClassificationResult,  # Query classification
    AgentMetrics        # Performance metrics
)
```

### Schema is FROZEN

- ✅ **READ ONLY**: Import and use types
- ❌ **DO NOT MODIFY**: `core/types.py` under any circumstances
- ⚠️ **Schema Change Request**: If you need schema changes, STOP and escalate to coordinator

### Mock Data Requirements

All mock data MUST conform to schema:

```python
# Example: Mock VerseData
mock_verse: VerseData = {
    "chapter": 2,
    "verse": 47,
    "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
    "transliteration": "karmaṇy-evādhikāras-te mā phaleṣu kadācana",
    "english": "Your right is to work only, but never to its fruits.",
    "hindi": "तुम्हारा अधिकार केवल कर्म में है, फल में नहीं।",
    "similarity": 0.92,
    "author": "Original Verse",
    "type": "verse",
    "metadata": {"keywords": ["karma", "duty"], "source": "verses"}
}

# Example: Mock ClassificationResult
mock_classification: ClassificationResult = {
    "query_type": "thematic",
    "confidence": 0.89,
    "reasoning": "Query contains keywords 'what is' indicating thematic question"
}

# Example: Mock WorkflowState
mock_state: WorkflowState = {
    "query": "What is karma yoga?",
    "language": "en",
    "classification": mock_classification,
    "retrieved_verses": [mock_verse],
    "final_response": "Karma yoga is the path of selfless action...",
    "total_time": 3.2,
    "_metrics": {
        "timing": {"classifier": 0.3, "retrieval": 0.5, "synthesis": 2.0, "validator": 0.4, "total": 3.2},
        "tokens": {"classifier": 150, "synthesis": 800, "validator": 200, "total": 1150},
        "cache": {"retrieval_cache": "miss", "synthesis_cache": "miss"},
        "confidence": {"retrieval": 0.92, "synthesis": 0.88, "validator": 0.95}
    }
}
```

**Type Checker Verification**:
```bash
mypy src/bhagavad_gita_chatbot/ui/
# Must pass with 0 errors
```

---

## Development Standards

### TDD (Test-Driven Development)

**Mandatory Cycle**: RED → GREEN → REFACTOR

```python
# 1. RED: Write failing test FIRST
def test_should_classify_thematic_when_what_is_query():
    classification = await mock_classifier_agent("What is karma yoga?")
    assert classification["query_type"] == "thematic"
    assert classification["confidence"] > 0.8

# 2. GREEN: Minimal code to pass
async def mock_classifier_agent(query: str) -> ClassificationResult:
    if "what is" in query.lower():
        return {"query_type": "thematic", "confidence": 0.85, "reasoning": "..."}
    # ...

# 3. REFACTOR: Add defensive coding
async def mock_classifier_agent(query: str) -> ClassificationResult:
    # Input validation
    if not query or not isinstance(query, str):
        raise ValueError("Query must be non-empty string")

    # Type hints already added
    # Error handling added
    # Logging added
```

### Type Hints (Required)

```python
# ✅ Correct
async def mock_classifier_agent(query: str) -> ClassificationResult:
    ...

# ❌ Wrong
async def mock_classifier_agent(query):
    ...
```

### Defensive Coding (Required)

```python
# Input validation
if not query or not isinstance(query, str):
    raise ValueError("Query must be non-empty string")

# Error handling
try:
    result = await run_mock_workflow(query)
except Exception as e:
    logger.error(f"Workflow failed: {e}")
    raise WorkflowError(f"Failed to execute workflow: {e}") from e

# Logging
logger.info(f"Executing mock workflow for query: {query[:50]}...")
```

### Test Naming Convention

```python
# Pattern: test_should_[result]_when_[condition]()

# ✅ Good
def test_should_classify_verse_lookup_when_bg_reference():
    ...

def test_should_retrieve_5_verses_when_thematic_query():
    ...

def test_should_raise_error_when_empty_query():
    ...

# ❌ Bad
def test_classifier():
    ...

def test_1():
    ...
```

---

## Quality Gates

### Before Any Commit

1. **Run tests**: All must pass
   ```bash
   pytest tests/test_chainlit_ui.py -v
   ```

2. **Check coverage**: Must be ≥90%
   ```bash
   pytest tests/test_chainlit_ui.py --cov=src/bhagavad_gita_chatbot/ui --cov-report=term-missing
   ```

3. **Run Ruff**: Must have 0 issues
   ```bash
   ruff check src/bhagavad_gita_chatbot/ui/
   ruff format src/bhagavad_gita_chatbot/ui/
   ```

4. **Type check**: Must pass
   ```bash
   mypy src/bhagavad_gita_chatbot/ui/
   ```

### Success Criteria (Day 5)

- ✅ Chainlit UI starts: `chainlit run src/bhagavad_gita_chatbot/ui/app.py`
- ✅ All 4 mock agents display (🔍 Classifier, 📚 Retrieval, ✍️ Synthesis, ✅ Validator)
- ✅ 5 sample queries execute successfully
- ✅ Mock data 100% conforms to schema (verified by mypy)
- ✅ Test coverage ≥90%
- ✅ All tests pass
- ✅ 0 Ruff issues

---

## Coordination Protocol

### Daily Sync (5 minutes)

**Schedule**: End of each day (Days 1-4)

**Agenda**:
1. Progress update (what's complete, what's blocked)
2. Any issues with schema usage?
3. Any file ownership conflicts?
4. Tomorrow's plan

**Format**: Quick Slack/Discord message or 5-min video call

### PR Schedule

**Your schedule**: Odd days (Days 1, 3, 5)
- Subagent 2 uses even days (Days 2, 4)
- This prevents merge conflicts and context switching

**When to submit PR**:
- Day 1 end: Setup complete (Task 1.0)
- Day 3 end: Mock agents partially complete
- Day 5 morning: All tasks complete

### Schema Change Requests

**If you need to modify schema**:
1. ⚠️ **STOP IMMEDIATELY** - do not modify `core/types.py`
2. Document what change you need and why
3. Escalate to project coordinator
4. Wait for coordinator to:
   - Pause both subagents
   - Review change request
   - Update schema if approved
   - Both subagents acknowledge new schema
   - Resume execution

**This is RARE** - schema is designed to cover all use cases.

---

## File Conflict Resolution

### If `pyproject.toml` conflict occurs

**Your section** (you can modify):
```toml
dependencies = [
    # ... existing dependencies ...
    "chainlit>=1.0.0",  # You add this line
]
```

**Subagent 2's section** (they add):
```toml
dependencies = [
    # ... existing dependencies ...
    "sentence-transformers>=2.2.0",  # They add this
    "chromadb>=0.4.0",                # They add this
]
```

**Resolution**: Simple merge - both additions are independent

### If `.env.example` conflict occurs

**Your section**:
```bash
# Chainlit Development UI
ENABLE_CHAINLIT_UI=true
CHAINLIT_PORT=8000
```

**Subagent 2's section**:
```bash
# Vector Database
CHROMA_PERSIST_DIR=./data/chroma
EMBEDDING_MODEL=intfloat/multilingual-e5-large
```

**Resolution**: Simple merge - both sections are independent

---

## Testing Guidelines

### Unit Tests (Required)

Test each mock agent independently:

```python
# tests/test_chainlit_ui.py

async def test_should_classify_verse_lookup_when_bg_reference():
    """Test classifier detects verse lookup queries."""
    query = "Show me BG 2.47"
    result = await mock_classifier_agent(query)

    assert result["query_type"] == "verse_lookup"
    assert result["confidence"] > 0.85
    assert "BG" in result["reasoning"]

async def test_should_retrieve_specific_verse_when_verse_lookup():
    """Test retrieval returns specific verse for lookup queries."""
    query = "BG 2.47"
    classification = {"query_type": "verse_lookup", "confidence": 0.95, "reasoning": "..."}
    results = await mock_retrieval_agent(query, classification)

    assert len(results) == 1
    assert results[0]["chapter"] == 2
    assert results[0]["verse"] == 47
    # Verify VerseData schema
    assert all(key in results[0] for key in ["sanskrit", "english", "hindi", "similarity"])
```

### Integration Tests (Required)

Test complete workflow:

```python
async def test_should_execute_full_workflow():
    """Test complete workflow execution."""
    query = "What is karma yoga?"
    state = await run_mock_workflow(query)

    # Verify WorkflowState schema
    assert state["query"] == query
    assert state["language"] == "en"
    assert "classification" in state
    assert "retrieved_verses" in state
    assert "final_response" in state
    assert state["total_time"] > 0
```

### Error Handling Tests (Required)

```python
async def test_should_handle_empty_query_gracefully():
    """Test error handling for invalid input."""
    with pytest.raises(ValueError, match="Query must be non-empty"):
        await run_mock_workflow("")

async def test_should_display_error_when_agent_fails():
    """Test error visualization in UI."""
    # Simulate agent failure
    # Verify error message displayed in Chainlit
```

### Running Tests

```bash
# Run all UI tests
pytest tests/test_chainlit_ui.py -v

# Run with coverage
pytest tests/test_chainlit_ui.py --cov=src/bhagavad_gita_chatbot/ui --cov-report=html

# Run specific test
pytest tests/test_chainlit_ui.py::test_should_classify_verse_lookup_when_bg_reference -v

# Watch mode (re-run on file changes)
pytest-watch tests/test_chainlit_ui.py
```

---

## Chainlit-Specific Guidelines

### App Structure

```python
# src/bhagavad_gita_chatbot/ui/app.py

import chainlit as cl
from bhagavad_gita_chatbot.core.types import WorkflowState
from bhagavad_gita_chatbot.ui.mock_workflow import run_mock_workflow

@cl.on_chat_start
async def on_chat_start():
    """Initialize chat session."""
    await cl.Message(content="# 🧪 Development Testing Interface...").send()

@cl.on_message
async def on_message(message: cl.Message):
    """Handle user message."""
    state = await run_mock_workflow(message.content)
    await cl.Message(content=state["final_response"]).send()
```

### Using Steps for Agent Visualization

```python
async def mock_classifier_agent(query: str) -> ClassificationResult:
    """Mock classifier with Chainlit step visualization."""
    async with cl.Step(name="🔍 Classifier Agent", type="tool") as step:
        step.input = query

        # Classification logic
        result = {"query_type": "thematic", "confidence": 0.89, "reasoning": "..."}

        step.output = f"Type: {result['query_type']} | Confidence: {result['confidence']:.0%}"
        return result
```

### Token-by-Token Streaming

```python
async def mock_synthesis_agent(query: str, verses: list[VerseData]) -> str:
    """Mock synthesis with streaming response."""
    response = "Karma yoga is the path of selfless action..."

    # Create message and stream
    msg = cl.Message(content="")
    await msg.send()

    for word in response.split():
        await msg.stream_token(word + " ")
        await asyncio.sleep(0.05)  # Simulate typing

    await msg.update()
    return response
```

### Running Chainlit

```bash
# Development mode
chainlit run src/bhagavad_gita_chatbot/ui/app.py

# With auto-reload (watches for file changes)
chainlit run src/bhagavad_gita_chatbot/ui/app.py --watch

# Custom port
chainlit run src/bhagavad_gita_chatbot/ui/app.py --port 8001

# Open in browser
# Navigate to: http://localhost:8000
```

---

## Day-by-Day Execution Plan

### Day 0 (Before You Start)
- ✅ Verify Task List 0003 (Common Schema) is complete
- ✅ Read and acknowledge `core/types.py` schema
- ✅ Confirm file ownership boundaries
- ✅ Set up daily sync schedule with Subagent 2

### Day 1: Setup
- [ ] Task 1.1-1.6: Install Chainlit, create app structure
- [ ] Task 1.7-1.12: WebSocket streaming, env config, basic tests
- **Deliverable**: Working Chainlit app (echo functionality)
- **PR**: Submit at end of day

### Day 2: Mock Agents (Part 1)
- [ ] Task 2.1-2.5: Create mock agents (Classifier, Retrieval, Synthesis, Validator)
- [ ] Task 2.6: Orchestrated workflow
- **Deliverable**: All 4 mock agents working independently
- **Daily Sync**: 5-min check-in with Subagent 2

### Day 3: Mock Agents (Part 2)
- [ ] Task 2.7-2.11: Integrate with UI, routing visualization, sample queries
- [ ] Task 2.12: Manual testing with 5 sample queries
- **Deliverable**: Visual agent flow working
- **PR**: Submit at end of day

### Day 4: Testing & Refinement
- [ ] Task 2.13-2.18: Comprehensive tests, schema validation, coverage
- [ ] Polish UI/UX
- **Deliverable**: ≥90% test coverage, 0 Ruff issues
- **Daily Sync**: Confirm integration test plan for Day 5

### Day 5: Integration & Completion
- **Morning**: Final testing, verify all success criteria
- **Afternoon**: Integration test with Subagent 2
  - Create `tests/integration/test_chainlit_with_real_data.py`
  - Test Chainlit UI with real vector DB results
  - Verify schema compatibility
- **Evening**: Merge to main
- **PR**: Final submission

---

## Integration Test Plan (Day 5 Afternoon)

### Your Responsibilities

Create integration test that verifies:

1. **Schema Compatibility**:
   ```python
   def test_should_match_schema_between_mock_and_real():
       # Get mock VerseData from your mock workflow
       mock_verse = get_mock_verse_from_workflow()

       # Get real VerseData from Subagent 2's vector DB
       real_verse = vector_db_search("karma", top_k=1)[0]

       # Verify same schema (all keys match)
       assert set(mock_verse.keys()) == set(real_verse.keys())
   ```

2. **UI Display Test**:
   ```python
   def test_should_display_real_verse_data_in_ui():
       # Search real vector DB
       results = vector_db_search("karma yoga", top_k=3)

       # Verify your UI can display real VerseData
       # (No type errors, all fields render correctly)
   ```

3. **Multilingual Fields Test**:
   ```python
   def test_should_display_multilingual_fields():
       verse = vector_db_search("karma", top_k=1)[0]

       # Verify your UI handles all language fields
       assert verse["sanskrit"] != ""
       assert verse["english"] != ""
       assert verse["hindi"] != ""
       assert verse["transliteration"] != ""
   ```

### Integration Success Criteria

- ✅ Mock `WorkflowState` and real `VerseData` have compatible schemas
- ✅ Chainlit UI displays real vector DB results without type errors
- ✅ All multilingual fields render correctly
- ✅ No schema mismatches discovered
- ✅ Integration test suite passes

---

## Troubleshooting

### Issue: Type errors when using schema

**Solution**: Verify you're importing from correct location
```python
# ✅ Correct
from bhagavad_gita_chatbot.core.types import VerseData

# ❌ Wrong
from bhagavad_gita_chatbot.ui.types import VerseData  # Doesn't exist
```

### Issue: Tests fail with import errors

**Solution**: Install package in editable mode
```bash
uv pip install -e .
```

### Issue: Chainlit won't start

**Solution**: Check port availability
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
chainlit run src/bhagavad_gita_chatbot/ui/app.py --port 8001
```

### Issue: Mock data doesn't match schema

**Solution**: Use mypy to verify
```bash
mypy src/bhagavad_gita_chatbot/ui/mock_workflow.py
# Fix any type errors reported
```

### Issue: Coverage below 90%

**Solution**: Check which lines are missing
```bash
pytest tests/test_chainlit_ui.py --cov=src/bhagavad_gita_chatbot/ui --cov-report=html
# Open htmlcov/index.html to see uncovered lines
```

---

## Communication Protocol

### When to Contact Coordinator

- ⚠️ **URGENT**: Schema change needed
- ⚠️ **URGENT**: File ownership conflict with Subagent 2
- ⚠️ **URGENT**: Blocker preventing progress
- ℹ️ **INFO**: Completed a major milestone (Day 1, Day 3, Day 5)
- ℹ️ **INFO**: Found issue in schema (before modifying anything)

### When to Contact Subagent 2

- Daily sync (5 minutes)
- Schema clarification questions
- Integration test coordination (Day 5)

### Response Time Expectations

- **Daily sync**: Within 24 hours
- **Urgent blockers**: Within 4 hours
- **Schema change requests**: Immediate (both subagents pause)

---

## Success Checklist

Before marking your work complete, verify:

- [ ] All tasks in `tasks-0004-phase1-chainlit-ui.md` marked `[x]`
- [ ] Chainlit UI starts successfully: `chainlit run src/bhagavad_gita_chatbot/ui/app.py`
- [ ] All 4 mock agents display with visual steps
- [ ] 5 sample queries execute successfully
- [ ] Mock data 100% conforms to `core/types.py` schema
- [ ] Test coverage ≥90%: `pytest --cov-report=term-missing`
- [ ] All tests pass: `pytest tests/test_chainlit_ui.py -v`
- [ ] 0 Ruff issues: `ruff check src/bhagavad_gita_chatbot/ui/`
- [ ] Type checker passes: `mypy src/bhagavad_gita_chatbot/ui/`
- [ ] Integration test created and passing
- [ ] PR submitted and merged
- [ ] Subagent 2 confirms schema compatibility

---

## Resources

**Task List**: `tasks/tasks-0004-phase1-chainlit-ui.md`
**Common Schema**: `src/bhagavad_gita_chatbot/core/types.py`
**Chainlit Docs**: https://docs.chainlit.io/
**Project Guidelines**: `CLAUDE.md`
**TDD Guide**: `CLAUDE.md` (TDD Mode section)

---

**Estimated Time**: 5 days
**Role**: Chainlit Developer (Subagent 1)
**Parallel With**: Subagent 2 (Data Pipeline)
**Start Condition**: Task List 0003 complete ✅
**End Condition**: All success criteria met, integration test passing

Good luck! 🚀
