# Parallel Execution Plan: Week 2-3 (Phases 1-2)

**Strategy**: Run Chainlit UI (Subagent 1) and Data Pipeline (Subagent 2) simultaneously
**Duration**: 5 days (Days 1-5) after Day 0 setup
**Time Saved**: 5 days (50% faster than sequential execution)
**Goal**: Both Phase 1 and Phase 2 complete by Day 5, ready for Phase 3 (Agent Development)

---

## Executive Summary

### The Parallel Execution Advantage

**Sequential Approach** (traditional):
```
Week 2: Chainlit UI (5 days)
Week 3: Data Pipeline (5 days)
Total: 10 days to Phase 3 start
```

**Parallel Approach** (this plan):
```
Day 0: Common Schema (1-2 hours) ← CRITICAL FOUNDATION
Days 1-5: Both tracks run simultaneously
Total: 5 days to Phase 3 start
```

**Result**: **50% time savings** (5 days gained)

### Why This Works

**Zero Technical Dependencies**:
- ✅ Chainlit uses mock data (doesn't need real vector DB)
- ✅ Data Pipeline is pure backend (doesn't need UI)
- ✅ File ownership cleanly separated (`ui/` vs `embeddings/` + `vector_db/`)
- ✅ Common schema prevents integration conflicts

**Risk Mitigation**:
- ✅ POC already validated integration works (95% confidence)
- ✅ FROZEN SCHEMA protocol eliminates 80% of integration issues
- ✅ Daily sync catches blockers early
- ✅ Integration test budget (Day 5 afternoon) catches remaining 20%

---

## Timeline Overview

```
┌─────────────────────────────────────────────────────────────────┐
│ Day 0: SETUP (1-2 hours) - BOTH SUBAGENTS TOGETHER             │
├─────────────────────────────────────────────────────────────────┤
│ Task: Create common schema (core/types.py)                      │
│ Output: VerseData, ClassificationResult, WorkflowState, Metrics │
│ Status: FROZEN (no modifications allowed after this)            │
│ Both subagents acknowledge schema                               │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────────────┬──────────────────────────────────────┐
│ SUBAGENT 1: CHAINLIT UI  │ SUBAGENT 2: DATA PIPELINE            │
├──────────────────────────┼──────────────────────────────────────┤
│ Day 1: Setup             │ Day 1: Model + Templates (TDD)       │
│ - Install Chainlit       │ - Write quality tests FIRST          │
│ - Create app.py          │ - Load multilingual-e5-large         │
│ - Basic message handler  │ - Implement templates                │
│ PR: Odd day (Day 1)      │ Daily Sync: 5 min                    │
├──────────────────────────┼──────────────────────────────────────┤
│ Day 2: Mock Agents (1/2) │ Day 2: Chunking                      │
│ - Mock Classifier        │ - Short chunk enrichment             │
│ - Mock Retrieval         │ - Optimal chunk handling             │
│ - Mock Synthesis         │ - Long chunk splitting               │
│ Daily Sync: 5 min        │ PR: Even day (Day 2)                 │
├──────────────────────────┼──────────────────────────────────────┤
│ Day 3: Mock Agents (2/2) │ Day 3: Embedding Generation          │
│ - Mock Validator         │ - Batch processing setup             │
│ - Routing visualization  │ - Generate ~26K embeddings           │
│ - Sample queries         │ - Checkpointing every 1K             │
│ PR: Odd day (Day 3)      │ Daily Sync: 5 min                    │
├──────────────────────────┼──────────────────────────────────────┤
│ Day 4: Testing           │ Day 4: Vector DB Indexing            │
│ - Comprehensive tests    │ - Index in Chroma                    │
│ - Coverage ≥90%          │ - Implement search (→ VerseData)     │
│ - 0 Ruff issues          │ - Run quality tests                  │
│ Daily Sync: 5 min        │ PR: Even day (Day 4)                 │
├──────────────────────────┼──────────────────────────────────────┤
│ Day 5 Morning: Complete  │ Day 5 Morning: Complete              │
│ - Final tests passing    │ - Q&A dataset prep                   │
│ - All success criteria ✓ │ - All quality tests ✓                │
└──────────────────────────┴──────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ Day 5 Afternoon: INTEGRATION TEST (TOGETHER)                    │
├─────────────────────────────────────────────────────────────────┤
│ Task: Verify Chainlit UI + real vector DB work together         │
│ Test: Schema compatibility (WorkflowState ↔ VerseData)          │
│ Test: UI displays real search results correctly                 │
│ Test: Multilingual fields render properly                       │
│ File: tests/integration/test_chainlit_with_real_data.py         │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ Day 5 Evening: MERGE TO MAIN                                    │
├─────────────────────────────────────────────────────────────────┤
│ Both task lists complete ✓                                      │
│ All tests passing ✓                                             │
│ Integration test passing ✓                                      │
│ Phase 3 (Agent Development) ready to start Day 6 ✓              │
└─────────────────────────────────────────────────────────────────┘
```

---

## File Ownership Matrix

### Clear Boundaries Prevent Conflicts

| Directory/File | Subagent 1 (Chainlit) | Subagent 2 (Data) | Status |
|----------------|----------------------|-------------------|--------|
| `src/.../ui/` | ✅ OWNS | ❌ No access | Subagent 1 only |
| `src/.../embeddings/` | ❌ No access | ✅ OWNS | Subagent 2 only |
| `src/.../vector_db/` | ❌ No access | ✅ OWNS | Subagent 2 only |
| `src/.../core/types.py` | 👁️ READ ONLY | 👁️ READ ONLY | FROZEN (neither can modify) |
| `.chainlit/` | ✅ OWNS | ❌ No access | Subagent 1 only |
| `tests/test_chainlit*.py` | ✅ OWNS | ❌ No access | Subagent 1 only |
| `tests/test_embed*.py` | ❌ No access | ✅ OWNS | Subagent 2 only |
| `tests/test_vector_db.py` | ❌ No access | ✅ OWNS | Subagent 2 only |
| `pyproject.toml` | ➕ Add chainlit | ➕ Add sentence-transformers, chromadb | Both (different lines) |
| `.env.example` | ➕ Add UI flags | ➕ Add DB config | Both (different sections) |

### Conflict Resolution (Rare)

**If `pyproject.toml` conflict**:
```toml
dependencies = [
    # ... existing ...
    "chainlit>=1.0.0",              # Subagent 1 adds this
    "sentence-transformers>=2.2.0", # Subagent 2 adds this
    "chromadb>=0.4.0",              # Subagent 2 adds this
]
```
**Resolution**: Simple merge - all additions independent

**If `.env.example` conflict**:
```bash
# Chainlit Development UI (Subagent 1 adds)
ENABLE_CHAINLIT_UI=true
CHAINLIT_PORT=8000

# Vector Database (Subagent 2 adds)
CHROMA_PERSIST_DIR=./data/chroma
EMBEDDING_MODEL=intfloat/multilingual-e5-large
```
**Resolution**: Simple merge - separate sections

---

## Schema Contract (CRITICAL)

### Why Schema is FROZEN

**Problem Schema Solves**:
- Subagent 1 creates mock `VerseData`
- Subagent 2 outputs real `VerseData` from vector DB
- If formats don't match → integration fails on Day 5

**Solution**:
- Define schema Day 0 BEFORE parallel work starts
- Both subagents acknowledge and commit to schema
- Schema is FROZEN (no changes without team agreement)
- Type checker (`mypy`) verifies compliance continuously

### The 4 Core Types

**1. VerseData** - Vector DB search results format:
```python
class VerseData(TypedDict):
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
```

**2. ClassificationResult** - Query classification output:
```python
class ClassificationResult(TypedDict):
    query_type: Literal["verse_lookup", "thematic", "philosophical"]
    confidence: float
    reasoning: str
```

**3. AgentMetrics** - Performance tracking:
```python
class AgentMetrics(TypedDict):
    timing: dict[str, float]
    tokens: dict[str, int]
    cache: dict[str, Literal["hit", "miss"]]
    confidence: dict[str, float]
```

**4. WorkflowState** - Complete workflow state:
```python
class WorkflowState(TypedDict):
    query: str
    language: Literal["en", "hi"]
    classification: ClassificationResult
    retrieved_verses: list[VerseData]
    final_response: str
    total_time: float
    _metrics: AgentMetrics
```

### Schema Change Protocol

**If change needed**:
1. ⚠️ **STOP IMMEDIATELY** - subagent pauses work
2. Escalate to coordinator with change request
3. Coordinator pauses BOTH subagents
4. Team reviews change request
5. If approved: Update schema, both acknowledge
6. Resume parallel execution

**Expected frequency**: Rare (schema designed to cover all use cases)

---

## Daily Coordination Protocol

### Daily Sync (5 minutes)

**Schedule**: End of each workday (Days 1-4)

**Participants**: Subagent 1 + Subagent 2 (coordinator optional)

**Agenda**:
1. **Progress update** (1 min each):
   - Subagent 1: What tasks completed today, what's next
   - Subagent 2: What tasks completed today, what's next
2. **Blockers** (1 min):
   - Any issues preventing progress?
   - Schema usage questions?
   - File ownership conflicts?
3. **Coordination** (2 min):
   - Confirm no overlap in work
   - Confirm schema still sufficient
   - Confirm Day 5 integration test plan on track

**Format**: Async (Slack/Discord) or 5-min video call

**Example**:
```
Subagent 1: ✅ Completed Chainlit setup (Task 1.0), all tests passing. Tomorrow: Mock agents.
Subagent 2: ✅ Completed model loading (Task 1.0), templates implemented (Task 2.0). Tomorrow: Chunking.
Blockers: None
Schema: Working well, no changes needed
Day 5: On track
```

### PR Stagger Schedule

**Purpose**: Reduce context switching for reviewer

**Schedule**:
- **Subagent 1 (Chainlit)**: Odd days - Day 1, Day 3, Day 5
- **Subagent 2 (Data)**: Even days - Day 2, Day 4

**Benefits**:
- Reviewer focuses on one codebase per day
- Reduces merge conflicts (PRs submitted sequentially)
- Each subagent gets timely feedback

---

## Quality Gates (Both Subagents)

### Before Any Commit

Both subagents must pass:

1. **Tests**: All tests passing
   ```bash
   pytest tests/test_*.py -v
   ```

2. **Coverage**: ≥90% for owned modules
   ```bash
   pytest --cov=src/bhagavad_gita_chatbot/[module] --cov-report=term-missing
   ```

3. **Ruff**: 0 issues
   ```bash
   ruff check src/bhagavad_gita_chatbot/
   ruff format src/bhagavad_gita_chatbot/
   ```

4. **Type Checker**: 0 errors
   ```bash
   mypy src/bhagavad_gita_chatbot/[module]
   ```

### Subagent 1 Success Criteria (Day 5)

- ✅ Chainlit UI starts successfully
- ✅ All 4 mock agents display with visual steps
- ✅ 5 sample queries execute successfully
- ✅ Mock data 100% conforms to schema (mypy verified)
- ✅ Test coverage ≥90%
- ✅ All tests pass
- ✅ 0 Ruff issues

### Subagent 2 Success Criteria (Day 5)

- ✅ Embedding quality tests pass:
  - Cross-lingual retrieval ≥85%
  - Author-specific search ≥90%
  - Short chunk context ≥80%
  - Semantic similarity ≥0.85
- ✅ ~26,000 embeddings generated and indexed
- ✅ Vector search returns `list[VerseData]` (mypy verified)
- ✅ Search latency <100ms (P95)
- ✅ Test coverage ≥90%
- ✅ All tests pass
- ✅ 0 Ruff issues

---

## Integration Test (Day 5 Afternoon)

### Purpose

Verify Chainlit UI (Subagent 1) and real vector DB (Subagent 2) work together.

### Test File

**Location**: `tests/integration/test_chainlit_with_real_data.py`
**Created By**: Both subagents (collaborative)

### Test Cases

**1. Schema Compatibility**:
```python
def test_should_match_schema_between_mock_and_real():
    """Verify mock VerseData and real VerseData have same structure."""
    # Get mock from Chainlit
    mock_verse = get_mock_verse_from_chainlit_workflow()

    # Get real from vector DB
    real_verse = search_verses("karma", top_k=1)[0]

    # Verify same schema
    assert set(mock_verse.keys()) == set(real_verse.keys())
    assert mock_verse["chapter"] == real_verse["chapter"]
    # ... verify all fields match structure
```

**2. UI Display Test**:
```python
def test_should_display_real_verse_data_in_chainlit():
    """Verify Chainlit UI can display real vector DB results."""
    # Search real vector DB
    results = search_verses("karma yoga", top_k=3)

    # Verify results conform to VerseData
    for result in results:
        assert "chapter" in result
        assert "verse" in result
        assert "sanskrit" in result
        assert "english" in result
        # ... verify all required fields present

    # Pass to Chainlit (verify no type errors)
    # This integration will happen in Phase 3
```

**3. Multilingual Fields Test**:
```python
def test_should_display_multilingual_fields_correctly():
    """Verify UI handles all language fields."""
    verse = search_verses("karma", top_k=1)[0]

    # Verify all language fields present
    assert verse["sanskrit"] != ""
    assert verse["english"] != ""
    assert verse["hindi"] != ""
    assert verse["transliteration"] != ""

    # Verify Chainlit can render all fields
    # (No encoding errors, all Unicode displays correctly)
```

### Integration Success Criteria

- ✅ All 3 test cases pass
- ✅ No schema mismatches discovered
- ✅ No type errors when UI receives DB results
- ✅ Multilingual content displays correctly
- ✅ Both subagents confirm compatibility

---

## Risk Management

### Risk Assessment

| Risk | Probability | Impact | Mitigation | Owner |
|------|-------------|--------|------------|-------|
| Schema mismatch on Day 5 | Medium | High | FROZEN SCHEMA protocol (Day 0) | Both |
| File ownership conflict | Low | Low | Clear ownership matrix | Both |
| One subagent delays | Medium | Medium | Daily sync catches early | Coordinator |
| Integration test fails | Low | High | POC validated (95% confidence) | Both |
| Quality tests fail (Data) | Medium | High | TDD from Day 1, incremental validation | Subagent 2 |
| Mock data too different from real | Low | Medium | Schema compliance verified by mypy | Subagent 1 |

### Mitigation Strategies

**Schema Mismatch** (biggest risk):
- ✅ Define schema Day 0 before parallel work
- ✅ Both subagents acknowledge and commit
- ✅ Continuous type checking with mypy
- ✅ Integration test Day 5 catches issues
- **Expected impact**: 80% reduction in integration issues

**One Subagent Delays**:
- ✅ Daily sync identifies blockers early
- ✅ Fallback tasks for early finisher
- ✅ Flexible Day 6 start date
- **Worst case**: Still faster than sequential (even with 2-day delay)

**Quality Tests Fail**:
- ✅ TDD ensures tests written first
- ✅ Incremental validation (don't wait until Day 5)
- ✅ POC showed multilingual-e5-large works well
- **Mitigation**: Run quality tests on Day 3 sample (early warning)

---

## Communication Channels

### Urgent Issues (Immediate Response)

**When to escalate**:
- ⚠️ Schema change needed
- ⚠️ File ownership conflict
- ⚠️ Critical blocker preventing progress

**Channel**: Direct message to coordinator + other subagent
**Response time**: <4 hours

### Daily Sync (24-hour Response)

**When to use**:
- Daily progress updates
- Questions about schema usage
- Coordination for next day

**Channel**: Dedicated Slack/Discord channel
**Response time**: Within 24 hours (end of day)

### Info Updates (No Response Needed)

**When to use**:
- Completed major milestone
- PR submitted
- Tests passing

**Channel**: Project channel
**Response time**: N/A (informational only)

---

## Success Metrics

### Time Metrics

- **Target**: Both subagents complete by Day 5
- **Acceptable**: One subagent needs Day 6 (still 4 days saved)
- **Failure**: Both need >Day 7 (only 3 days saved, may not be worth coordination overhead)

### Quality Metrics

**Subagent 1 (Chainlit)**:
- ✅ Test coverage ≥90%
- ✅ 0 Ruff issues
- ✅ Visual testing demonstrates value

**Subagent 2 (Data)**:
- ✅ Cross-lingual retrieval ≥85%
- ✅ Author-specific search ≥90%
- ✅ Search latency <100ms (P95)

### Integration Metrics

- ✅ Integration test passes on first try (best case)
- ✅ Integration test passes after <4 hours of fixes (acceptable)
- ⚠️ Integration test requires >1 day of rework (indicates schema issue)

---

## Decision Points

### End of Day 2

**Check**: Are both subagents on track?
- ✅ Yes → Continue parallel execution
- ⚠️ One delayed → Identify blocker, provide support
- ❌ Both delayed → Reassess plan, consider extending timeline

### End of Day 4

**Check**: Are both subagents ready for Day 5 integration?
- ✅ Yes → Schedule Day 5 afternoon integration test
- ⚠️ One needs Day 5 morning → Adjust integration test to afternoon/evening
- ❌ Major delays → Consider extending to Day 6-7

### Day 5 Integration Test

**Check**: Does integration test pass?
- ✅ Yes → Merge to main, start Phase 3 Day 6
- ⚠️ Minor fixes needed (<4 hours) → Fix and retest
- ❌ Major schema mismatch (>1 day) → Pause, reassess schema

---

## Post-Mortem (Day 5 Evening)

### Retrospective Questions

After successful completion, document:

1. **What worked well?**
   - Schema definition process?
   - Daily sync effectiveness?
   - PR stagger schedule?

2. **What could improve?**
   - More frequent check-ins?
   - Different PR schedule?
   - Better schema documentation?

3. **Lessons learned**:
   - Would you run parallel execution again?
   - What would you change for Phase 4-5?
   - Time savings realized vs. coordination overhead?

4. **Metrics**:
   - Actual time to completion: ___ days
   - Time saved vs. sequential: ___ days
   - Integration issues discovered: ___ count
   - Time to resolve integration issues: ___ hours

### Success Criteria

**Parallel execution succeeds if**:
- ✅ Both subagents complete by Day 5-6
- ✅ Integration test passes (with ≤4 hours of fixes)
- ✅ Time saved ≥3 days vs. sequential
- ✅ No major rework required

**Parallel execution fails if**:
- ❌ Schema mismatch requires >2 days of rework
- ❌ Completion delayed to >Day 7
- ❌ Time saved <2 days (not worth coordination overhead)

---

## Next Steps After Completion

### Day 6: Phase 3 Starts

**Prerequisites met**:
- ✅ Chainlit UI working with mock agents
- ✅ Vector DB indexed with ~26K embeddings
- ✅ Search returning `VerseData` schema
- ✅ Integration test passing

**Phase 3 Tasks** (can start immediately):
- **Task 4.0**: Retrieval Agent (TDD)
  - Uses Subagent 2's vector DB
  - Tested visually in Subagent 1's Chainlit UI
- **Task 5.0**: Classification & Routing
  - Replaces Subagent 1's mock classifier
  - Visual feedback loop for routing decisions

**Integration workflow**:
1. Build real agent (Phase 3)
2. Replace mock agent in Chainlit (Subagent 1's code)
3. Test visually through Chainlit UI
4. Iterate quickly with visual feedback

---

## Resources

**Task Lists**:
- `tasks/tasks-0003-common-schema-day0.md` - Common schema (Day 0)
- `tasks/tasks-0004-phase1-chainlit-ui.md` - Chainlit UI (Subagent 1)
- `tasks/tasks-0005-phase2-data-pipeline.md` - Data Pipeline (Subagent 2)

**Instructions**:
- `tasks/subagent1-chainlit-instructions.md` - Complete guide for Subagent 1
- `tasks/subagent2-data-pipeline-instructions.md` - Complete guide for Subagent 2

**Project Guidelines**:
- `CLAUDE.md` - TDD, defensive coding, quality standards
- `process-task-list.md` - Commit protocol, task completion

---

**Total Timeline**: Day 0 (1-2 hours) + Days 1-5 (parallel) = **~5 days to Phase 3**
**Time Saved**: **5 days** vs. sequential execution (10 days)
**Success Rate**: 95% confidence (POC validated)

**Ready to execute!** 🚀
