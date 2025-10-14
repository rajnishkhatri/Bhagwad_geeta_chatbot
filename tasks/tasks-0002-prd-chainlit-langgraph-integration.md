# Task List: Chainlit + LangGraph Integration (Phases 1-4)

**Parent Task**: Full Integration with Multi-Turn Conversations
**Duration**: 4 weeks (17 working days after Phase 0 POC)
**Goal**: Integrate Chainlit UI with real LangGraph workflow, conversation memory, and persistent state
**Related PRD**: 0002-prd-chainlit-langgraph-integration.md
**Related Analysis**: analysis/chainlit-langgraph-integration-deep-dive.md
**Prerequisite**: Phase 0 POC completed successfully (tasks-0002-subtasks-chainlit-langgraph-poc.md)

---

## Relevant Files

### New Files to Create

**UI Layer**:
- `src/bhagavad_gita_chatbot/ui/config.py` - Configuration management with environment variable validation (FR9)
- `src/bhagavad_gita_chatbot/ui/real_workflow.py` - Real LangGraph workflow integration and streaming (FR1, FR5)
- `src/bhagavad_gita_chatbot/ui/conversation_memory.py` - RAG-enhanced conversation history with hybrid search (FR3)
- `src/bhagavad_gita_chatbot/ui/state_manager.py` - Database persistence and LangGraph checkpointing (FR4)

**Database Layer**:
- `alembic/versions/001_initial_schema.py` - Alembic migration for conversations and turns tables (FR4)
- `scripts/setup_database.sh` - Database setup automation script
- `scripts/verify_database.py` - Database verification and health check

**Infrastructure**:
- `docker-compose.yml` - PostgreSQL + pgvector container configuration (FR4)
- `alembic.ini` - Alembic configuration for migrations
- `alembic/env.py` - Alembic environment setup

**Documentation**:
- `docs/chainlit-langgraph-setup.md` - Complete setup guide with step-by-step instructions
- `docs/configuration-reference.md` - Environment variables and configuration options
- `docs/troubleshooting.md` - Common issues and solutions

**Testing**:
- `tests/test_config.py` - Configuration validation tests
- `tests/test_real_workflow.py` - Real workflow integration tests
- `tests/test_conversation_memory.py` - Conversation memory and search tests
- `tests/test_state_manager.py` - State persistence tests
- `tests/integration/test_full_integration.py` - End-to-end integration tests

### Files to Modify

- `src/bhagavad_gita_chatbot/ui/app.py` - Add workflow mode routing and real workflow handler (FR2)
- `src/bhagavad_gita_chatbot/ui/workflow.py` - Update to work with both mock and real modes (FR6)
- `.env.example` - Add database, LangGraph, and performance configuration variables (FR9)
- `pyproject.toml` - Add new dependencies (asyncpg, redis, langgraph-checkpoint, etc.)
- `README.md` - Update with setup instructions for real workflow mode

### Notes

- All new Python files should follow the defensive coding pattern established in Task 2.3
- Use type hints on all functions: `def func(x: int) -> str:`
- Test naming convention: `test_should_[result]_when_[condition]()`
- Run tests: `pytest tests/test_*.py -v`
- Database migrations: `alembic upgrade head`
- All configuration via environment variables (no hardcoded values)

---

## Tasks

- [ ] **1.0 Core Integration (Week 1 - 5 days)**
  - [ ] 1.1 Implement workflow mode toggle and configuration (FR2, FR9)
  - [ ] 1.2 Create real LangGraph workflow integration (FR1)
  - [ ] 1.3 Implement streaming adapter for agent visibility (FR5)
  - [ ] 1.4 Add basic error handling and retry (FR7)
  - [ ] 1.5 Test end-to-end real workflow execution

- [ ] **2.0 Conversation Memory (Week 2 - 5 days)**
  - [ ] 2.1 Setup database infrastructure (FR4)
  - [ ] 2.2 Implement conversation memory with hybrid search (FR3)
  - [ ] 2.3 Create state manager with checkpointing (FR4)
  - [ ] 2.4 Integrate multi-turn context into workflow (FR3)
  - [ ] 2.5 Implement session management (FR8)

- [ ] **3.0 Metrics Integration (Week 3 - 3 days)**
  - [ ] 3.1 Extract real metrics from LangGraph execution (FR6)
  - [ ] 3.2 Integrate Task 2.3 features with real workflow (FR6)
  - [ ] 3.3 Update dashboard with real-time metrics (FR6)

- [ ] **4.0 Polish & Testing (Week 4 - 4 days)**
  - [ ] 4.1 Implement comprehensive error handling (FR7)
  - [ ] 4.2 Optimize performance and connection pooling
  - [ ] 4.3 Create documentation and setup guides
  - [ ] 4.4 Perform integration testing and validation

---

## 1.0 Core Integration (Week 1 - 5 days)

### 1.1 Implement Workflow Mode Toggle and Configuration (FR2, FR9)

**Goal**: Enable switching between mock and real workflows via environment variables

**Sub-tasks**:
- [ ] 1.1.1: Create `src/bhagavad_gita_chatbot/ui/config.py`
  - [ ] Define `get_workflow_mode() -> Literal["mock", "real"]`
  - [ ] Implement environment variable validation
  - [ ] Add `validate_config()` for startup checks
  - [ ] Define configuration dataclass with all settings
  - [ ] Add logging for active configuration

- [ ] 1.1.2: Update `.env.example` with new variables
  ```bash
  # Workflow Configuration
  WORKFLOW_MODE=mock                    # Options: mock, real

  # Database Configuration (required for real mode)
  DATABASE_URL=postgresql://chatbot:password@localhost:5432/bhagavad_gita_chatbot
  DB_POOL_SIZE=10
  DB_POOL_TIMEOUT=30

  # Performance Configuration
  QUERY_TIMEOUT=10
  SESSION_TIMEOUT=3600
  CONVERSATION_HISTORY_LIMIT=3

  # LangGraph Configuration
  LANGGRAPH_TRACING=true
  LANGGRAPH_PROJECT=bhagavad-gita-chatbot
  ```

- [ ] 1.1.3: Modify `src/bhagavad_gita_chatbot/ui/app.py`
  - [ ] Import `get_workflow_mode()` from config
  - [ ] Add workflow mode banner in `@on_chat_start`
  - [ ] Display mode indicator: "🟡 MOCK MODE" or "🟢 REAL MODE"
  - [ ] Call `validate_config()` at application startup

- [ ] 1.1.4: Write tests in `tests/test_config.py`
  - [ ] `test_should_return_mock_when_mode_not_set()`
  - [ ] `test_should_return_real_when_mode_is_real()`
  - [ ] `test_should_raise_error_when_invalid_mode()`
  - [ ] `test_should_validate_required_vars_for_real_mode()`
  - [ ] `test_should_allow_mock_mode_without_database_url()`

