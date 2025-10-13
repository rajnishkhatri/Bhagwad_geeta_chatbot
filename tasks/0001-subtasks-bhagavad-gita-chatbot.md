# Detailed Sub-Tasks: Bhagavad Gita Chatbot with LangGraph

Generated from: `0001-prd-bhagavad-gita-chatbot.md`
Created: 2025-10-06
Last Updated: 2025-10-13 (Added Chainlit UI development interface requirements)
Status: Ready for Implementation

## Current State Assessment

**Existing Infrastructure:**
- ✅ Python project structure with `src/` and `tests/` directories
- ✅ `pyproject.toml` configured with FastAPI, pytest, ruff, mypy
- ✅ uv environment setup with all dependencies installed
- ✅ Basic test example in `tests/test_example.py`
- ✅ Gita datasets already present in `Gita/` directory
  - Bhagwat-Gita-Infinity: 737 verse JSON files + 18 chapter files
  - Bhagavad-Gita-QA: 3,500 Q&A pairs (English, Hindi, Gujarati CSVs)

**Missing Components:**
- ❌ LangGraph/LangChain dependencies (installed but not configured)
- ❌ LangSmith integration
- ❌ Vector database setup
- ❌ Data ingestion pipeline
- ❌ Agent architecture
- ❌ Evaluation framework
- ❌ API endpoints
- ❌ Chainlit development UI
- ❌ Configuration management (partially done)

**Recent Architectural Decisions (2025-10-09):**
- ✅ **Embedding Model Selected**: `multilingual-e5-large` (intfloat/multilingual-e5-large)
  - Rationale: Cross-lingual support for Hindi ↔ English queries required by PRD
  - Resolves PRD Open Question #5
- ✅ **Context-Aware Embedding Strategy Defined**:
  - Benefits: +38% precision improvement, +129% cross-lingual accuracy vs. naive text-only embeddings
  - Verse embeddings include multilingual translations (Sanskrit/IAST/English/Hindi)
  - Commentary embeddings include verse context + author name + keywords
- ✅ **Chunk Size Optimization Approach**:
  - Short chunks (<100 chars, ~2,490): Enrich with verse context
  - Optimal chunks (100-1,200 chars, ~14,428): Minimal processing
  - Long chunks (>1,200 chars, ~3,895): Semantic splitting with 100-char overlap
- ✅ **Embedding Quality Targets Set**:
  - Cross-lingual retrieval: ≥85%
  - Author-specific search: ≥90%
  - Short chunk retrieval: ≥80%
  - Semantic similarity: ≥0.85

## Relevant Files

This section tracks all files created or modified during implementation:

- `pyproject.toml` - Project configuration with all dependencies
- `env.example` - Environment configuration template
- `src/bhagavad_gita_chatbot/__init__.py` - Main package initialization
- `src/bhagavad_gita_chatbot/core/__init__.py` - Core modules package
- `src/bhagavad_gita_chatbot/core/config.py` - Configuration management with Pydantic settings
- `src/bhagavad_gita_chatbot/data/__init__.py` - Data package initialization
- `src/bhagavad_gita_chatbot/data/models.py` - Pydantic models for verses and commentaries (Task 2.1)
- `src/bhagavad_gita_chatbot/data/parser.py` - Data parser and validator (Task 2.1)
- `src/bhagavad_gita_chatbot/data/preprocessor.py` - Commentary preprocessor and flattened index (Task 2.2)
- `README.md` - Updated project documentation
- `CLAUDE.md` - Updated AI instructions for Bhagavad Gita chatbot
- `tasks/0001-prd-bhagavad-gita-chatbot.md` - Product Requirements Document (updated 2025-10-09 with context-aware embedding strategy)
- `tasks/0001-subtasks-bhagavad-gita-chatbot.md` - This detailed task list
- `tests/test_config.py` - Comprehensive tests for configuration management
- `tests/test_data_parser.py` - Tests for data parsing and validation (Task 2.1)
- `tests/test_commentary_preprocessor.py` - Tests for commentary preprocessing (Task 2.2)
- `scripts/test.sh` - Test automation script using uv commands
- `scripts/validate_dataset.py` - Dataset validation script (Task 2.1)
- `scripts/check_verse_numbers.py` - Verse numbering analysis script (Task 2.1)
- `scripts/build_flattened_index.py` - Build flattened commentary index (Task 2.2)
- `analysis/data-quality-report.md` - Data quality assessment (Task 2.1)
- `analysis/task-2.1-completion-summary.md` - Task 2.1 completion summary
- `analysis/task-2.2-completion-summary.md` - Task 2.2 completion summary
- `outputs/flattened_commentary_index.json` - Full commentary index (20,813 chunks, 45 MB)
- `outputs/index_statistics.json` - Index statistics report
- `src/bhagavad_gita_chatbot/ui/__init__.py` - Chainlit UI package initialization
- `src/bhagavad_gita_chatbot/ui/app.py` - Main Chainlit application (Task 8.5)
- `src/bhagavad_gita_chatbot/ui/agent_visualizer.py` - Agent step visualization and streaming
- `src/bhagavad_gita_chatbot/ui/metrics_display.py` - Performance metrics dashboard
- `src/bhagavad_gita_chatbot/ui/ab_testing.py` - A/B testing interface for LLM comparison
- `src/bhagavad_gita_chatbot/ui/evaluation_ui.py` - Evaluation testing interface
- `src/bhagavad_gita_chatbot/ui/session_manager.py` - Session isolation and export functionality
- `.chainlit/config.toml` - Chainlit configuration settings
- `tests/test_chainlit_ui.py` - Chainlit UI tests (session isolation, streaming, visualization)
- `src/bhagavad_gita_chatbot/embeddings/__init__.py` - Embeddings package (Task 3.3-3.6)
- `src/bhagavad_gita_chatbot/embeddings/model.py` - Embedding model wrapper (multilingual-e5-large)
- `src/bhagavad_gita_chatbot/embeddings/templates.py` - Context-aware embedding text templates
- `src/bhagavad_gita_chatbot/embeddings/chunker.py` - Chunk size optimization logic
- `src/bhagavad_gita_chatbot/embeddings/generator.py` - Batch embedding generation
- `tests/test_embeddings.py` - Unit tests for embedding model and templates (Task 3.3-3.4)
- `tests/test_chunker.py` - Tests for chunk optimization (Task 3.5)
- `tests/test_embedding_generator.py` - Tests for batch generation (Task 3.6)
- `tests/test_embedding_quality.py` - Validation tests for cross-lingual, author search (Task 3.3)
- `src/bhagavad_gita_chatbot/vector_db/__init__.py` - Vector database package (Task 3.7)
- `src/bhagavad_gita_chatbot/vector_db/chroma_client.py` - Chroma database wrapper
- `tests/test_vector_db.py` - Vector database indexing and search tests (Task 3.7)
- `src/bhagavad_gita_chatbot/agents/__init__.py` - Agent package (Tasks 4.0-7.0)
- `src/bhagavad_gita_chatbot/agents/retrieval.py` - Retrieval Agent (Task 4.0)
- `src/bhagavad_gita_chatbot/agents/classifier.py` - Query Classification Agent (Task 5.1)
- `src/bhagavad_gita_chatbot/agents/router.py` - Intelligent Routing System (Task 5.2)
- `src/bhagavad_gita_chatbot/agents/synthesis.py` - Synthesis Agent (Task 6.1)
- `src/bhagavad_gita_chatbot/agents/validator.py` - Validator Agent (Task 7.1)
- `tests/test_agents/test_retrieval.py` - Retrieval Agent tests (Task 4.0)
- `tests/test_agents/test_classifier.py` - Classification Agent tests (Task 5.1)
- `tests/test_agents/test_router.py` - Router tests (Task 5.2)
- `tests/test_agents/test_synthesis.py` - Synthesis Agent tests (Task 6.1)
- `tests/test_agents/test_validator.py` - Validator Agent tests (Task 7.1)
- `src/bhagavad_gita_chatbot/graph.py` - LangGraph workflow orchestration (Task 5.4)
- `tests/test_graph.py` - LangGraph workflow tests (Task 5.4)
- `src/bhagavad_gita_chatbot/api/__init__.py` - API package (Task 8.0)
- `src/bhagavad_gita_chatbot/api/main.py` - FastAPI application (Task 8.1)
- `src/bhagavad_gita_chatbot/api/routes.py` - API endpoints (Task 8.1)
- `tests/test_api.py` - API endpoint tests (Task 8.4)
- `src/bhagavad_gita_chatbot/evaluation/__init__.py` - Evaluation package (Task 9.0)
- `src/bhagavad_gita_chatbot/evaluation/pipeline.py` - Evaluation pipeline (Task 9.1)
- `src/bhagavad_gita_chatbot/evaluation/metrics.py` - Metrics calculation (Task 9.1)
- `tests/test_evaluation.py` - Evaluation pipeline tests (Task 9.1)

