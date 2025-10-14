# Task List: Phase 1 - Chainlit UI with Mock Agents

**Parent PRD**: 0001-prd-bhagavad-gita-chatbot.md (Task 2.0 simplified)
**Duration**: 5 days
**Goal**: Build minimal Chainlit UI for visual LangGraph agent testing with mock workflows
**Subagent Role**: Chainlit Developer (UI/UX focus, frontend visualization)
**Dependencies**: Task List 0003 (Common Schema) must be complete ✅
**Parallel With**: Task List 0005 (Data Pipeline) 🟢

---

## Relevant Files

### New Files to Create

**UI Layer**:
- `src/bhagavad_gita_chatbot/ui/__init__.py` - UI package initialization
- `src/bhagavad_gita_chatbot/ui/app.py` - Main Chainlit application
- `src/bhagavad_gita_chatbot/ui/mock_workflow.py` - Mock agent workflow for testing

**Configuration**:
- `.chainlit/config.toml` - Chainlit configuration (theme, port, session settings)
- `.chainlit/.chainlit.toml` (auto-generated, git-ignored)

**Testing**:
- `tests/test_chainlit_ui.py` - Chainlit UI tests (setup, mock agents, workflow)

### Files to Modify

- `pyproject.toml` - Add Chainlit dependency ONLY (do not modify other dependencies)
- `.env.example` - Add UI configuration flags ONLY (do not modify other settings)
- `.gitignore` - Add `.chainlit/.chainlit.toml` (auto-generated file)

### Notes

- **File Ownership**: This subagent owns `src/bhagavad_gita_chatbot/ui/` directory ONLY
- **Schema Usage**: Import types from `src/bhagavad_gita_chatbot/core/types.py` (READ ONLY, do not modify)
- **Mock Data Requirement**: All mock data MUST conform to `WorkflowState`, `VerseData`, `ClassificationResult` schemas
- **TDD**: Follow RED → GREEN → REFACTOR cycle for all functions
- **Type Hints**: Required on all functions: `def func(x: int) -> str:`
- **Defensive Coding**: Input validation, error handling, logging
- **Test Naming**: `test_should_[result]_when_[condition]()`
- **Test Coverage**: Target ≥90% coverage for `ui/` module
- **Run Tests**: `pytest tests/test_chainlit_ui.py -v --cov=src/bhagavad_gita_chatbot/ui`
- **PR Schedule**: Odd days (Days 1, 3, 5) to avoid conflicts with Data Pipeline agent
- **Daily Sync**: 5-minute check-in with Data Pipeline agent to coordinate

---

## Tasks