**Acceptance Criteria**:
- ✅ Environment variable `WORKFLOW_MODE` controls workflow selection
- ✅ Config validation fails fast with clear error messages on missing required vars
- ✅ Workflow mode indicator displays in Chainlit UI
- ✅ All tests pass: `pytest tests/test_config.py -v`
- ✅ Can switch modes without code changes (env var only)

**References**:
- PRD FR2 (Mock vs. Real Workflow Toggle)
- PRD FR9 (Configuration Management)
- Deep Dive: Phase 1 Day 1-2

---

### 1.2 Create Real LangGraph Workflow Integration (FR1)

**Goal**: Connect Chainlit to actual LangGraph workflow from graph.py

**Sub-tasks**:
- [ ] 1.2.1: Create `src/bhagavad_gita_chatbot/ui/real_workflow.py`
  - [ ] Import `create_workflow()` from `graph.py`
  - [ ] Define `async def run_real_workflow(query: str) -> dict`
  - [ ] Get session_id from `cl.user_session`
  - [ ] Prepare input state with query, session_id, language
  - [ ] Execute workflow with `workflow.ainvoke(input_state, config)`
  - [ ] Return final state

- [ ] 1.2.2: Update `app.py` @on_message handler
  ```python
  from bhagavad_gita_chatbot.ui.config import get_workflow_mode
  from bhagavad_gita_chatbot.ui.workflow import run_mock_workflow
  from bhagavad_gita_chatbot.ui.real_workflow import run_real_workflow

  @cl.on_message
  async def on_message(message: cl.Message):
      workflow_mode = get_workflow_mode()

      if workflow_mode == "mock":
          state = await run_mock_workflow(message.content)
      else:
          state = await run_real_workflow(message.content)

      # Rest of handler (same for both modes)
      ...
  ```

- [ ] 1.2.3: Test with existing graph.py workflow
  - [ ] Verify Classifier agent executes with real LLM
  - [ ] Verify Router agent makes correct routing decision
  - [ ] Verify Retrieval agent connects to vector DB
  - [ ] Verify Synthesis agent generates response with LLM
  - [ ] Verify Validator agent completes successfully

- [ ] 1.2.4: Add error handling for agent failures
  - [ ] Catch LangGraph execution errors
  - [ ] Log errors with stack trace
  - [ ] Return error state to UI

- [ ] 1.2.5: Write tests in `tests/test_real_workflow.py`
  - [ ] `test_should_execute_classifier_agent()`
  - [ ] `test_should_retrieve_verses_from_vector_db()`
  - [ ] `test_should_generate_response_with_llm()`
  - [ ] `test_should_return_complete_state()`
  - [ ] `test_should_handle_workflow_errors()`

**Acceptance Criteria**:
- ✅ Query executes through all 5 real agents (Classifier, Router, Retrieval, Synthesis, Validator)
- ✅ Actual verses retrieved from vector database (not mock data)
- ✅ Real LLM responses generated (Claude/GPT-4)
- ✅ Final response displays in Chainlit UI
- ✅ All tests pass: `pytest tests/test_real_workflow.py -v`
- ✅ Error handling displays user-friendly messages

**References**:
- PRD FR1 (Real LangGraph Workflow Integration)
- Deep Dive: Phase 1 Day 3-4

---

### 1.3 Implement Streaming Adapter for Agent Visibility (FR5)

**Goal**: Stream LangGraph agent execution in real-time to Chainlit steps

**Sub-tasks**:
- [ ] 1.3.1: Add ChainlitStreamAdapter class to `real_workflow.py`
  ```python
  class ChainlitStreamAdapter:
      def __init__(self):
          self.steps = {}
          self.state = {}
          self.metrics = {"timing": {}, "tokens": {}, "cache": {}}

      async def initialize_steps(self):
          # Pre-create steps for known workflow
          pass

      async def handle_event(self, event: dict):
          # Map LangGraph event to Chainlit step update
          pass

      def _format_output(self, node_name: str, output: dict) -> str:
          # Format output for display
          pass
  ```

- [ ] 1.3.2: Implement step initialization
  - [ ] Create steps for: Classifier, Router, Retrieval, Synthesis, Validator
  - [ ] Add icons: 🔍, 🔀, 📚, ✍️, ✅
  - [ ] Set initial status to "Waiting to execute..."
  - [ ] Store steps in dictionary keyed by node name

- [ ] 1.3.3: Implement event handling
  - [ ] Extract node_name and output from event
  - [ ] Format output based on node type
  - [ ] Update corresponding Chainlit step
  - [ ] Extract metrics (timing, tokens, confidence)
  - [ ] Update accumulated state

- [ ] 1.3.4: Implement output formatters
  - [ ] Classifier: Show query_type, confidence, reasoning
  - [ ] Retrieval: Show verse count, top verse, avg similarity
  - [ ] Synthesis: Show response length, citations
  - [ ] Validator: Show confidence score, validation status, hallucinations

- [ ] 1.3.5: Update `run_real_workflow()` to use streaming
  ```python
  async def run_real_workflow(query: str) -> dict:
      stream_adapter = ChainlitStreamAdapter()
      await stream_adapter.initialize_steps()

      workflow = create_workflow()

      final_state = {}
      async for event in workflow.astream(input_state, config):
          await stream_adapter.handle_event(event)
          final_state.update(event)

      return final_state
  ```

- [ ] 1.3.6: Test streaming with multiple queries
  - [ ] Verify all 5 steps display correctly
  - [ ] Verify steps update in real-time
  - [ ] Verify output formatting for each agent
  - [ ] Verify metrics collected correctly
  - [ ] Verify UI doesn't freeze during execution

**Acceptance Criteria**:
- ✅ All 5 agent steps display in Chainlit UI
- ✅ Steps update in real-time as agents execute
- ✅ Each step shows formatted output (not raw JSON)
- ✅ Metrics extracted from events (timing, tokens, confidence)
- ✅ Streaming doesn't block UI or cause freezing
- ✅ Works with queries of all types (verse_lookup, thematic, philosophical)

**References**:
- PRD FR5 (Agent Execution Streaming)
- Deep Dive: Phase 1 Day 5
- Deep Dive: Challenge 1 (LangGraph Streaming Integration)

---

### 1.4 Add Basic Error Handling and Retry (FR7)

**Goal**: Handle workflow errors gracefully with user-friendly messages

**Sub-tasks**:
- [ ] 1.4.1: Define error classes in `real_workflow.py`
  ```python
  class WorkflowError(Exception):
      def __init__(self, message: str, recoverable: bool = True, context: dict = None):
          self.message = message
          self.recoverable = recoverable
          self.context = context or {}

  class LLMError(WorkflowError):
      pass

  class VectorDBError(WorkflowError):
      pass

  class DatabaseError(WorkflowError):
      pass
  ```