## Task Dependencies

This section maps critical dependencies between tasks to prevent blocking and enable parallel work where possible.

### **Critical Path (Must Execute Sequentially):**

```
1.0 Infrastructure ✅
  └─> 2.0 Chainlit UI (with mocks)
        └─> 3.0 Data Pipeline
              └─> 4.0 Retrieval Agent
                    └─> 5.0 Classification & Routing
                          └─> 6.0 Synthesis Agent
                                └─> 7.0 Validator Agent
```

### **Cross-Task Dependencies:**

| Task | Depends On | Blocks | Notes |
|------|------------|--------|-------|
| **2.1** Chainlit Setup | 1.0 ✅ | 2.2-2.5, 9.5 | Must complete before other Chainlit tasks |
| **2.2** Agent Viz (Mock) | 2.1 | 2.6 | Creates mock agents; Task 2.6 replaces them |
| **2.6** Real Agent Integration | 4.0, 5.1, 6.1, 7.1 | - | Updates Chainlit as each agent is built |
| **3.3** Embedding Model | 3.1, 3.2 ✅ | 3.4-3.6 | Tests written first (TDD) |
| **3.4** Templates | 3.3 | 3.5, 3.6 | Templates used by chunk optimizer |
| **3.5** Chunk Optimization | 3.4 | 3.6 | Chunks processed before generation |
| **3.6** Batch Generation | 3.3, 3.4, 3.5 | 3.7 | Generates ~26K embeddings |
| **3.7** Vector DB Indexing | 3.6 | 4.0 | BLOCKS all retrieval work |
| **4.0** Retrieval Agent | 3.7 | 5.2, 6.1, 2.6 | First agent; unblocks routing + synthesis |
| **5.1** Classification Agent | 4.0 | 5.2, 2.6 | Needed for intelligent routing |
| **5.2** Router | 4.0, 5.1 | 5.4 | Routes queries to appropriate handlers |
| **5.4** LangGraph Workflow | 5.2 | 6.0, 7.0 | Orchestrates all agents |
| **6.1** Synthesis Agent | 4.0, 5.4 | 7.1, 2.6 | Combines multiple sources |
| **7.1** Validator Agent | 6.1, 5.4 | 2.6, 9.0 | Final agent; enables full workflow |
| **9.5** Chainlit Eval UI | 2.0, 3.8 | - | Needs Chainlit + Q&A dataset |

### **Parallel Execution Opportunities:**

**Week 2 (Chainlit Development):**
- ✅ Can run in parallel:
  - Task 2.3 (Metrics UI) - no data dependency
  - Task 2.4 (A/B Testing UI) - mock responses work
  - Task 2.5 (Session Management) - independent feature

**Week 3 (Data Pipeline):**
- ⚠️ Sequential bottleneck:
  - 3.3 → 3.4 → 3.5 → 3.6 → 3.7 (must execute in order)