- [ ] **1.0 Chainlit Setup** (2 days)
  - [ ] 1.1 Install Chainlit package
    - [ ] Add `chainlit>=1.0.0` to `pyproject.toml` dependencies
    - [ ] Run `uv sync` to install package
    - [ ] Verify installation: `chainlit --version`
  - [ ] 1.2 Create UI package structure
    - [ ] Create `src/bhagavad_gita_chatbot/ui/__init__.py`
    - [ ] Add module docstring: "Chainlit development UI for visual agent testing"
    - [ ] Export main components: `__all__ = ["app", "mock_workflow"]`
  - [ ] 1.3 Create main Chainlit application
    - [ ] Create `src/bhagavad_gita_chatbot/ui/app.py`
    - [ ] Import Chainlit: `import chainlit as cl`
    - [ ] Import types from `core.types`: `from bhagavad_gita_chatbot.core.types import WorkflowState, VerseData, ClassificationResult`
    - [ ] Add module docstring explaining development UI purpose
  - [ ] 1.4 Set up Chainlit configuration
    - [ ] Create `.chainlit/config.toml`
    - [ ] Configure settings:
      ```toml
      [project]
      name = "Bhagavad Gita Chatbot - Development UI"
      public = false

      [UI]
      name = "Gita Chatbot"
      default_theme = "light"

      [features]
      multi_modal = false
      latex = false
      ```
    - [ ] Add `.chainlit/.chainlit.toml` to `.gitignore` (auto-generated file)
  - [ ] 1.5 Implement `@on_chat_start` handler
    - [ ] Define async function: `async def on_chat_start() -> None:`
    - [ ] Initialize session: `cl.user_session.set("session_id", str(uuid.uuid4()))`
    - [ ] Send welcome message with development banner:
      ```python
      await cl.Message(
          content="""# 🧪 Development Testing Interface

      **Status**: Mock Agent Mode

      This UI is for **visual testing of LangGraph agent workflows**.
      Real agents will be integrated in Phase 3.

      **Features**:
      - Visual agent execution steps (Classifier → Retrieval → Synthesis → Validator)
      - Agent routing decision display
      - Intermediate output visualization
      - Performance metrics tracking

      **Try a query**:
      - "Show me BG 2.47" (verse lookup)
      - "What is karma yoga?" (thematic)
      - "How do I deal with anxiety?" (philosophical)
      """,
          author="system"
      ).send()
      ```
    - [ ] Add type hints and defensive coding
  - [ ] 1.6 Implement `@on_message` handler (basic echo for testing)
    - [ ] Define async function: `async def on_message(message: cl.Message) -> None:`
    - [ ] Add input validation (non-empty message)
    - [ ] Echo message back (temporary, will be replaced with workflow in Task 2.0)
    - [ ] Add type hints
  - [ ] 1.7 Configure WebSocket streaming
    - [ ] Set `streaming=True` in Chainlit config
    - [ ] Test real-time message updates
    - [ ] Verify no UI freezing during long operations
  - [ ] 1.8 Add environment configuration
    - [ ] Add to `.env.example`:
      ```bash
      # Chainlit Development UI
      ENABLE_CHAINLIT_UI=true  # Set to false in production
      CHAINLIT_PORT=8000
      CHAINLIT_HOST=0.0.0.0
      ```
    - [ ] Load environment variables in `app.py`
    - [ ] Add startup check: Exit if `ENABLE_CHAINLIT_UI=false`
  - [ ] 1.9 Write basic Chainlit UI tests
    - [ ] Create `tests/test_chainlit_ui.py`
    - [ ] `test_should_initialize_session_when_chat_starts()`
    - [ ] `test_should_send_welcome_message_with_banner()`
    - [ ] `test_should_echo_message_in_basic_handler()`
    - [ ] `test_should_validate_message_input()`
  - [ ] 1.10 Test Chainlit setup manually
    - [ ] Run: `chainlit run src/bhagavad_gita_chatbot/ui/app.py`
    - [ ] Open browser: `http://localhost:8000`
    - [ ] Verify welcome message displays
    - [ ] Send test message, verify echo response
    - [ ] Check WebSocket streaming works (no delays)
  - [ ] 1.11 Run automated tests
    ```bash
    pytest tests/test_chainlit_ui.py -v
    ```
  - [ ] 1.12 Run Ruff
    ```bash
    ruff check src/bhagavad_gita_chatbot/ui/
    ```