- [ ] 1.4.2: Add error handling to `run_real_workflow()`
  - [ ] Wrap workflow execution in try/except
  - [ ] Catch specific error types (LLMError, VectorDBError, etc.)
  - [ ] Log detailed error information
  - [ ] Return error state with user-friendly message

- [ ] 1.4.3: Implement error display in `app.py`
  ```python
  if state.get("error"):
      await cl.Message(
          content=f"""❌ **Error Processing Query**

          {state['error']['message']}

          **Suggestion**: {state['error']['suggestion']}

          [Retry Button]""",
          author="system"
      ).send()
  ```

- [ ] 1.4.4: Add retry button functionality
  - [ ] Store last query in session
  - [ ] Implement retry action handler
  - [ ] Clear error state after successful retry

- [ ] 1.4.5: Write tests for error scenarios
  - [ ] `test_should_handle_llm_api_error()`
  - [ ] `test_should_handle_vector_db_error()`
  - [ ] `test_should_display_user_friendly_message()`
  - [ ] `test_should_allow_retry_after_error()`

**Acceptance Criteria**:
- ✅ LLM errors display with retry button
- ✅ Vector DB errors show helpful message
- ✅ All errors logged with stack trace
- ✅ Retry button re-executes query
- ✅ App doesn't crash on errors (graceful degradation)
- ✅ Tests cover all error types: `pytest tests/test_real_workflow.py -v`

**References**:
- PRD FR7 (Error Handling & Retry)
- Deep Dive: Challenge 6 (Error Propagation & Recovery)

---

### 1.5 Test End-to-End Real Workflow Execution

**Goal**: Validate complete integration works end-to-end

**Sub-tasks**:
- [ ] 1.5.1: Manual testing with different query types
  - [ ] Test verse lookup: "Show me BG 2.47"
  - [ ] Test thematic: "What is karma yoga?"
  - [ ] Test philosophical: "How do I deal with anxiety?"
  - [ ] Verify correct agent execution for each type

- [ ] 1.5.2: Validate streaming visualization
  - [ ] Verify all steps display correctly
  - [ ] Verify real-time updates work
  - [ ] Verify output formatting is readable

- [ ] 1.5.3: Validate response quality
  - [ ] Verify verses retrieved are relevant
  - [ ] Verify LLM responses are coherent
  - [ ] Verify citations are accurate
  - [ ] Verify confidence scores are reasonable

- [ ] 1.5.4: Performance validation
  - [ ] Measure latency for each query type
  - [ ] Verify verse lookup <2s
  - [ ] Verify thematic <5s
  - [ ] Verify philosophical <10s

- [ ] 1.5.5: Error testing
  - [ ] Disconnect vector DB and verify error handling
  - [ ] Invalidate LLM API key and verify error
  - [ ] Test retry functionality

**Acceptance Criteria**:
- ✅ All 3 query types execute successfully
- ✅ Streaming visualization works for all queries
- ✅ Response quality meets accuracy targets
- ✅ Performance targets met for all query types
- ✅ Error handling works correctly
- ✅ User can switch between mock and real modes seamlessly

**References**:
- PRD Success Metrics (Functional Success Criteria)
- PRD Acceptance Criteria #1, #2, #6

---

## 2.0 Conversation Memory (Week 2 - 5 days)

### 2.1 Setup Database Infrastructure (FR4)

**Goal**: Setup PostgreSQL with pgvector for conversation persistence

**Sub-tasks**:
- [ ] 2.1.1: Create `docker-compose.yml` at project root
  ```yaml
  version: '3.8'
  services:
    postgres:
      image: ankane/pgvector:latest
      environment:
        POSTGRES_DB: bhagavad_gita_chatbot
        POSTGRES_USER: chatbot
        POSTGRES_PASSWORD: chatbot_password
      ports:
        - "5432:5432"
      volumes:
        - postgres_data:/var/lib/postgresql/data
      healthcheck:
        test: ["CMD-SHELL", "pg_isready -U chatbot"]
        interval: 10s
        timeout: 5s
        retries: 5

  volumes:
    postgres_data:
  ```

- [ ] 2.1.2: Initialize Alembic for migrations
  ```bash
  alembic init alembic
  ```
  - [ ] Configure `alembic.ini` with database URL
  - [ ] Update `alembic/env.py` to load models
  - [ ] Test Alembic connection: `alembic current`

- [ ] 2.1.3: Create initial migration `alembic/versions/001_initial_schema.py`
  ```python
  def upgrade():
      # Enable pgvector extension
      op.execute("CREATE EXTENSION IF NOT EXISTS vector")

      # Create conversations table
      op.create_table(
          'conversations',
          sa.Column('session_id', sa.UUID(), primary_key=True),
          sa.Column('created_at', sa.TIMESTAMP(), nullable=False),
          sa.Column('last_active_at', sa.TIMESTAMP(), nullable=False),
          sa.Column('message_count', sa.Integer(), default=0),
          sa.Column('workflow_mode', sa.String(10)),
          sa.Column('metadata', sa.JSON())
      )

      # Create conversation_turns table
      op.create_table(
          'conversation_turns',
          sa.Column('turn_id', sa.Integer(), primary_key=True, autoincrement=True),
          sa.Column('session_id', sa.UUID(), sa.ForeignKey('conversations.session_id')),
          sa.Column('turn_number', sa.Integer(), nullable=False),
          sa.Column('timestamp', sa.TIMESTAMP(), nullable=False),
          sa.Column('user_query', sa.Text(), nullable=False),
          sa.Column('bot_response', sa.Text(), nullable=False),
          sa.Column('query_type', sa.String(20)),
          sa.Column('state', sa.JSON()),
          sa.Column('embedding', Vector(384))  # sentence-transformers dimension
      )

      # Create indexes
      op.create_index('idx_session_turns', 'conversation_turns', ['session_id', 'turn_number'])
      op.create_index('idx_embedding_ivfflat', 'conversation_turns', ['embedding'],
                      postgresql_using='ivfflat',
                      postgresql_with={'lists': 100})

  def downgrade():
      op.drop_table('conversation_turns')
      op.drop_table('conversations')
      op.execute("DROP EXTENSION IF EXISTS vector")
  ```

- [ ] 2.1.4: Create setup script `scripts/setup_database.sh`
  ```bash
  #!/bin/bash
  set -e

  echo "Starting PostgreSQL with pgvector..."
  docker-compose up -d postgres

  echo "Waiting for database to be ready..."
  sleep 10

  echo "Running migrations..."
  alembic upgrade head

  echo "Verifying setup..."
  python scripts/verify_database.py

  echo "Database setup complete!"
  ```