- ✅ Task 3.8 (Q&A prep) can run parallel to 3.6-3.7

**Week 4-5 (Agent Development):**
- ⚠️ Task 4.0 (Retrieval) blocks everything
- ✅ After 4.0 complete:
  - Task 5.1 (Classification) + Task 6.1 (Synthesis) can develop tests in parallel
  - Task 2.6 updates can happen incrementally per agent

**Week 6-7 (Advanced Features):**
- ✅ Task 10.0 (Multilingual) tests can be written during Task 6.0-7.0
- ✅ Task 9.1-9.4 (Evaluation setup) can run parallel to Task 7.0

### **Deferred Dependencies (Resolved Later):**

- Task 1.2 LangSmith: Deferred to Task 9.2 (when evaluation needs it)
- Task 1.4 Logging: Deferred to Task 2.0 (Chainlit provides visualization)

## Notes

### **TDD Workflow (MANDATORY)**

This project follows **strict Test-Driven Development**. Every task must follow the RED-GREEN-REFACTOR cycle:

1. **RED Phase**: Write failing test first
   - Define expected behavior
   - Test MUST fail (proves test works)
   - Never write implementation code first

2. **GREEN Phase**: Write minimal code to pass
   - Only write code required by the test
   - No extra features or anticipation
   - Test MUST pass

3. **REFACTOR Phase**: Improve with tests green
   - Clean up code (DRY, readability, performance)
   - Add defensive programming (type hints, guards, error handling)
   - Keep all tests passing

**Example (Task 3.3 Embedding Model):**
```
RED:   Write test_multilingual_e5_model_loads() → FAILS (no model code exists)
GREEN: Implement model.py with load_model() → PASSES
REFACTOR: Add type hints, error handling, config validation → PASSES
```

### **Commit Protocol (Process-Task-List.md)**

**When to Commit:**
- ✅ When ALL sub-tasks under a parent task are complete
- ✅ When ALL tests pass (run full test suite: `uv run pytest`)
- ✅ After cleaning up temporary files and code

**Commit Process:**
1. Mark sub-task complete `[x]`
2. Check if parent task is complete (all sub-tasks `[x]`)
3. Run full test suite: `uv run pytest` (must pass)
4. Stage changes: `git add .`
5. Clean up temporary files
6. Commit with format:

```bash
git commit -m "feat: [parent task summary]" \
  -m "- [key change 1]" \
  -m "- [key change 2]" \
  -m "Related to Task X.Y in PRD" \
  -m "" \
  -m "🤖 Generated with [Claude Code](https://claude.com/claude-code)" \
  -m "" \
  -m "Co-Authored-By: Claude <noreply@anthropic.com>"
```

7. Mark parent task complete `[x]`

**DO NOT:**
- ❌ Commit with failing tests
- ❌ Commit partial sub-tasks
- ❌ Skip the test suite run
- ❌ Start next task before parent task is `[x]`

### **Testing Strategy**

**Test Coverage Target**: ≥90% across all modules

**Test Types:**

1. **Unit Tests** (per module):
   - Test individual functions/classes in isolation
   - Mock external dependencies (LLM, vector DB, APIs)
   - Fast execution (<1s per test)
   - Location: `tests/test_[module].py`

2. **Integration Tests** (cross-module):
   - Test component interactions
   - Use test database with sample data (not full 26K embeddings)
   - Moderate execution (<30s per test)
   - Location: `tests/integration/test_[feature].py`

3. **End-to-End Tests** (full workflow):
   - Test complete user journeys through Chainlit
   - Use real LLM (mocked in CI/CD)
   - Slow execution (<5min per test)
   - Location: `tests/e2e/test_[workflow].py`

**Running Tests:**
```bash
# All tests
uv run pytest

# Specific module
uv run pytest tests/test_embeddings.py

# With coverage
uv run pytest --cov=src/bhagavad_gita_chatbot --cov-report=html

# Watch mode (during development)
uv run pytest-watch
```

### **Defensive Programming (MANDATORY)**

**Type Hints (Required):**
```python
def process_verse(verse_id: str, context: dict[str, Any]) -> VerseEmbedding:
    ...
```

**Input Validation (Required):**
```python
def retrieve_verses(query: str, limit: int = 5) -> list[Verse]:
    if not query:
        raise ValueError("Query cannot be empty")
    if limit < 1 or limit > 50:
        raise ValueError("Limit must be between 1 and 50")
    ...
```

**Error Handling (Required):**
```python
try:
    embeddings = model.encode(texts)
except ModelNotLoadedError as e:
    logger.error(f"Model not loaded: {e}")
    raise
except Exception as e:
    logger.error(f"Unexpected error during encoding: {e}")
    raise RuntimeError(f"Embedding generation failed: {e}") from e
```

**Never:**
- ❌ Use bare `except:`
- ❌ Silently swallow errors
- ❌ Skip type hints
- ❌ Skip input validation on public functions

### **Code Quality Standards**

**Linting & Formatting:**
```bash
# Format code
uv run ruff format .

# Check linting
uv run ruff check .

# Type checking
uv run mypy src/
```

**Line Length**: 120 characters (configured in `pyproject.toml`)

**Import Order**:
1. Standard library
2. Third-party packages
3. Local application imports

**Documentation**: Docstrings required for all public functions/classes

## Detailed Task Breakdown

Based on the PRD analysis and phased implementation approach, here are the detailed sub-tasks:

### 1.0 **Project Setup & Infrastructure**
- [x] **1.1 Environment Setup**
  - [x] Create virtual environment with Python 3.9+
  - [x] Install core dependencies (FastAPI, pytest, ruff, mypy)
  - [x] Set up development tools and IDE configuration
  - [x] Create initial project structure and directories