- [ ] **2.0 Mock Agent Visualization** (3 days)
  - [ ] 2.1 Create mock workflow module
    - [ ] Create `src/bhagavad_gita_chatbot/ui/mock_workflow.py`
    - [ ] Import types: `from bhagavad_gita_chatbot.core.types import WorkflowState, VerseData, ClassificationResult, AgentMetrics`
    - [ ] Import Chainlit: `import chainlit as cl`
    - [ ] Add module docstring explaining mock workflow purpose
  - [ ] 2.2 Implement mock Classifier Agent
    - [ ] Define `async def mock_classifier_agent(query: str) -> ClassificationResult:`
    - [ ] Query type detection logic (simple keyword matching):
      - "BG", "chapter", "verse" → `verse_lookup`
      - "what is", "tell me about", "explain" → `thematic`
      - "how do I", "should I", "help me" → `philosophical`
      - Default → `thematic`
    - [ ] Return `ClassificationResult` conforming to schema:
      ```python
      {
          "query_type": detected_type,
          "confidence": 0.85 + random.uniform(0, 0.15),  # 0.85-1.0 range
          "reasoning": f"Query contains keywords indicating {detected_type}"
      }
      ```
    - [ ] Add Chainlit step visualization:
      ```python
      async with cl.Step(name="🔍 Classifier Agent", type="tool") as step:
          step.input = query
          result = # classification logic
          step.output = f"Type: {result['query_type']} | Confidence: {result['confidence']:.0%}"
          return result
      ```
    - [ ] Add defensive coding (input validation, error handling)
    - [ ] Add type hints
  - [ ] 2.3 Implement mock Retrieval Agent
    - [ ] Define `async def mock_retrieval_agent(query: str, classification: ClassificationResult) -> list[VerseData]:`
    - [ ] Create mock verse database (5-10 sample verses):
      ```python
      MOCK_VERSES = [
          {
              "chapter": 2, "verse": 47,
              "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
              "transliteration": "karmaṇy-evādhikāras-te mā phaleṣu kadācana",
              "english": "Your right is to work only, but never to its fruits.",
              "hindi": "तुम्हारा अधिकार केवल कर्म में है, फल में नहीं।",
              "similarity": 0.92,
              "author": "Original Verse",
              "type": "verse",
              "metadata": {"keywords": ["karma", "duty", "action"], "source": "verses"}
          },
          # ... more mock verses
      ]
      ```
    - [ ] Retrieval logic:
      - For `verse_lookup`: Return specific verse if found
      - For `thematic`/`philosophical`: Return 3-5 relevant mock verses
    - [ ] Add Chainlit step visualization:
      ```python
      async with cl.Step(name="📚 Retrieval Agent", type="tool") as step:
          step.input = f"Query Type: {classification['query_type']}"
          results = # retrieval logic
          step.output = f"Retrieved {len(results)} verses | Avg Similarity: {avg_similarity:.0%}"
          return results
      ```
    - [ ] Verify all returned `VerseData` conforms to schema
    - [ ] Add defensive coding
  - [ ] 2.4 Implement mock Synthesis Agent
    - [ ] Define `async def mock_synthesis_agent(query: str, verses: list[VerseData]) -> str:`
    - [ ] Generate coherent mock response (200-300 words):
      - Include query context
      - Reference retrieved verses
      - Add citations in format: `BG {chapter}.{verse} ({author})`
    - [ ] Add Chainlit step visualization:
      ```python
      async with cl.Step(name="✍️ Synthesis Agent", type="llm") as step:
          step.input = f"Synthesizing from {len(verses)} verses"
          response = # synthesis logic
          step.output = response[:200] + "..." if len(response) > 200 else response

          # Token-by-token streaming simulation
          msg = cl.Message(content="")
          await msg.send()
          for word in response.split():
              await msg.stream_token(word + " ")
              await asyncio.sleep(0.05)  # Simulate typing
          await msg.update()

          return response
      ```
    - [ ] Add defensive coding
  - [ ] 2.5 Implement mock Validator Agent
    - [ ] Define `async def mock_validator_agent(response: str, verses: list[VerseData]) -> float:`
    - [ ] Mock validation logic (always passes with high confidence):
      - Check response length (>50 words → higher confidence)
      - Check citations present → higher confidence
      - Return confidence: 0.90-0.98 range
    - [ ] Add Chainlit step visualization:
      ```python
      async with cl.Step(name="✅ Validator Agent", type="tool") as step:
          step.input = f"Validating response ({len(response)} chars)"
          confidence = # validation logic
          status = "PASSED" if confidence > 0.85 else "WARNING"
          step.output = f"Validation: {status} | Confidence: {confidence:.0%}"
          return confidence
      ```
    - [ ] Add defensive coding
  - [ ] 2.6 Create orchestrated mock workflow
    - [ ] Define `async def run_mock_workflow(query: str) -> WorkflowState:`
    - [ ] Execute agents in sequence:
      ```python
      start_time = time.time()

      # Step 1: Classify
      classification = await mock_classifier_agent(query)

      # Step 2: Retrieve
      verses = await mock_retrieval_agent(query, classification)

      # Step 3: Synthesize
      response = await mock_synthesis_agent(query, verses)

      # Step 4: Validate
      validation_confidence = await mock_validator_agent(response, verses)

      total_time = time.time() - start_time
      ```
    - [ ] Build `WorkflowState` conforming to schema:
      ```python
      state: WorkflowState = {
          "query": query,
          "language": "en",  # Mock: always English
          "classification": classification,
          "retrieved_verses": verses,
          "final_response": response,
          "total_time": total_time,
          "_metrics": {
              "timing": {"classifier": 0.3, "retrieval": 0.5, "synthesis": 2.0, "validator": 0.2, "total": total_time},
              "tokens": {"classifier": 150, "synthesis": 800, "validator": 200, "total": 1150},
              "cache": {"retrieval_cache": "miss", "synthesis_cache": "miss"},
              "confidence": {"retrieval": 0.92, "synthesis": 0.88, "validator": validation_confidence}
          }
      }
      ```
    - [ ] Return `WorkflowState`
    - [ ] Add error handling (wrap in try/except)
  - [ ] 2.7 Integrate workflow with `@on_message` handler
    - [ ] Update `app.py` `@on_message` handler:
      ```python
      from bhagavad_gita_chatbot.ui.mock_workflow import run_mock_workflow

      @cl.on_message
      async def on_message(message: cl.Message):
          # Run mock workflow
          state = await run_mock_workflow(message.content)

          # Display final response
          await cl.Message(
              content=state["final_response"],
              author="assistant"
          ).send()
      ```
  - [ ] 2.8 Add agent routing visualization
    - [ ] Create routing diagram in UI:
      ```python
      await cl.Message(
          content=f"""**Agent Flow**: Query → 🔍 Classifier ({classification['query_type']}) → 📚 Retrieval ({len(verses)} verses) → ✍️ Synthesis → ✅ Validator (✓ Passed)""",
          author="system"
      ).send()
      ```
  - [ ] 2.9 Add execution timeline
    - [ ] Display timing breakdown:
      ```python
      await cl.Message(
          content=f"""**Performance**:
      - Classifier: {metrics['timing']['classifier']:.2f}s
      - Retrieval: {metrics['timing']['retrieval']:.2f}s
      - Synthesis: {metrics['timing']['synthesis']:.2f}s
      - Validator: {metrics['timing']['validator']:.2f}s
      - **Total**: {metrics['timing']['total']:.2f}s
      """,
          author="system"
      ).send()
      ```
  - [ ] 2.10 Add error handling visualization
    - [ ] Simulate agent failure (10% random chance):
      ```python
      if random.random() < 0.1:
          raise Exception("Mock agent failure for testing")
      ```
    - [ ] Display error in UI:
      ```python
      except Exception as e:
          await cl.Message(
              content=f"❌ **Workflow Error**: {str(e)}\n\nThis is a simulated error for testing error handling.",
              author="error"
          ).send()
      ```
  - [ ] 2.11 Create 5 sample queries for testing
    - [ ] Sample 1: Verse lookup - "Show me BG 2.47"
    - [ ] Sample 2: Thematic - "What is karma yoga?"
    - [ ] Sample 3: Philosophical - "How do I deal with anxiety?"
    - [ ] Sample 4: Hindi - "कर्म योग क्या है?"
    - [ ] Sample 5: Edge case - "" (empty query)
  - [ ] 2.12 Test all 5 queries manually
    - [ ] Run Chainlit: `chainlit run src/bhagavad_gita_chatbot/ui/app.py`
    - [ ] Execute each sample query
    - [ ] Verify all 4 agent steps display
    - [ ] Verify routing visualization works
    - [ ] Verify performance metrics display
    - [ ] Verify error handling (trigger mock failure)
  - [ ] 2.13 Write comprehensive tests
    - [ ] `test_should_classify_verse_lookup_when_bg_reference()`
    - [ ] `test_should_classify_thematic_when_what_is_query()`
    - [ ] `test_should_classify_philosophical_when_how_do_i_query()`
    - [ ] `test_should_retrieve_specific_verse_when_verse_lookup()`
    - [ ] `test_should_retrieve_multiple_verses_when_thematic()`
    - [ ] `test_should_generate_coherent_response_with_citations()`
    - [ ] `test_should_validate_response_with_high_confidence()`
    - [ ] `test_should_return_workflow_state_conforming_to_schema()`
    - [ ] `test_should_display_all_agent_steps_in_ui()`
    - [ ] `test_should_handle_empty_query_gracefully()`
    - [ ] `test_should_display_error_when_agent_fails()`
  - [ ] 2.14 Verify mock data conforms to schema
    - [ ] Run type checker: `mypy src/bhagavad_gita_chatbot/ui/`
    - [ ] Verify `VerseData` structure matches schema
    - [ ] Verify `ClassificationResult` structure matches schema
    - [ ] Verify `WorkflowState` structure matches schema
  - [ ] 2.15 Run all tests
    ```bash
    pytest tests/test_chainlit_ui.py -v --cov=src/bhagavad_gita_chatbot/ui --cov-report=term-missing
    ```
  - [ ] 2.16 Verify test coverage ≥90%
    ```bash
    # Coverage should show ≥90% for ui/ module
    pytest tests/test_chainlit_ui.py --cov=src/bhagavad_gita_chatbot/ui --cov-report=html
    # Open htmlcov/index.html to review coverage
    ```
  - [ ] 2.17 Run Ruff
    ```bash
    ruff check src/bhagavad_gita_chatbot/ui/
    ruff format src/bhagavad_gita_chatbot/ui/
    ```
  - [ ] 2.18 Verify visual testing value
    - [ ] Document time to test query change: Mock workflow vs API testing
    - [ ] Target: ≥50% faster with visual UI
    - [ ] Record observations for Phase 3 planning