- [ ] 2.1.5: Create verification script `scripts/verify_database.py`
  - [ ] Test connection to database
  - [ ] Verify pgvector extension installed
  - [ ] Verify tables created
  - [ ] Test vector operations (insert, search)

- [ ] 2.1.6: Update `pyproject.toml` dependencies
  ```toml
  asyncpg = "^0.29.0"
  alembic = "^1.13.0"
  pgvector = "^0.2.4"
  sentence-transformers = "^2.2.2"
  langgraph-checkpoint-postgres = "^0.0.1"
  ```

- [ ] 2.1.7: Write database tests
  - [ ] `test_should_connect_to_database()`
  - [ ] `test_should_have_pgvector_extension()`
  - [ ] `test_should_have_required_tables()`
  - [ ] `test_should_insert_conversation_turn()`

**Acceptance Criteria**:
- ✅ Docker Compose starts PostgreSQL with pgvector
- ✅ Alembic migrations run successfully: `alembic upgrade head`
- ✅ Database tables created with correct schema
- ✅ pgvector extension enabled and functional
- ✅ Verification script passes all checks
- ✅ Setup script completes without errors

**References**:
- PRD FR4 (Persistent State Management)
- Deep Dive: Phase 2 Day 1-2
- Deep Dive: Challenge 3 (Database Persistence)

---

### 2.2 Implement Conversation Memory with Hybrid Search (FR3)

**Goal**: Create RAG-enhanced conversation history with semantic search

**Sub-tasks**:
- [ ] 2.2.1: Create `src/bhagavad_gita_chatbot/ui/conversation_memory.py`
  - [ ] Define ConversationMemory class
  - [ ] Initialize sentence-transformers model (all-MiniLM-L6-v2)
  - [ ] Initialize database connection pool
  - [ ] Implement embedding cache (10K max size)

- [ ] 2.2.2: Implement `search_history()` method
  ```python
  async def search_history(
      self,
      query: str,
      session_id: str,
      top_k: int = 3
  ) -> list[dict]:
      # Step 1: Heuristic check for follow-up query
      if not self._is_follow_up_query(query):
          return []

      # Step 2: Extract keywords
      keywords = self._extract_keywords(query)

      # Step 3: PostgreSQL full-text search (fast filter)
      candidates = await self._keyword_search(session_id, keywords)

      # Step 4: Semantic re-ranking
      query_embedding = await self._get_embedding(query)
      scored = self._semantic_rerank(candidates, query_embedding)

      return scored[:top_k]
  ```

- [ ] 2.2.3: Implement helper methods
  - [ ] `_is_follow_up_query()`: Check for follow-up indicators
  - [ ] `_extract_keywords()`: Extract key terms (stop word removal)
  - [ ] `_keyword_search()`: PostgreSQL full-text search with to_tsvector
  - [ ] `_semantic_rerank()`: Cosine similarity ranking with threshold 0.7
  - [ ] `_get_embedding()`: Generate embedding with caching
  - [ ] `_cosine_similarity()`: Calculate similarity between vectors

- [ ] 2.2.4: Implement `add_turn()` method
  ```python
  async def add_turn(
      self,
      session_id: str,
      query: str,
      response: str,
      state: dict
  ) -> None:
      # Generate embedding
      combined_text = f"Query: {query}\nResponse: {response}"
      embedding = await self._get_embedding(combined_text)

      # Get turn number
      turn_number = await self._get_next_turn_number(session_id)

      # Insert turn
      await self.db.execute(
          """INSERT INTO conversation_turns
             (session_id, turn_number, timestamp, user_query,
              bot_response, query_type, state, embedding)
             VALUES ($1, $2, $3, $4, $5, $6, $7, $8)""",
          session_id, turn_number, datetime.now(), query,
          response, state.get("query_type"), json.dumps(state),
          embedding.tolist()
      )

      # Update session last_active_at
      await self._update_session_activity(session_id)
  ```

- [ ] 2.2.5: Implement `get_recent_turns()` method
  - [ ] Query last N turns ordered by turn_number DESC
  - [ ] Return without embedding (reduce payload)

- [ ] 2.2.6: Write tests in `tests/test_conversation_memory.py`
  - [ ] `test_should_search_history_with_relevant_results()`
  - [ ] `test_should_skip_search_for_standalone_queries()`
  - [ ] `test_should_cache_embeddings()`
  - [ ] `test_should_perform_hybrid_search_faster_than_pure_semantic()`
  - [ ] `test_should_add_turn_with_embedding()`
  - [ ] `test_should_retrieve_recent_turns()`

**Acceptance Criteria**:
- ✅ Semantic search returns relevant conversation turns (>80% accuracy)
- ✅ Hybrid search completes in <500ms (faster than pure semantic)
- ✅ Follow-up queries correctly trigger search
- ✅ Standalone queries skip search (no unnecessary overhead)
- ✅ Embeddings cached to avoid redundant generation
- ✅ All tests pass: `pytest tests/test_conversation_memory.py -v`

**References**:
- PRD FR3 (Multi-Turn Conversation with RAG Memory)
- Deep Dive: Phase 2 Day 3
- Deep Dive: Challenge 2 (Conversation History with Semantic Search)

---

### 2.3 Create State Manager with Checkpointing (FR4)

**Goal**: Implement LangGraph state persistence with PostgreSQL checkpointer

**Sub-tasks**:
- [ ] 2.3.1: Create `src/bhagavad_gita_chatbot/ui/state_manager.py`
  ```python
  from langgraph.checkpoint.postgres import PostgresSaver
  import asyncpg

  class StateManager:
      def __init__(self):
          self.db_pool = None
          self.checkpointer = None

      async def initialize(self):
          self.db_pool = await asyncpg.create_pool(
              dsn=os.getenv("DATABASE_URL"),
              min_size=5,
              max_size=20,
              max_queries=50000,
              max_inactive_connection_lifetime=300,
              command_timeout=30
          )

          self.checkpointer = PostgresSaver(
              connection_string=os.getenv("DATABASE_URL")
          )
  ```

- [ ] 2.3.2: Implement session management methods
  ```python
  async def create_session(self, session_id: str, workflow_mode: str) -> None:
      await self.db_pool.execute(
          """INSERT INTO conversations
             (session_id, created_at, last_active_at, workflow_mode)
             VALUES ($1, $2, $3, $4)""",
          session_id, datetime.now(), datetime.now(), workflow_mode
      )

  async def load_session(self, session_id: str) -> dict:
      row = await self.db_pool.fetchrow(
          "SELECT * FROM conversations WHERE session_id = $1",
          session_id
      )
      return dict(row) if row else None

  async def close_session(self, session_id: str) -> None:
      await self.db_pool.execute(
          "UPDATE conversations SET last_active_at = $1 WHERE session_id = $2",
          datetime.now(), session_id
      )
  ```