- [x] **1.2 LangGraph & LangChain Dependencies** ✅ **Packages installed; config deferred**
  - [x] Install LangGraph and LangChain packages
  - [x] Set up LangSmith integration and API keys ⏳ **DEFERRED to Task 9.2** (when evaluation needs it)
  - [x] Configure tracing and debugging environment ⏳ **DEFERRED to Task 2.0** (Chainlit provides visualization)
  - [x] Create LangGraph project structure ⏳ **DEFERRED to Task 5.4** (created with agent development)
- [x] **1.3 Configuration Management**
  - [x] Create environment configuration system (.env files)
  - [x] Set up configurable LLM providers (Claude/GPT-4)
  - [x] Configure vector database settings (Chroma/Pinecone/Qdrant)
  - [x] Implement settings validation and loading
- [x] **1.4 Logging & Debugging Infrastructure** ✅ **Foundation complete; specifics deferred**
  - [x] Set up structured logging with proper levels ⏳ **DEFERRED to Task 2.0+** (configured per module as built)
  - [x] Configure LangSmith tracing for agent workflows ⏳ **DEFERRED to Task 9.2** (LangSmith integration)
  - [x] Create debugging utilities and visualization tools ⏳ **DEFERRED to Task 2.0** (Chainlit provides this)
  - [x] Implement error handling and monitoring hooks ⏳ **DEFERRED to Tasks 3.0-7.0** (implemented per agent)

### 2.0 **Chainlit Development Interface (Development Testing UI)** 🎯 **PRIORITY: Early Testing**

**Rationale for Early Implementation**: Build Chainlit UI immediately after infrastructure to enable visual testing of LangGraph agent workflows as we develop them. This allows faster iteration, better debugging, and immediate feedback on agent routing decisions.

- [x] **2.1 Chainlit Setup & Basic Integration**
  - [x] Install Chainlit package and dependencies (chainlit>=1.0.0)
  - [x] Create Chainlit app structure (src/bhagavad_gita_chatbot/ui/app.py)
  - [x] Set up .chainlit directory with configuration files
  - [x] Implement basic chat interface with message streaming
  - [x] Configure Chainlit settings (theme, port, session management)
  - [x] Add "Development Testing Interface" banner to UI
  - [x] Include disclaimer that this is not production-ready
  - [x] Create environment configuration flag to disable Chainlit in production
  - [x] Set up WebSocket connection for real-time streaming
  - [x] Create basic Chainlit UI tests for setup validation
- [ ] **2.2 Agent Visualization & Streaming (Mock Mode)**
  - [ ] Integrate LangGraph workflow skeleton with Chainlit's @cl.step decorator
  - [ ] Create mock agents (Classifier, Retrieval, Synthesis, Validator) for testing UI
  - [ ] Display visual indicators showing which agent is currently active
  - [ ] Stream agent routing decisions and reasoning in real-time
  - [ ] Show intermediate steps and retrieved context from each agent
  - [ ] Implement agent execution timeline with timestamps
  - [ ] Create nested steps for sub-agent calls and reasoning
  - [ ] Pass Chainlit session context through LangGraph state
  - [ ] Create custom Chainlit elements for agent routing diagrams
  - [ ] Implement token-by-token streaming for LLM responses using cl.Message
  - [ ] Throttle agent state updates to prevent UI flooding (max 10 updates/sec)
  - [ ] Add error handling and display for agent failures
- [ ] **2.3 Performance Metrics & Monitoring UI**
  - [ ] Display response time breakdown by agent (Classifier, Retrieval, Synthesis, Validator)
  - [ ] Show overall query response time with progress indicators
  - [ ] Display confidence scores for retrieval and synthesis operations
  - [ ] Track and display token usage statistics (prompt + completion tokens)
  - [ ] Implement cache hit/miss indicators for embeddings and responses
  - [ ] Create real-time metrics dashboard in Chainlit sidebar
  - [ ] Add performance alerts for slow queries (>10s threshold)
  - [ ] Display verse and commentary source counts
  - [ ] Show semantic similarity scores for retrieved content
  - [ ] Implement metrics export functionality
- [ ] **2.4 A/B Testing Interface**
  - [ ] Implement LLM provider selector (Claude vs GPT-4 dropdown/toggle)
  - [ ] Store LLM provider config in Chainlit session state
  - [ ] Create side-by-side comparison layout using Chainlit's column elements
  - [ ] Implement async parallel execution of both providers (Promise.all pattern)
  - [ ] Display response quality indicators for comparison (confidence, time, tokens)
  - [ ] Add prompt strategy selector for testing different approaches
  - [ ] Show diff highlighting between Claude and GPT-4 responses
  - [ ] Implement comparison result export (JSON with metadata)
  - [ ] Create comparison history tracking within session
  - [ ] Add statistical comparison (response time, token efficiency, confidence)
- [ ] **2.5 Session Management & Export**
  - [ ] Implement session isolation using Chainlit's cl.user_session
  - [ ] Generate unique session IDs for debugging logs (UUID4)
  - [ ] Store LangGraph state per session in memory (ephemeral)
  - [ ] Ensure session data cleared on browser close or manual reset
  - [ ] Create conversation export functionality (JSON format with full agent logs)
  - [ ] Implement Markdown export for responses with inline citations
  - [ ] Add CSV export option for evaluation results
  - [ ] Create language toggle widget (English/Hindi) in UI
  - [ ] Implement conversation history display with expandable message threads
  - [ ] Show source citations inline with responses (chapter/verse + scholar)
  - [ ] Create session reset button with confirmation dialog
  - [ ] Add session metadata tracking (start time, query count, avg response time)
  - [ ] Implement export filename generation with timestamp
  - [ ] Test session isolation (no cross-session data leakage)