---

## Success Criteria

- ✅ Chainlit UI starts successfully: `chainlit run src/bhagavad_gita_chatbot/ui/app.py`
- ✅ All 4 mock agents display with visual steps (🔍 Classifier, 📚 Retrieval, ✍️ Synthesis, ✅ Validator)
- ✅ Agent routing visible in UI: "Query → Classifier → Retrieval → Synthesis → Validator"
- ✅ 5 sample queries execute successfully (verse lookup, thematic, philosophical, Hindi, edge case)
- ✅ Mock data 100% conforms to `core/types.py` schema (verified by type checker)
- ✅ Test coverage ≥90%: `pytest --cov-report=term-missing`
- ✅ All tests pass: `pytest tests/test_chainlit_ui.py -v`
- ✅ 0 Ruff issues: `ruff check src/bhagavad_gita_chatbot/ui/`
- ✅ Visual testing demonstrates value (measured: time to test query change)
- ✅ WebSocket streaming works (no UI freezing during agent execution)
- ✅ Error handling visualization works (simulated failures display correctly)

---

## Dependencies

**Blocked By**:
- Task List 0003 (Common Schema) - must complete first ✅

**Blocks**:
- None (Phase 3 integration happens later when real agents are built)

**Parallel With**:
- Task List 0005 (Data Pipeline) 🟢 - runs simultaneously