- [ ] 2.3.3: Implement checkpoint methods
  ```python
  async def get_checkpoint(self, session_id: str) -> Optional[dict]:
      config = {"configurable": {"thread_id": session_id}}
      checkpoint = await self.checkpointer.aget(config)
      return checkpoint.state if checkpoint else None

  async def save_checkpoint(self, session_id: str, state: dict) -> None:
      config = {"configurable": {"thread_id": session_id}}
      await self.checkpointer.aput(config, state)
  ```

- [ ] 2.3.4: Add connection pool health checks
  ```python
  async def _health_check_loop(self):
      while True:
          await asyncio.sleep(60)
          try:
              async with self.db_pool.acquire() as conn:
                  await conn.fetchval("SELECT 1")
          except Exception as e:
              logger.error(f"Database health check failed: {e}")
  ```

- [ ] 2.3.5: Implement graceful degradation
  ```python
  async def execute(self, query: str, *args):
      max_retries = 3
      for attempt in range(max_retries):
          try:
              async with self.db_pool.acquire() as conn:
                  return await conn.fetch(query, *args)
          except asyncpg.exceptions.ConnectionDoesNotExistError:
              if attempt == max_retries - 1:
                  raise
              await asyncio.sleep(0.5 * (2 ** attempt))
  ```

- [ ] 2.3.6: Write tests in `tests/test_state_manager.py`
  - [ ] `test_should_initialize_connection_pool()`
  - [ ] `test_should_create_session()`
  - [ ] `test_should_load_session()`
  - [ ] `test_should_save_checkpoint()`
  - [ ] `test_should_load_checkpoint()`
  - [ ] `test_should_retry_on_connection_error()`

**Acceptance Criteria**:
- ✅ Connection pool initializes with correct settings
- ✅ Sessions created and loaded from database
- ✅ LangGraph checkpoints save and restore correctly
- ✅ Health checks monitor connection pool
- ✅ Automatic retry on connection errors (exponential backoff)
- ✅ All tests pass: `pytest tests/test_state_manager.py -v`

**References**:
- PRD FR4 (Persistent State Management)
- Deep Dive: Phase 2 Day 3-4
- Deep Dive: Strategy 1 (Connection Pool with Health Checks)

---

### 2.4 Integrate Multi-Turn Context into Workflow (FR3)

**Goal**: Load conversation context and inject into LangGraph state

**Sub-tasks**:
- [ ] 2.4.1: Update `run_real_workflow()` to load context
  ```python
  async def run_real_workflow(query: str) -> dict:
      session_id = cl.user_session.get("session_id")

      # Load conversation context
      conv_memory = ConversationMemory()
      await conv_memory.initialize()

      # Search history (with timeout)
      try:
          context = await asyncio.wait_for(
              conv_memory.search_history(query, session_id, top_k=3),
              timeout=1.0
          )
      except asyncio.TimeoutError:
          context = []
          logger.warning("Conversation search timed out")

      # Prepare state with context
      input_state = {
          "query": query,
          "session_id": session_id,
          "conversation_history": context,
          "language": "en"
      }

      # Execute workflow
      ...
  ```

- [ ] 2.4.2: Add context display in Chainlit
  ```python
  if context:
      await cl.Message(
          content=f"💡 Using context from {len(context)} previous turns",
          author="system"
      ).send()
  ```

- [ ] 2.4.3: Save turn after workflow completion
  ```python
  # After workflow execution
  await conv_memory.add_turn(
      session_id=session_id,
      query=query,
      response=final_state["final_response"],
      state=final_state
  )
  ```

- [ ] 2.4.4: Test multi-turn conversations
  - [ ] Test Turn 1: Standalone query (no context)
  - [ ] Test Turn 2: Follow-up question (uses Turn 1 context)
  - [ ] Test Turn 3: Reference to Turn 1 (semantic search)
  - [ ] Verify context improves response quality

- [ ] 2.4.5: Add context to synthesis prompt
  - [ ] Format conversation context for LLM
  - [ ] Truncate responses to fit token budget
  - [ ] Include turn numbers and timestamps

- [ ] 2.4.6: Write integration tests
  - [ ] `test_should_use_context_for_follow_up_question()`
  - [ ] `test_should_skip_context_for_standalone_query()`
  - [ ] `test_should_handle_context_search_timeout()`
  - [ ] `test_should_improve_response_with_context()`

**Acceptance Criteria**:
- ✅ Follow-up questions use conversation context (>90% success rate)
- ✅ Context search completes in <500ms or times out gracefully
- ✅ Context saved after each turn
- ✅ Multi-turn conversations maintain continuity
- ✅ Response quality improves with context (manual verification)
- ✅ Tests pass: `pytest tests/test_real_workflow.py::test_should_use_context* -v`

**References**:
- PRD FR3.4, FR3.5, FR3.6 (Multi-Turn Context)
- PRD Success Metrics: 90% context accuracy
- Deep Dive: Phase 2 Day 4

---

### 2.5 Implement Session Management (FR8)

**Goal**: Manage session lifecycle (create, resume, cleanup, timeout)

**Sub-tasks**:
- [ ] 2.5.1: Update `@on_chat_start` in `app.py`
  ```python
  @cl.on_chat_start
  async def on_chat_start():
      # Generate session ID
      session_id = str(uuid.uuid4())
      cl.user_session.set("session_id", session_id)

      # Initialize state manager
      state_manager = StateManager()
      await state_manager.initialize()

      # Create session in database
      await state_manager.create_session(
          session_id=session_id,
          workflow_mode=get_workflow_mode()
      )

      # Initialize session data
      cl.user_session.set("message_count", 0)
      cl.user_session.set("session_data", [])
      cl.user_session.set("query_history", [])

      # Display session info
      await cl.Message(
          content=f"✨ **Session Started**\n\nSession ID: `{session_id}`\n\nYou can resume this session later.",
          author="system"
      ).send()
  ```

- [ ] 2.5.2: Update `@on_chat_end` in `app.py`
  ```python
  @cl.on_chat_end
  async def on_chat_end():
      session_id = cl.user_session.get("session_id")

      # Close session in database
      state_manager = StateManager()
      await state_manager.close_session(session_id)

      # Log session stats
      message_count = cl.user_session.get("message_count", 0)
      logger.info(f"Session {session_id} ended. Messages: {message_count}")
  ```

- [ ] 2.5.3: Implement session timeout
  - [ ] Add background task to check session activity
  - [ ] Close sessions inactive for >1 hour (configurable)
  - [ ] Clean up old sessions (>7 days)