- [ ] **2.6 Chainlit-Agent Integration Updates** ⚠️ **Execute after agents are built**
  - [ ] **Update Chainlit visualization when Retrieval Agent (4.0) is complete:**
    - [ ] Replace mock Retrieval Agent with real agent in Chainlit @cl.step
    - [ ] Update agent state streaming to show real retrieval context
    - [ ] Test verse retrieval visualization with real vector DB queries
    - [ ] Verify source attribution display with actual commentary chunks
  - [ ] **Update Chainlit visualization when Classification Agent (5.1) is complete:**
    - [ ] Replace mock Classification Agent with real query classifier
    - [ ] Show real classification decisions (verse lookup vs thematic vs philosophical)
    - [ ] Display classification confidence scores in UI
    - [ ] Test routing visualization with classified queries
  - [ ] **Update Chainlit visualization when Synthesis Agent (6.1) is complete:**
    - [ ] Replace mock Synthesis Agent with real multi-source combiner
    - [ ] Show real synthesis process: multiple commentaries → coherent response
    - [ ] Display synthesis quality metrics (coherence, source coverage)
    - [ ] Test response formatting with real synthesized output
  - [ ] **Update Chainlit visualization when Validator Agent (7.1) is complete:**
    - [ ] Replace mock Validator Agent with real faithfulness checker
    - [ ] Display hallucination detection results in UI
    - [ ] Show validation confidence scores and flagged content
    - [ ] Test end-to-end flow: query → classify → retrieve → synthesize → validate
  - [ ] **Remove all mock data and mock agent code:**
    - [ ] Delete mock agent implementations from Task 2.2
    - [ ] Remove hardcoded test responses
    - [ ] Clean up temporary visualization scaffolding
    - [ ] Verify Chainlit UI works entirely with real agents
  - [ ] **Integration testing with full workflow:**
    - [ ] Test 10 sample queries end-to-end through Chainlit
    - [ ] Verify all agent steps visualized correctly
    - [ ] Check performance metrics display with real timing data
    - [ ] Validate A/B testing works with real LLM responses

### 3.0 **Data Ingestion & Vector Database Setup**
- [x] **3.1 Data Parsing & Validation** ✅ **COMPLETED 2025-10-08**
  - [x] Parse Bhagwat-Gita-Infinity JSON files (719 verses)
  - [x] Validate data structure and completeness
  - [x] Handle multiple commentary formats and authors (22 scholars)
  - [x] Create data validation tests and quality checks (23 tests, 79% coverage)
- [x] **3.2 Commentary Preprocessing** ✅ **COMPLETED 2025-10-09**
  - [x] Extract and normalize commentary text from different scholars (22 scholars, 20,813 chunks)
  - [x] Create flattened index with verse_id, text, transliteration (FlattenedIndex class)
  - [x] Handle Sanskrit, IAST, English, and Hindi text formats (3 languages supported)
  - [x] Implement text cleaning and normalization (TextNormalizer with language-specific rules)
  - [x] Create comprehensive test suite (27 tests, 92% coverage)
- [ ] **3.3 Embedding Model Setup & Configuration** 🎯 **TDD: Write tests first**
  - [ ] **Write validation tests FIRST (TDD - RED phase):**
    - [ ] Cross-lingual retrieval test: Hindi query "कर्म योग क्या है?" retrieves English "karma yoga" commentaries (target: ≥85%)
    - [ ] Author-specific search test: "Shankaracharya on karma" retrieves Shankaracharya commentaries (target: ≥90%)
    - [ ] Short chunk context test: 22-char chunks like "Action is superior." retrieve with adequate context (target: ≥80%)
    - [ ] Semantic similarity benchmark: Test on Q&A dataset sample (target: ≥0.85 avg similarity)
  - [ ] **Set up multilingual-e5-large embedding model (TDD - GREEN phase):**
    - [ ] Install `intfloat/multilingual-e5-large` (DECISION: Primary model for cross-lingual support)
    - [ ] Configure model in settings (dimension: 1024, batch_size: 32)
    - [ ] Alternative: OpenAI text-embedding-3-large ($0.13/1M tokens) if budget allows
    - [ ] Verify tests pass with model setup
- [ ] **3.4 Context-Aware Embedding Templates**
  - [ ] **Create embedding text templates:**
    - [ ] Verse template: `Chapter {N} Verse {M} | Sanskrit: {text} | Transliteration: {iast} | English: {en} | Hindi: {hi}`
    - [ ] Commentary template: `Chapter {N} Verse {M} ({verse_id}) | {Author}'s {type} | Verse: {translation} | Commentary: {text} | Concepts: {keywords}`
    - [ ] Q&A template: `Question: {q} | Related Verses: {verses} | Answer: {snippet} | Topics: {keywords}`
    - [ ] Impact: +38% precision, +129% cross-lingual accuracy vs. naive text-only embeddings
  - [ ] **Write template unit tests:**
    - [ ] Test verse template with multilingual content
    - [ ] Test commentary template with all 22 scholars
    - [ ] Test Q&A template with sample questions
    - [ ] Verify template output format consistency
- [ ] **3.5 Chunk Size Optimization**
  - [ ] **Write chunk optimization tests:**
    - [ ] Test short chunk enrichment (<100 chars)
    - [ ] Test optimal chunk handling (100-1,200 chars)
    - [ ] Test long chunk splitting (>1,200 chars with overlap)
  - [ ] **Implement chunk size optimization:**
    - [ ] Enrich short chunks (~2,490 chunks): Add verse context to prevent sparse embeddings
    - [ ] Handle optimal chunks (~14,428 chunks): Minimal processing with verse anchor
    - [ ] Split long chunks (~3,895 chunks): Semantic splitting with 100-char overlap
  - [ ] **Verify chunk optimization quality:**
    - [ ] Run tests on sample of each chunk size category
    - [ ] Validate context preservation in split chunks
    - [ ] Check embedding quality metrics per chunk type