---

## Coordination Protocol

**Daily Sync** (5 minutes):
- Progress check with Data Pipeline agent
- Blocker identification
- Schema change requests (escalate if needed)

**PR Schedule**:
- Chainlit: Odd days (Days 1, 3, 5)
- Data: Even days (Days 2, 4)
- Reduces context switching for reviewer

**Integration Test** (Day 5 afternoon):
- Create `tests/integration/test_chainlit_with_real_data.py`
- Test Chainlit UI with real vector DB results from Data Pipeline
- Verify schema compatibility (no type errors)

---

## Integration Test Plan (Day 5)

- [ ] **Day 5 Morning**: Complete Task 2.0 independently
  - All tests passing
  - 0 Ruff issues
  - Coverage ≥90%

- [ ] **Day 5 Afternoon**: Integration test with Data Pipeline
  - [ ] Create `tests/integration/test_chainlit_with_real_data.py`
  - [ ] Import real vector DB client from Data Pipeline
  - [ ] Test: Chainlit can display real `VerseData` from vector DB search
  - [ ] Test: Schema compatibility (mock `WorkflowState` ↔ real `VerseData`)
  - [ ] Test: UI displays multilingual fields correctly (sanskrit, hindi, transliteration)
  - [ ] Verify no type errors when UI receives DB results

- [ ] **Day 5 Evening**: Merge to main
  - Both task lists marked complete
  - Phase 3 (Agent Development) ready to start Day 6

---

**Estimated Time**: 5 days
**Subagent Role**: Chainlit Developer
**Status**: Ready to execute after Task List 0003 complete