- [ ] 2.5.4: Add session resumption (future)
  - [ ] Add URL parameter support: `?session_id=...`
  - [ ] Load session from database
  - [ ] Display message: "Resuming session from {timestamp}"

- [ ] 2.5.5: Write tests
  - [ ] `test_should_create_session_on_chat_start()`
  - [ ] `test_should_close_session_on_chat_end()`
  - [ ] `test_should_timeout_inactive_sessions()`
  - [ ] `test_should_clean_up_old_sessions()`

**Acceptance Criteria**:
- ✅ Unique session ID generated on chat start
- ✅ Session created in database with metadata
- ✅ Session data persists across queries
- ✅ Session closed and stats logged on chat end
- ✅ Inactive sessions time out after 1 hour
- ✅ Old sessions cleaned up after 7 days
- ✅ Tests pass: `pytest tests/test_state_manager.py::test_*session* -v`

**References**:
- PRD FR8 (Session Management)
- Deep Dive: Phase 2 Day 5

---

## 3.0 Metrics Integration (Week 3 - 3 days)

### 3.1 Extract Real Metrics from LangGraph Execution (FR6)

**Goal**: Collect actual timing, tokens, and confidence from real agents

**Sub-tasks**:
- [ ] 3.1.1: Update ChainlitStreamAdapter to extract metrics
  ```python
  async def handle_event(self, event: dict):
      node_name = event.get("node_name")
      output = event.get("output", {})

      # Extract timing
      if "execution_time" in output:
          self.metrics["timing"][node_name] = output["execution_time"]

      # Extract token usage
      if "token_usage" in output:
          self.metrics["tokens"][node_name] = output["token_usage"]

      # Extract confidence scores
      if "confidence" in output:
          self.metrics["confidence"][node_name] = output["confidence"]

      # Extract cache status
      if "cache_hit" in output:
          self.metrics["cache"][f"{node_name}_cache"] = "hit" if output["cache_hit"] else "miss"
  ```

- [ ] 3.1.2: Modify agents to return metrics in output
  - [ ] Classifier: Add execution time and token usage to output
  - [ ] Retrieval: Add cache status (embedding cache hit/miss)
  - [ ] Synthesis: Add token usage (prompt + completion)
  - [ ] Validator: Add confidence score

- [ ] 3.1.3: Calculate total metrics
  ```python
  # After workflow completion
  total_time = time.time() - start_time
  final_state["_metrics"] = stream_adapter.metrics
  final_state["_metrics"]["timing"]["total"] = total_time
  final_state["total_time"] = total_time
  ```

- [ ] 3.1.4: Test metrics extraction
  - [ ] Verify timing metrics accurate (compare with manual measurement)
  - [ ] Verify token usage matches LLM API response
  - [ ] Verify cache status reflects actual cache hits
  - [ ] Verify confidence scores in valid range [0, 1]

**Acceptance Criteria**:
- ✅ Timing metrics extracted from all agents
- ✅ Token usage tracked for LLM calls (Classifier, Synthesis, Validator)
- ✅ Cache status tracked for Retrieval and Synthesis
- ✅ Confidence scores extracted correctly
- ✅ Metrics accurate (±5% of manual measurement)

**References**:
- PRD FR6.2 (Collect real metrics)
- Deep Dive: Phase 3 Day 1

---

### 3.2 Integrate Task 2.3 Features with Real Workflow (FR6)

**Goal**: Apply all Task 2.3 metrics features to real workflow

**Sub-tasks**:
- [ ] 3.2.1: Import Task 2.3 utility functions into real_workflow.py
  ```python
  from bhagavad_gita_chatbot.ui.workflow import (
      check_performance_alert,
      calculate_source_counts,
      calculate_similarity_stats,
      format_similarity_score,
      calculate_total_tokens
  )
  ```

- [ ] 3.2.2: Apply performance alerts
  ```python
  # After workflow completion
  alert = check_performance_alert(final_state, threshold=10.0)
  if alert["is_slow"]:
      await cl.Message(
          content=f"""⚠️ **Performance Alert**

          {alert['message']}

          **Slowest Agent**: {alert['slowest_agent']} ({alert['slowest_time']:.2f}s)

          Consider optimizing the bottleneck.""",
          author="system"
      ).send()
  ```

- [ ] 3.2.3: Add source attribution
  ```python
  # Calculate source counts from retrieved verses
  source_counts = calculate_source_counts(final_state["retrieved_verses"])

  source_text = f"""
  📚 **Sources**
  - Unique Verses: {source_counts['unique_verses']}
  - Total Chunks: {source_counts['total_chunks']}
  - Authors: {', '.join(source_counts['by_author'].keys())}
  """
  ```

- [ ] 3.2.4: Add similarity score indicators
  ```python
  # Format similarity scores with indicators
  verses_with_indicators = []
  for verse in final_state["retrieved_verses"]:
      score_display = format_similarity_score(verse["similarity_score"])
      verses_with_indicators.append(f"- BG {verse['chapter']}.{verse['verse']} {score_display}")
  ```

- [ ] 3.2.5: Test all Task 2.3 features
  - [ ] Test performance alert triggers on slow queries (>10s)
  - [ ] Test source attribution displays correct counts
  - [ ] Test similarity indicators show correct colors
  - [ ] Test dashboard updates with real metrics
  - [ ] Test metrics export includes real data

**Acceptance Criteria**:
- ✅ Performance alerts work with real workflow timing
- ✅ Source attribution shows actual verse counts
- ✅ Similarity scores display with 🟢🟡🔴 indicators
- ✅ All Task 2.3 features have feature parity with mock workflow
- ✅ No regression in existing features

**References**:
- PRD FR6.1, FR6.3 (Task 2.3 Metrics Integration)
- Deep Dive: Phase 3 Day 2

---

### 3.3 Update Dashboard with Real-Time Metrics (FR6)

**Goal**: Display session-level metrics with real workflow data

**Sub-tasks**:
- [ ] 3.3.1: Update dashboard after each query
  ```python
  # After workflow completion
  session_data = cl.user_session.get("session_data", [])
  session_data.append(final_state)
  cl.user_session.set("session_data", session_data)

  # Calculate aggregated metrics
  from bhagavad_gita_chatbot.ui.workflow import (
      aggregate_session_metrics,
      format_dashboard_message
  )

  session_metrics = aggregate_session_metrics(session_data)
  last_query_metrics = {
      "total_time": final_state["total_time"],
      "tokens": calculate_total_tokens(final_state["_metrics"]["tokens"]),
      "cache": final_state["_metrics"]["cache"]
  }

  dashboard_content = format_dashboard_message(session_metrics, last_query_metrics)

  # Update or create dashboard message
  dashboard_msg_id = cl.user_session.get("dashboard_message_id")
  if dashboard_msg_id:
      dashboard_msg = await cl.Message.get(dashboard_msg_id)
      dashboard_msg.content = dashboard_content
      await dashboard_msg.update()
  else:
      dashboard_msg = await cl.Message(content=dashboard_content).send()
      cl.user_session.set("dashboard_message_id", dashboard_msg.id)
  ```