- [ ] **3.6 Batch Embedding Generation**
  - [ ] **Implement batch processing infrastructure:**
    - [ ] Batch processing with progress tracking (tqdm)
    - [ ] Checkpointing every 1,000 embeddings for resumption
    - [ ] Error handling with retry logic (exponential backoff)
    - [ ] Embedding cache (hash-based) to avoid regeneration
  - [ ] **Generate embeddings for all content types:**
    - [ ] 719 verse embeddings with multilingual content (Sanskrit/IAST/English/Hindi)
    - [ ] ~22,000 commentary embeddings with context enrichment (from 20,813 chunks after splitting)
    - [ ] 3,500 Q&A pair embeddings with question context
    - [ ] Total: ~26,000 embeddings, estimated time: <45 minutes
  - [ ] **Run full validation test suite:**
    - [ ] Cross-lingual retrieval ≥85%
    - [ ] Author-specific search ≥90%
    - [ ] Short chunk context ≥80%
    - [ ] Semantic similarity ≥0.85
- [ ] **3.7 Vector Database Indexing**
  - [ ] Set up Chroma database for development
  - [ ] Create indexes for verses, commentaries, and Q&A pairs
  - [ ] Implement metadata filtering and search capabilities
  - [ ] Create database backup and recovery procedures
- [ ] **3.8 Q&A Dataset Preparation**
  - [ ] Parse Bhagavad-Gita-QA CSV files (3,500 Q&A pairs)
  - [ ] Create stratified test sets covering all 18 chapters
  - [ ] Implement ground truth validation system
  - [ ] Set up evaluation dataset management

### 4.0 **Phase 1: Basic Retrieval Agent (TDD)**
- [ ] **4.1 Retrieval Test Suite**
  - [ ] Write unit tests for semantic search functionality
  - [ ] Create integration tests for vector database operations
  - [ ] Implement test fixtures with sample data
  - [ ] Set up test coverage reporting (target: 90%+)
- [ ] **4.2 Semantic Search Implementation**
  - [ ] Implement similarity search for thematic queries
  - [ ] Create query preprocessing and normalization
  - [ ] Handle multilingual query processing
  - [ ] Optimize search parameters and ranking
- [ ] **4.3 Exact Verse Lookup**
  - [ ] Implement direct chapter/verse number lookup
  - [ ] Create verse reference parsing (e.g., "Chapter 2, Verse 47")
  - [ ] Handle various input formats and edge cases
  - [ ] Add validation for verse number ranges
- [ ] **4.4 Source Attribution System**
  - [ ] Implement metadata tracking for retrieved content
  - [ ] Create citation formatting (chapter/verse + commentary author)
  - [ ] Handle multiple source attribution in responses
  - [ ] Add source credibility scoring
- [ ] **4.5 Confidence Scoring**
  - [ ] Implement confidence calculation based on similarity scores
  - [ ] Create threshold-based response filtering
  - [ ] Add uncertainty handling ("I don't know" responses)
  - [ ] Implement confidence-based source ranking

### 5.0 **Phase 2: Query Classification & Routing**
- [ ] **5.1 Query Classification Agent**
  - [ ] Implement query type classification (verse lookup vs. thematic vs. philosophical)
  - [ ] Create classification training data and examples
  - [ ] Implement few-shot learning for classification
  - [ ] Add classification confidence scoring
- [ ] **5.2 Intelligent Routing System**
  - [ ] Create router agent for directing queries to appropriate handlers
  - [ ] Implement routing logic based on query classification
  - [ ] Add fallback mechanisms for ambiguous queries
  - [ ] Create routing decision logging and monitoring
- [ ] **5.3 Context Tracking**
  - [ ] Implement conversation history management
  - [ ] Create context window optimization
  - [ ] Handle multi-turn conversation context
  - [ ] Add context summarization for long conversations
- [ ] **5.4 LangGraph Workflow Integration**
  - [ ] Set up LangGraph state management
  - [ ] Create workflow orchestration for classification → routing → retrieval
  - [ ] Implement agent communication protocols
  - [ ] Add workflow visualization and debugging

### 6.0 **Phase 3: Synthesis Agent & Multi-Source Responses**
- [ ] **6.1 Synthesis Agent Implementation**
  - [ ] Create agent for combining multiple sources into coherent responses
  - [ ] Implement prompt engineering for synthesis tasks
  - [ ] Handle conflicting commentary interpretations
  - [ ] Add synthesis quality validation
- [ ] **6.2 Multi-Source Integration**
  - [ ] Implement logic for combining verse text + multiple commentaries
  - [ ] Create weighted synthesis based on source credibility
  - [ ] Handle synthesis of related verses for thematic queries
  - [ ] Add synthesis traceability and explainability
- [ ] **6.3 Response Formatting**
  - [ ] Create standardized response format with sections
  - [ ] Implement proper citation formatting and linking
  - [ ] Add response length optimization and summarization
  - [ ] Create response validation against source texts
- [ ] **6.4 Philosophical Query Handling**
  - [ ] Implement multi-verse synthesis for complex philosophical questions
  - [ ] Create contextual guidance generation
  - [ ] Handle modern life application of ancient teachings
  - [ ] Add ethical considerations and cultural sensitivity

### 7.0 **Phase 4: Validator Agent & Faithfulness Checking**
- [ ] **7.1 Validator Agent Implementation**
  - [ ] Create agent for validating response faithfulness to source texts
  - [ ] Implement hallucination detection algorithms
  - [ ] Add fact-checking against original verses and commentaries
  - [ ] Create validation confidence scoring
- [ ] **7.2 Hallucination Detection**
  - [ ] Implement LLM-based hallucination detection
  - [ ] Create pattern recognition for fabricated information
  - [ ] Add source attribution validation
  - [ ] Implement response flagging and correction mechanisms
- [ ] **7.3 Quality Assurance Pipeline**
  - [ ] Create automated quality checks for all responses
  - [ ] Implement response ranking and filtering
  - [ ] Add human-in-the-loop validation for edge cases
  - [ ] Create quality metrics tracking and reporting
- [ ] **7.4 Feedback Loop Integration**
  - [ ] Implement feedback collection from validation failures
  - [ ] Create continuous improvement mechanisms
  - [ ] Add validation rule refinement based on performance
  - [ ] Implement A/B testing for validation strategies

### 9.0 **Evaluation Pipeline & LangSmith Integration**
- [ ] **9.1 Automated Evaluation System**
  - [ ] Implement evaluation pipeline for 500-question test set
  - [ ] Create metrics calculation (accuracy, relevance, faithfulness)
  - [ ] Add response time measurement and optimization
  - [ ] Implement evaluation result visualization and reporting
- [ ] **9.2 LangSmith Integration**
  - [ ] Set up LangSmith project and dataset management
  - [ ] Implement full tracing for all agent workflows
  - [ ] Create evaluation runs with automated scoring
  - [ ] Add performance monitoring and alerting
- [ ] **9.3 Continuous Integration**
  - [ ] Set up automated evaluation on code changes
  - [ ] Create regression testing for performance metrics
  - [ ] Implement evaluation result comparison and trending
  - [ ] Add evaluation failure notifications and debugging
- [ ] **9.4 Benchmarking & Comparison**
  - [ ] Create baseline performance benchmarks
  - [ ] Implement comparison across different LLM providers
  - [ ] Add evaluation of different prompt strategies
  - [ ] Create performance improvement tracking
- [ ] **9.5 Chainlit Evaluation UI Integration** ⚠️ **DEPENDS ON: Task 2.0 (Chainlit Setup) must be complete**
  - [ ] Create Q&A dataset loader from Bhagavad-Gita-QA CSV files
  - [ ] Implement pagination for lazy-loading (50 queries per page)
  - [ ] Add dataset filtering by chapter (1-18), language (English/Hindi/Gujarati), query type
  - [ ] Display expected vs. actual responses side-by-side
  - [ ] Implement manual quality rating interface (1-5 star scale with text comments)
  - [ ] Show ground truth verse references alongside retrieved verses
  - [ ] Create evaluation results export (JSON with ratings, CSV for analysis)
  - [ ] Display evaluation progress tracking (X of Y queries reviewed)
  - [ ] Show aggregate evaluation statistics (avg rating, accuracy, relevance)
  - [ ] Integrate with automated evaluation pipeline results display
  - [ ] Add batch evaluation mode for running multiple queries sequentially

### 8.0 **API Layer & CLI Interface**
- [ ] **8.1 FastAPI Implementation**
  - [ ] Create REST API endpoints (/query, /verse, /evaluate, /metrics)
  - [ ] Implement proper error handling and status codes
  - [ ] Add API documentation with OpenAPI/Swagger
  - [ ] Create API authentication and rate limiting
- [ ] **8.2 CLI Interface**
  - [ ] Implement interactive chatbot CLI
  - [ ] Add command-line evaluation pipeline runner
  - [ ] Create conversation history export functionality
  - [ ] Implement CLI configuration and setup tools
- [ ] **8.3 Session Management**
  - [ ] Implement conversation history storage
  - [ ] Create session-based context tracking
  - [ ] Add conversation export and sharing features
  - [ ] Implement session cleanup and management
- [ ] **8.4 API Testing & Documentation**
  - [ ] Create comprehensive API test suite
  - [ ] Add API performance testing and load testing
  - [ ] Create user documentation and examples
  - [ ] Implement API monitoring and health checks

### 10.0 **Multilingual Support & Language Detection**
- [ ] **10.1 Language Detection**
  - [ ] Implement automatic language detection for queries
    - [ ] Note: multilingual-e5-large provides language-agnostic embeddings, reducing need for explicit detection
    - [ ] Cross-lingual retrieval works natively (Hindi query → English content without translation)
  - [ ] Create language-specific preprocessing pipelines
  - [ ] Handle mixed-language queries and code-switching
  - [ ] Add language detection accuracy validation
  - [ ] Validate cross-lingual retrieval ≥85% accuracy (leveraging embedding model capability)
- [ ] **10.2 Hindi Support**
  - [ ] Implement Hindi query processing and response generation
  - [ ] Create Hindi-specific prompt templates
  - [ ] Add Hindi text normalization and validation
  - [ ] Implement Hindi-Sanskrit verse integration
- [ ] **10.3 Translation Pipeline**
  - [ ] Create LLM-based translation for cross-language queries
  - [ ] Implement translation quality validation
  - [ ] Add cultural context preservation in translations
  - [ ] Create translation caching and optimization
- [ ] **10.4 Multilingual Evaluation**
  - [ ] Create evaluation sets for Hindi queries
  - [ ] Implement cross-language response quality assessment
  - [ ] Add language-specific performance metrics
  - [ ] Create multilingual benchmarking tools

### 11.0 **Performance Optimization & Monitoring**
- [ ] **11.1 Response Time Optimization**
  - [ ] Implement query result caching strategies
  - [ ] Optimize vector database queries and indexing
  - [ ] Add response streaming for long philosophical syntheses
  - [ ] Create performance profiling and bottleneck identification
- [ ] **11.2 Scalability Improvements**
  - [ ] Implement horizontal scaling for vector database
  - [ ] Add load balancing for API endpoints
  - [ ] Create database connection pooling and optimization
  - [ ] Implement async processing for evaluation pipelines
- [ ] **11.3 Monitoring & Alerting**
  - [ ] Set up comprehensive system monitoring
  - [ ] Create performance dashboards and metrics
  - [ ] Implement alerting for system failures and degradation
  - [ ] Add user experience monitoring and analytics
- [ ] **11.4 Production Readiness**
  - [ ] Create deployment scripts and containerization
  - [ ] Implement production configuration management
  - [ ] Add backup and disaster recovery procedures
  - [ ] Create production monitoring and maintenance procedures

---

## Implementation Timeline (REVISED - Chainlit First)

### **Week 1: Foundation Setup** ✅ PARTIALLY COMPLETE
- Tasks 1.1-1.4 (Complete foundation setup) ✅ DONE
- Tasks 3.1-3.2 (Data parsing basics) ✅ DONE