- [ ] 3.3.2: Add workflow mode indicator to dashboard
  ```python
  mode_indicator = "🟢 **Real Workflow**" if get_workflow_mode() == "real" else "🟡 **Mock Workflow**"
  dashboard_content = f"{mode_indicator}\n\n{dashboard_content}"
  ```

- [ ] 3.3.3: Add database connection status
  ```python
  try:
      db_status = await state_manager.health_check()
      status_indicator = "✅ Database Connected" if db_status else "❌ Database Disconnected"
  except Exception:
      status_indicator = "⚠️ Database Status Unknown"

  dashboard_content = f"{status_indicator}\n\n{dashboard_content}"
  ```

- [ ] 3.3.4: Test dashboard updates
  - [ ] Verify dashboard updates after each query
  - [ ] Verify session metrics aggregate correctly
  - [ ] Verify mode indicator displays correctly
  - [ ] Verify database status displays correctly

**Acceptance Criteria**:
- ✅ Dashboard displays after each query with updated metrics
- ✅ Session aggregation works correctly (avg response time, total tokens, etc.)
- ✅ Workflow mode indicator shows "Real" vs "Mock"
- ✅ Database connection status displays correctly
- ✅ Dashboard format consistent with Task 2.3 design

**References**:
- PRD FR6.4 (Real-time dashboard)
- Deep Dive: Phase 3 Day 2-3

---

## 4.0 Polish & Testing (Week 4 - 4 days)

### 4.1 Implement Comprehensive Error Handling (FR7)

**Goal**: Handle all error scenarios with user-friendly messages and recovery

**Sub-tasks**:
- [ ] 4.1.1: Create hierarchical error handling
  ```python
  async def handle_workflow_error(error: WorkflowError, state: dict):
      # Log error
      logger.error(f"Workflow error: {error.message}", extra={
          "error_type": type(error).__name__,
          "recoverable": error.recoverable,
          "context": error.context,
          "state": state
      })

      # Send to LangSmith
      if LANGGRAPH_TRACING:
          await langsmith_client.log_error(error)

      # Determine user message based on error type
      if isinstance(error, LLMError):
          user_message = format_llm_error_message(error)
      elif isinstance(error, VectorDBError):
          user_message = format_vectordb_error_message(error)
      elif isinstance(error, DatabaseError):
          user_message = format_database_error_message(error)
      else:
          user_message = format_generic_error_message(error)

      # Send error message with retry button
      await cl.Message(content=user_message, author="system").send()

      return error.recoverable
  ```

- [ ] 4.1.2: Implement retry with exponential backoff
  ```python
  async def execute_with_retry(func, max_retries: int = 3):
      for attempt in range(max_retries):
          try:
              return await func()
          except (LLMError, VectorDBError) as e:
              if attempt == max_retries - 1:
                  raise

              delay = 1.0 * (2 ** attempt) + random.uniform(0, 1)
              logger.warning(f"Attempt {attempt + 1} failed, retrying in {delay:.1f}s")

              await cl.Message(
                  content=f"⏳ Retrying... (Attempt {attempt + 2}/{max_retries})",
                  author="system"
              ).send()

              await asyncio.sleep(delay)
  ```

- [ ] 4.1.3: Add graceful degradation for database errors
  ```python
  # If database unavailable, fallback to in-memory
  try:
      await state_manager.save_turn(...)
  except DatabaseError as e:
      logger.warning(f"Database unavailable: {e}")

      # Save to session (in-memory)
      session_data = cl.user_session.get("conversation_history", [])
      session_data.append({"query": query, "response": response})
      cl.user_session.set("conversation_history", session_data)

      # Warn user
      await cl.Message(
          content="⚠️ Database temporarily unavailable. Conversation history will not persist.",
          author="system"
      ).send()
  ```

- [ ] 4.1.4: Test all error scenarios
  - [ ] Test LLM API error (rate limit, timeout, invalid key)
  - [ ] Test Vector DB error (connection lost, index not found)
  - [ ] Test Database error (connection lost, query timeout)
  - [ ] Test retry functionality (succeeds on 2nd attempt)
  - [ ] Test graceful degradation (continues without database)

**Acceptance Criteria**:
- ✅ All error types have specific error messages
- ✅ Retry works for recoverable errors (LLM, Vector DB)
- ✅ Graceful degradation for database errors
- ✅ Error details logged for debugging
- ✅ User sees actionable error messages
- ✅ App doesn't crash on any error type

**References**:
- PRD FR7 (Error Handling & Retry)
- Deep Dive: Phase 4 Day 1
- Deep Dive: Challenge 6 (Error Propagation & Recovery)

---

### 4.2 Optimize Performance and Connection Pooling

**Goal**: Meet performance targets (<10s for philosophical queries)

**Sub-tasks**:
- [ ] 4.2.1: Profile query execution
  ```python
  # Add detailed timing instrumentation
  async def run_real_workflow(query: str) -> dict:
      timings = {}

      # Time context loading
      start = time.time()
      context = await conv_memory.search_history(query, session_id)
      timings["context_search"] = time.time() - start

      # Time workflow execution (per agent)
      start = time.time()
      async for event in workflow.astream(...):
          # Track per-agent timing
          ...
      timings["workflow"] = time.time() - start

      # Time state saving
      start = time.time()
      await state_manager.save_turn(...)
      timings["save_turn"] = time.time() - start

      logger.info(f"Query timings: {timings}")
  ```

- [ ] 4.2.2: Optimize database connection pool
  - [ ] Tune pool size based on load testing
  - [ ] Configure connection timeout (30s)
  - [ ] Set max queries per connection (50K)
  - [ ] Enable connection recycling

- [ ] 4.2.3: Add parallel execution where possible
  ```python
  # Run independent operations in parallel
  context_task = asyncio.create_task(conv_memory.search_history(query, session_id))
  session_task = asyncio.create_task(state_manager.load_session(session_id))

  context, session = await asyncio.gather(context_task, session_task)
  ```

- [ ] 4.2.4: Optimize embedding cache
  - [ ] Increase cache size to 10K entries
  - [ ] Add LRU eviction policy
  - [ ] Measure cache hit rate (target >80% for repeated queries)

- [ ] 4.2.5: Run performance tests
  ```python
  # Test with different query types
  queries = [
      ("What is dharma?", "thematic", 5.0),
      ("BG 2.47", "verse_lookup", 2.0),
      ("How do I deal with fear?", "philosophical", 10.0)
  ]

  for query, expected_type, max_time in queries:
      start = time.time()
      state = await run_real_workflow(query)
      elapsed = time.time() - start

      assert elapsed < max_time, f"Query took {elapsed:.2f}s, expected <{max_time}s"
  ```