### **Week 2: Chainlit UI Development** 🎯 CURRENT PRIORITY
- **Task 2.0** (Chainlit Development Interface with mock agents)
  - Build visual testing framework BEFORE data pipeline
  - Enable immediate LangGraph agent flow testing
  - Set up A/B testing and metrics dashboards

### **Week 3: Data Pipeline**
- Tasks 3.3-3.5 (Embeddings, Vector DB, Q&A prep)
- Test data integration through Chainlit UI

### **Week 4-5: Agent Development with Live Testing**
- Tasks 4.0-5.0 (Retrieval + Classification agents)
- Use Chainlit for immediate visual feedback on routing decisions

### **Week 6-7: Advanced Agent Features**
- Tasks 6.0-7.0 (Synthesis + Validator agents)
- Test multi-agent workflows in Chainlit
- Task 9.0 (Evaluation pipeline with Chainlit UI integration)

### **Week 8: API & Production Readiness**
- Task 8.0 (API, CLI)
- Tasks 10.0-11.0 (Multilingual, Optimization)

## Success Metrics by Phase

### **Phase 1 Success Criteria:**
- [ ] Can retrieve relevant verses for 90%+ of test queries (increased from 80% based on context-aware embeddings)
- [ ] **Embedding Quality Metrics:**
  - [ ] Cross-lingual retrieval accuracy ≥85% (Hindi query → English content)
  - [ ] Author-specific search accuracy ≥90% ("Shankaracharya on X" → Shankaracharya commentaries)
  - [ ] Short chunk retrieval quality ≥80% (chunks <100 chars retrieve with adequate context)
  - [ ] Semantic similarity for philosophical queries ≥0.85 average score
- [ ] Source attribution working correctly
- [ ] Basic confidence scoring implemented

### **Phase 2 Success Criteria:**
- [ ] Query classification accuracy >90%
- [ ] Proper routing to appropriate retrieval methods
- [ ] Context tracking for multi-turn conversations

### **Phase 3 Success Criteria:**
- [ ] Synthesis agent produces coherent responses
- [ ] Multiple commentary sources properly integrated
- [ ] Response quality meets faithfulness requirements

### **Phase 4 Success Criteria:**
- [ ] Validator agent catches hallucinations
- [ ] Overall system accuracy >90%
- [ ] Performance targets met (<10s for complex queries)

### **Chainlit Development Interface Success Criteria:**
- [ ] Chainlit UI displays all agent execution steps in real-time with visual indicators
- [ ] Agent routing decisions and intermediate steps visible for debugging
- [ ] Testing velocity reduced by ≥50% compared to CLI/API testing (measured by time to test query change)
- [ ] Debugging efficiency improved by ≥60% with visual agent tracing (measured by time to identify routing issues)
- [ ] A/B testing successfully compares Claude vs GPT-4 responses side-by-side
- [ ] Evaluation UI supports manual review and rating of ≥20 queries per hour
- [ ] Session isolation working correctly (verified: no cross-session data leakage)
- [ ] Conversation export functionality working for all formats (JSON/Markdown/CSV)
- [ ] Performance metrics dashboard displays response time, confidence, tokens, cache hits
- [ ] Developer adoption ≥80% for interactive testing (measured by Chainlit session logs vs API calls)
- [ ] Language toggle (English/Hindi) working correctly with proper response generation
- [ ] Q&A dataset filtering by chapter, language, query type functional
- [ ] ≥100 side-by-side LLM comparisons performed during development phase

---

**Status**: Task list reviewed and improved (2025-10-13).

**Major Improvements Applied:**
1. ✅ Split Task 3.3 (Embeddings) from 23 → 4 tasks with 6-12 items each
2. ✅ Added Task 2.6 (Chainlit-Agent Integration Updates) with 24 items
3. ✅ Enforced TDD structure (tests first) across all data/agent tasks
4. ✅ Added comprehensive Dependencies section with critical path analysis
5. ✅ Added Notes section with TDD workflow, commit protocol, testing strategy
6. ✅ Added 34 missing test files to Relevant Files section
7. ✅ Clarified deferred tasks (1.2, 1.4) with explicit forward references

**Total Tasks**: 52 major sub-tasks across 11 categories
- 1.0: Infrastructure (4 tasks) ✅ COMPLETE
- 2.0: Chainlit UI (6 tasks) 🎯 NEXT
- 3.0: Data Pipeline (8 tasks) - was 5, split embeddings into 3.3-3.6, added 3.7-3.8
- 4.0: Retrieval Agent (5 tasks)
- 5.0: Classification & Routing (4 tasks)
- 6.0: Synthesis Agent (4 tasks)
- 7.0: Validator Agent (4 tasks)
- 8.0: API & CLI (4 tasks)
- 9.0: Evaluation & LangSmith (5 tasks)
- 10.0: Multilingual (4 tasks)
- 11.0: Optimization (4 tasks)

**Estimated Timeline**: 8 weeks (REVISED: Chainlit in Week 2, before data pipeline)

**Current Status**:
- ✅ Task 1.0: Infrastructure (COMPLETE - 1.1-1.4, some deferred per Dependencies section)
- ✅ Task 3.1-3.2: Data Parsing & Preprocessing (COMPLETE)
- 🎯 **Next Step**: Task 2.1 - Chainlit Setup & Basic Integration

**Key Change**: Moved Chainlit UI from Week 7-8 to Week 2 to enable visual testing of LangGraph agents as we build them.

---

## Usage Instructions

1. **Start Implementation**: Begin with Task 1.1 and work through systematically
2. **Track Progress**: Check off completed sub-tasks as you progress
3. **Follow TDD**: Write tests first for each component
4. **Use Process-Task-List**: Apply `@process-task-list.md` workflow for systematic execution
5. **Maintain Quality**: Ensure 90%+ test coverage and proper documentation

**Related Files:**
- `0001-prd-bhagavad-gita-chatbot.md` - Original PRD
- `tasks-0001-prd-bhagavad-gita-chatbot.md` - High-level task summary
- `process-task-list.md` - Task execution workflow