**Acceptance Criteria**:
- ✅ Verse lookup queries: <2s (95th percentile)
- ✅ Thematic queries: <5s (95th percentile)
- ✅ Philosophical queries: <10s (95th percentile)
- ✅ Conversation search: <500ms
- ✅ Database operations: <200ms
- ✅ Connection pool healthy (no exhaustion)

**References**:
- PRD Performance Success Criteria
- Deep Dive: Phase 4 Day 2
- Deep Dive: Performance Analysis section

---

### 4.3 Create Documentation and Setup Guides

**Goal**: Complete documentation for developers to set up and use integration

**Sub-tasks**:
- [ ] 4.3.1: Create `docs/chainlit-langgraph-setup.md`
  - [ ] Prerequisites (Python, Docker, API keys)
  - [ ] Step-by-step setup instructions
  - [ ] Environment variable configuration
  - [ ] Database setup with Alembic
  - [ ] Running in mock vs real mode
  - [ ] Troubleshooting common issues

- [ ] 4.3.2: Create `docs/configuration-reference.md`
  - [ ] Complete list of environment variables
  - [ ] Default values and recommendations
  - [ ] Configuration examples for different scenarios
  - [ ] Performance tuning guidelines

- [ ] 4.3.3: Create `docs/troubleshooting.md`
  - [ ] Database connection issues
  - [ ] LLM API errors
  - [ ] Vector DB problems
  - [ ] Performance degradation
  - [ ] Session management issues
  - [ ] Common error messages and solutions

- [ ] 4.3.4: Update main `README.md`
  - [ ] Add section on Chainlit + LangGraph integration
  - [ ] Link to setup guide
  - [ ] Quick start example
  - [ ] Screenshots of UI

- [ ] 4.3.5: Add inline code documentation
  - [ ] Update docstrings in all new modules
  - [ ] Add module-level documentation
  - [ ] Document complex algorithms (hybrid search, streaming)
  - [ ] Add usage examples in docstrings

**Acceptance Criteria**:
- ✅ Setup guide covers all steps to get running
- ✅ New developer can set up in <30 minutes
- ✅ Configuration reference documents all variables
- ✅ Troubleshooting guide covers common issues
- ✅ README updated with integration overview
- ✅ All code has clear docstrings

**References**:
- PRD Developer Experience Success Criteria
- Deep Dive: Phase 4 Day 3

---

### 4.4 Perform Integration Testing and Validation

**Goal**: Validate complete integration meets all acceptance criteria

**Sub-tasks**:
- [ ] 4.4.1: Run comprehensive manual testing
  - [ ] Test all 3 query types with real workflow
  - [ ] Test multi-turn conversations (5+ turns)
  - [ ] Test error scenarios and retry
  - [ ] Test session management (create, resume, timeout)
  - [ ] Test mode switching (mock → real → mock)
  - [ ] Test with concurrent sessions (3+ users)

- [ ] 4.4.2: Run automated integration tests
  ```bash
  # Run full test suite
  pytest tests/integration/test_full_integration.py -v

  # Run performance tests
  pytest tests/test_performance.py -v

  # Run all tests
  pytest tests/ -v
  ```

- [ ] 4.4.3: Verify all PRD acceptance criteria
  - [ ] ✅ AC #1: Switch between mock and real via env var
  - [ ] ✅ AC #2: All 5 agents execute with real LLM calls
  - [ ] ✅ AC #3: Multi-turn conversations use context
  - [ ] ✅ AC #4: Conversation history persists in database
  - [ ] ✅ AC #5: Semantic search retrieves top-3 turns
  - [ ] ✅ AC #6: Agent execution streams in real-time
  - [ ] ✅ AC #7: Task 2.3 metrics work with real workflow
  - [ ] ✅ AC #8: Errors display with retry button
  - [ ] ✅ AC #9: Performance targets met (<10s, <500ms)
  - [ ] ✅ AC #10: Session management works correctly
  - [ ] ✅ AC #11: Configuration via environment variables
  - [ ] ✅ AC #12: Graceful degradation on DB errors

- [ ] 4.4.4: Validate success metrics
  - [ ] Functional: 100% queries execute through real workflow
  - [ ] Context: 90% follow-up questions use context correctly
  - [ ] Accuracy: ≥90% responses contain accurate verses
  - [ ] Performance: 95th percentile <10s for philosophical
  - [ ] Search: Conversation search <500ms
  - [ ] Quality: All Task 2.3 features working

- [ ] 4.4.5: Document test results
  - [ ] Create `analysis/integration-test-results.md`
  - [ ] Document pass/fail for each criterion
  - [ ] Include performance benchmarks
  - [ ] Include screenshots of UI
  - [ ] Document any known issues or limitations

**Acceptance Criteria**:
- ✅ All 12 PRD acceptance criteria met
- ✅ All automated tests pass (100% pass rate)
- ✅ Manual testing completed for all scenarios
- ✅ Performance targets met for all query types
- ✅ Success metrics achieved (90%+ accuracy, context usage)
- ✅ Test results documented

**References**:
- PRD Acceptance Criteria section
- PRD Success Metrics section
- Deep Dive: Phase 4 Day 4

---

## Final Checklist

Before considering the integration complete, verify:

**Core Functionality**:
- [ ] Real workflow executes all agents successfully
- [ ] Multi-turn conversations maintain context
- [ ] Conversation history persists across sessions
- [ ] Semantic search retrieves relevant turns
- [ ] Agent execution streams in real-time

**Quality & Performance**:
- [ ] All Task 2.3 metrics features working
- [ ] Performance targets met (<10s, <500ms, <200ms)
- [ ] Error handling covers all scenarios
- [ ] Graceful degradation on failures

**Developer Experience**:
- [ ] Mode toggle works via environment variable
- [ ] Setup guide enables new developer to run in <30min
- [ ] All tests pass (unit, integration, performance)
- [ ] Documentation complete and accurate

**Production Readiness**:
- [ ] Database schema finalized
- [ ] Connection pooling optimized
- [ ] Logging comprehensive for debugging
- [ ] Configuration validated at startup

---

## Next Steps After Completion

1. **Code Review**: Request review from team
2. **Deployment Planning**: Plan rollout strategy (internal → beta → production)
3. **Monitoring Setup**: Configure alerts for errors, latency, database health
4. **User Documentation**: Create user guide for Chainlit interface
5. **Performance Monitoring**: Set up dashboards for key metrics

---

**Task List Complete**: Ready for implementation after Phase 0 POC success! 🚀
