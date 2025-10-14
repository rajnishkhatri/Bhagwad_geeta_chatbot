# PRD: Chainlit + LangGraph Integration with Multi-Turn Conversations

**PRD ID**: 0002
**Feature**: Chainlit LangGraph Integration
**Status**: Draft
**Created**: 2025-10-13
**Target Release**: Task 2.4+

---

## Introduction/Overview

Currently, the Bhagavad Gita Chatbot has a Chainlit UI that uses a **mock workflow** to simulate LangGraph agents for development testing. While this has been valuable for UI development and metrics visualization (Task 2.3), it doesn't connect to the real LangGraph multi-agent workflow or vector database.

This PRD defines the integration of Chainlit with the **real LangGraph workflow** (`graph.py`) to enable:
- Production-ready conversational UI powered by actual LLM agents
- Multi-turn conversations with RAG-enhanced memory
- Persistent state management across sessions
- Full agent execution visibility with streaming
- Seamless toggle between mock (testing) and real (production) workflows

**Problem Solved**: Developers and users need a conversational interface that connects to the real LangGraph workflow, supports context-aware multi-turn conversations, and maintains conversation history for semantic search and continuity.

---

## Goals

1. **Integrate Real Workflow**: Connect Chainlit UI to the actual LangGraph workflow defined in `graph.py`
2. **Enable Multi-Turn Conversations**: Support context-aware conversations with semantic search over history
3. **Maintain Development Flexibility**: Preserve mock workflow with environment-based toggle
4. **Preserve Task 2.3 Features**: Keep all metrics, alerts, dashboard, and export functionality
5. **Ensure Persistence**: Store conversation state in database (PostgreSQL/Redis) for long-term memory
6. **Maintain Performance**: Achieve <10 seconds for complex philosophical queries
7. **Full Transparency**: Show agent execution steps, streaming responses, and real-time metrics

---

## User Stories

### Story 1: Real Workflow Execution
**As a** developer testing the chatbot
**I want to** submit queries that execute the real LangGraph workflow
**So that** I can see actual LLM-powered responses with real verse retrieval from the vector database

### Story 2: Multi-Turn Context Awareness
**As a** user having a conversation about the Bhagavad Gita
**I want to** ask follow-up questions that reference previous queries
**So that** the chatbot understands context and provides relevant responses (e.g., "Tell me more about that verse")

### Story 3: Conversation History Search
**As a** user with a long conversation history
**I want to** ask questions that semantically search my past queries and responses
**So that** I can retrieve information from earlier in the conversation without scrolling

### Story 4: Development Testing Toggle
**As a** developer working on UI features
**I want to** switch between mock and real workflows via environment variable
**So that** I can test UI changes quickly without waiting for real LLM calls

### Story 5: Persistent Sessions
**As a** user who closes and reopens the Chainlit interface
**I want to** resume my previous conversation with full context
**So that** I don't lose my conversation history or have to start over

### Story 6: Error Recovery
**As a** user encountering a workflow error
**I want to** see a clear error message with a retry button
**So that** I can attempt the query again without refreshing the page

### Story 7: Performance Monitoring
**As a** developer monitoring chatbot performance
**I want to** see real-time metrics, performance alerts, and source attribution (Task 2.3 features)
**So that** I can identify bottlenecks and verify response quality

---

## Functional Requirements

### FR1: Real LangGraph Workflow Integration

**FR1.1** The system MUST connect Chainlit `@on_message` handler to the compiled LangGraph workflow from `graph.py`

**FR1.2** The system MUST replace `run_mock_workflow()` calls with real LangGraph `app.ainvoke()` or `app.astream()` calls

**FR1.3** The system MUST pass the user query through the actual agents:
- Query Classifier Agent (with LLM fallback)
- Router Agent
- Retrieval Agent (with ChromaDB/Pinecone vector search)
- Synthesis Agent (with Claude/GPT-4 LLM)
- Validator Agent (with hallucination detection)

**FR1.4** The system MUST retrieve actual verses from the vector database, not mock data

**FR1.5** The system MUST generate responses using real LLMs (Anthropic Claude 3.5 or OpenAI GPT-4)

### FR2: Mock vs. Real Workflow Toggle

**FR2.1** The system MUST support an environment variable `WORKFLOW_MODE` with values:
- `mock`: Use existing mock workflow (default for development)
- `real`: Use real LangGraph workflow (for production/testing)

**FR2.2** The system MUST load the appropriate workflow based on `WORKFLOW_MODE` at startup

**FR2.3** The system MUST display the current workflow mode in the Chainlit UI (e.g., banner or status indicator)

**FR2.4** The system MUST NOT require code changes to switch between modes (environment variable only)

### FR3: Multi-Turn Conversation with RAG Memory

**FR3.1** The system MUST maintain conversation history for each user session

**FR3.2** The system MUST store conversation history in a structured format:
```python
{
    "session_id": str,
    "turn_id": int,
    "timestamp": datetime,
    "user_query": str,
    "bot_response": str,
    "query_type": str,
    "retrieved_verses": list,
    "confidence_score": float,
    "metadata": dict
}
```

**FR3.3** The system MUST embed conversation history entries for semantic search

**FR3.4** The system MUST perform semantic search over conversation history when:
- User asks follow-up questions (e.g., "tell me more", "what did you say about karma?")
- User references previous context (e.g., "that verse", "the earlier chapter")
- Query type is "philosophical" and benefits from conversation context

**FR3.5** The system MUST append relevant conversation history to LangGraph state before processing query

**FR3.6** The system MUST limit conversation history context to top-k most relevant turns (k=3 by default)

**FR3.7** The system MUST display conversation history in the Chainlit sidebar or collapsible section

### FR4: Persistent State Management

**FR4.1** The system MUST store conversation state in a database (PostgreSQL or Redis)

**FR4.2** The system MUST use LangGraph checkpointing with a persistent backend:
```python
from langgraph.checkpoint.postgres import PostgresSaver
# OR
from langgraph.checkpoint.redis import RedisSaver
```

**FR4.3** The system MUST save state after each conversation turn

**FR4.4** The system MUST load state when resuming a session by `session_id`

**FR4.5** The system MUST support multiple concurrent sessions with isolated state

**FR4.6** The system MUST provide database connection configuration via environment variables:
- `DATABASE_URL` or `REDIS_URL`
- Connection pooling parameters
- Timeout settings

**FR4.7** The system MUST handle database connection errors gracefully (fallback to in-memory state with warning)

### FR5: Agent Execution Streaming

**FR5.1** The system MUST stream LangGraph agent execution in real-time using Chainlit steps

**FR5.2** The system MUST create a Chainlit step for each agent:
```python
async with cl.Step(name="Query Classifier", type="tool") as step:
    # Execute agent
    step.output = agent_output
```

**FR5.3** The system MUST display agent progress indicators (loading, completed, failed)

**FR5.4** The system MUST show intermediate results for each agent (query type, retrieved verses, confidence scores)

**FR5.5** The system MUST stream the final response token-by-token if the LLM supports streaming

**FR5.6** The system MUST display total execution time for each agent and overall query

### FR6: Task 2.3 Metrics Integration

**FR6.1** The system MUST keep all Task 2.3 metrics features:
- Performance alerts (>10s threshold with slowest agent identification)
- Source attribution (unique verses, total chunks, commentaries by author)
- Similarity scores (with 🟢🟡🔴 confidence indicators)
- Real-time dashboard (session metrics aggregation)
- Metrics export (JSON with timestamp)

**FR6.2** The system MUST collect real metrics from LangGraph execution:
- Actual agent timing (not simulated)
- Actual token usage from LLM API responses
- Actual cache status from vector DB and LLM providers
- Actual confidence scores from agents

**FR6.3** The system MUST display metrics in the same format as mock workflow (maintain UI consistency)

**FR6.4** The system MUST update the real-time dashboard after each query with aggregated session metrics

**FR6.5** The system MUST support exporting real workflow metrics to JSON files

### FR7: Error Handling & Retry

**FR7.1** The system MUST catch and handle errors from:
- LangGraph workflow execution
- Vector database queries
- LLM API calls
- Database connection issues

**FR7.2** The system MUST display user-friendly error messages in Chainlit:
```markdown
❌ **Error Processing Query**

An error occurred: [brief error description]

**Details**: [technical details if available]

**Suggestion**: Try rephrasing your query or retry.

[Retry Button]
```

**FR7.3** The system MUST provide a retry button that re-executes the failed query

**FR7.4** The system MUST log detailed error information for debugging (stack trace, state, timestamps)

**FR7.5** The system MUST NOT crash the Chainlit app on workflow errors (graceful degradation)

**FR7.6** The system MUST clear error state after successful retry

### FR8: Session Management

**FR8.1** The system MUST generate unique session IDs for each user connection

**FR8.2** The system MUST initialize session state on `@on_chat_start`:
```python
{
    "session_id": str,
    "created_at": datetime,
    "message_count": int,
    "conversation_history": list,
    "session_data": list,  # For Task 2.3 dashboard
    "dashboard_message_id": str,
    "workflow_mode": "mock" | "real"
}
```

**FR8.3** The system MUST support resuming sessions by providing a session ID (future: via URL parameter or session list)

**FR8.4** The system MUST clean up session data on `@on_chat_end` (log stats, close connections)

**FR8.5** The system MUST implement session timeout (default: 1 hour of inactivity)

**FR8.6** The system MUST allow configuring session timeout via environment variable

### FR9: Configuration Management

**FR9.1** The system MUST support configuration via environment variables:
```bash
# Workflow Configuration
WORKFLOW_MODE=mock|real              # Default: mock
ENABLE_CHAINLIT=true|false           # Default: true (existing)

# Database Configuration
DATABASE_URL=postgresql://...         # For PostgreSQL checkpointing
REDIS_URL=redis://...                 # For Redis checkpointing
DB_POOL_SIZE=10                       # Connection pool size
DB_POOL_TIMEOUT=30                    # Connection timeout (seconds)

# LangGraph Configuration
LANGGRAPH_TRACING=true|false         # Enable LangSmith tracing
LANGGRAPH_PROJECT=bhagavad-gita-chatbot  # LangSmith project name

# Performance Configuration
QUERY_TIMEOUT=10                      # Max query time (seconds)
SESSION_TIMEOUT=3600                  # Session timeout (seconds)
CONVERSATION_HISTORY_LIMIT=3          # Top-k conversation context

# Embeddings Configuration (for conversation history)
CONVERSATION_EMBEDDING_MODEL=text-embedding-3-small
CONVERSATION_EMBEDDING_CACHE=true
```

**FR9.2** The system MUST validate environment variables at startup and fail fast with clear error messages

**FR9.3** The system MUST provide default values for all optional configuration

**FR9.4** The system MUST log the active configuration at startup (excluding sensitive values)

### FR10: LangGraph State Schema Compatibility

**FR10.1** The system MUST use the same state schema as defined in `graph.py` (from agent-architecture.md):
```python
class ChatbotState(TypedDict):
    # Input Layer
    query: str
    language: Literal["en", "hi"]
    session_id: Optional[str]

    # Classification Layer
    query_type: Literal["verse_lookup", "thematic", "philosophical"]
    classification_confidence: float

    # Retrieval Layer
    retrieved_verses: List[Dict]

    # Synthesis Layer
    synthesized_response: str
    citations: List[str]

    # Validation Layer
    confidence_score: float

    # Output Layer
    final_response: str

    # Context & History
    conversation_history: Annotated[List[Dict], add]
```

**FR10.2** The system MUST map LangGraph state fields to Chainlit UI display elements

**FR10.3** The system MUST handle state updates from LangGraph reducers (e.g., `conversation_history` with `add` reducer)

---

## Non-Goals (Out of Scope)

**NG1**: **Agent Implementation Changes** - This integration will NOT modify existing LangGraph agents. Agents must work as-is from `graph.py`.

**NG2**: **Multi-User Authentication** - No user accounts, login, or role-based access control. Open access for development/internal use only.

**NG3**: **Production Deployment** - Not deploying to cloud or setting up Kubernetes. Local development environment only.

**NG4**: **Advanced UI Features** - No new Chainlit widgets, themes, or UI components beyond what's needed for integration.

**NG5**: **Performance Optimization** - No caching layer, query optimization, or agent parallelization. Use agents as-is and accept current performance.

**NG6**: **Conversation Analytics** - No conversation analytics dashboard, user behavior tracking, or advanced reporting beyond Task 2.3 metrics.

**NG7**: **Voice/Audio Input** - Text-only interface. No voice input or audio responses.

**NG8**: **Mobile Optimization** - Desktop browser only. No mobile-responsive design or native mobile app.

**NG9**: **Data Export Formats** - Only JSON export (Task 2.3). No CSV, PDF, or other formats.

**NG10**: **Automated Testing** - No E2E tests for Chainlit integration. Manual testing only for this phase.

---

## Design Considerations

### UI/UX Design

**Workflow Mode Indicator**:
- Display banner at top: `[MOCK MODE] Using simulated agents for testing` or `[REAL MODE] Connected to LangGraph workflow`
- Color-coded: Yellow for mock, green for real

**Conversation History Display**:
- Collapsible sidebar showing past queries and responses
- Highlight semantically similar previous turns when context is used
- Clear indication when conversation history is included in query context

**Error Display**:
- Distinct error message box with red background
- Include retry button and "Report Issue" link (logs error details)

**Streaming Visualization**:
- Reuse existing Chainlit step visualization from mock workflow
- Add "Real Agent" badge to distinguish from mock
- Show token count and execution time per agent

**Metrics Dashboard**:
- Keep existing dashboard design (Task 2.3)
- Add "Real Workflow" indicator
- Show database connection status

### Database Schema

**Conversations Table** (PostgreSQL):
```sql
CREATE TABLE conversations (
    session_id UUID PRIMARY KEY,
    created_at TIMESTAMP NOT NULL,
    last_active_at TIMESTAMP NOT NULL,
    message_count INTEGER DEFAULT 0,
    workflow_mode VARCHAR(10),
    metadata JSONB
);

CREATE TABLE conversation_turns (
    turn_id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES conversations(session_id),
    turn_number INTEGER NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    user_query TEXT NOT NULL,
    bot_response TEXT NOT NULL,
    query_type VARCHAR(20),
    state JSONB,  -- Full LangGraph state
    embedding VECTOR(1536),  -- For semantic search
    INDEX idx_session_turns (session_id, turn_number),
    INDEX idx_embedding (embedding)  -- Using pgvector
);
```

**Redis Keys** (Alternative to PostgreSQL):
```
session:{session_id}:metadata  # Session info (hash)
session:{session_id}:turns     # Conversation turns (list of JSON)
session:{session_id}:state     # Current LangGraph state (JSON)
session:{session_id}:embeddings  # Turn embeddings (for semantic search)
```

---

## Technical Considerations

### Dependencies

**New Dependencies Required**:
```toml
# Database persistence
psycopg2-binary = "^2.9.9"      # PostgreSQL adapter
redis = "^5.0.1"                # Redis client
langgraph-checkpoint-postgres = "^0.0.1"  # LangGraph PostgreSQL checkpointing
# OR
langgraph-checkpoint-redis = "^0.0.1"     # LangGraph Redis checkpointing

# Vector operations for conversation history
pgvector = "^0.2.4"             # PostgreSQL vector extension
sentence-transformers = "^2.2.2"  # For embedding conversation history
```

**Existing Dependencies** (already in project):
```toml
chainlit = "^1.0.0"
langgraph = "^0.2.0"
langchain = "^0.3.0"
```

### Integration Architecture

**File Structure**:
```
src/bhagavad_gita_chatbot/ui/
├── __init__.py
├── app.py                      # Main Chainlit app (existing)
├── workflow.py                 # Mock workflow (existing)
├── real_workflow.py            # NEW: Real LangGraph integration
├── conversation_memory.py      # NEW: RAG-enhanced conversation history
├── state_manager.py            # NEW: Database persistence layer
└── config.py                   # NEW: Configuration management

src/bhagavad_gita_chatbot/graph.py  # Existing LangGraph workflow
```

**Integration Points**:

1. **app.py Modification**:
```python
from bhagavad_gita_chatbot.ui.config import get_workflow_mode
from bhagavad_gita_chatbot.ui.workflow import run_mock_workflow
from bhagavad_gita_chatbot.ui.real_workflow import run_real_workflow

@cl.on_message
async def on_message(message: cl.Message):
    workflow_mode = get_workflow_mode()

    if workflow_mode == "mock":
        state = await run_mock_workflow(message.content)
    else:  # workflow_mode == "real"
        state = await run_real_workflow(message.content)

    # Rest of message handling (same for both modes)
    ...
```

2. **real_workflow.py Structure**:
```python
from bhagavad_gita_chatbot.graph import create_workflow
from bhagavad_gita_chatbot.ui.conversation_memory import get_conversation_context
from bhagavad_gita_chatbot.ui.state_manager import StateManager

async def run_real_workflow(query: str) -> dict:
    """Execute real LangGraph workflow with conversation context."""

    # Get conversation context
    session_id = cl.user_session.get("session_id")
    context = await get_conversation_context(query, session_id)

    # Prepare input state
    input_state = {
        "query": query,
        "session_id": session_id,
        "conversation_history": context
    }

    # Execute workflow with streaming
    state_manager = StateManager()
    workflow = create_workflow(checkpointer=state_manager.checkpointer)

    async for event in workflow.astream(input_state):
        # Stream agent steps to Chainlit
        await stream_agent_step(event)

    # Save conversation turn
    await state_manager.save_turn(session_id, query, state["final_response"])

    return state
```

3. **conversation_memory.py Structure**:
```python
from sentence_transformers import SentenceTransformer
from typing import List, Dict

class ConversationMemory:
    """RAG-enhanced conversation history with semantic search."""

    def __init__(self, model_name: str = "text-embedding-3-small"):
        self.model = SentenceTransformer(model_name)
        self.db = get_database_connection()

    async def search_history(self, query: str, session_id: str, top_k: int = 3) -> List[Dict]:
        """Semantic search over conversation history."""
        query_embedding = self.model.encode(query)

        # Vector similarity search in database
        results = await self.db.vector_search(
            embedding=query_embedding,
            session_id=session_id,
            limit=top_k
        )

        return results

    async def add_turn(self, session_id: str, query: str, response: str, state: dict):
        """Add conversation turn with embedding."""
        combined_text = f"Query: {query}\nResponse: {response}"
        embedding = self.model.encode(combined_text)

        await self.db.insert_turn(
            session_id=session_id,
            query=query,
            response=response,
            embedding=embedding,
            state=state
        )
```

### Performance Considerations

**Target Latencies** (same as current):
- Verse lookup: <2s
- Thematic queries: <5s
- Philosophical queries: <10s
- Conversation history search: <500ms

**Optimization Strategies**:
1. Connection pooling for database (pool size: 10)
2. Embedding caching for repeated queries
3. Conversation history limited to top-3 relevant turns
4. Async database operations (no blocking)
5. LangGraph streaming for progressive UI updates

### Error Recovery

**Error Types**:
1. **LangGraph Execution Error**: Display error + retry button
2. **Database Connection Error**: Fallback to in-memory state + warning banner
3. **LLM API Error**: Display error with suggestion to retry
4. **Vector DB Error**: Display error + suggest checking embeddings
5. **Timeout Error**: Display timeout message + increase timeout suggestion

**Logging Strategy**:
- Log all errors to `logs/chainlit_errors.log`
- Include: timestamp, session_id, query, error type, stack trace
- Send critical errors to LangSmith for monitoring

---

## Success Metrics

### Functional Success Criteria

1. **Real Workflow Integration**: 100% of queries execute through actual LangGraph workflow in "real" mode
2. **Multi-Turn Context**: 90% of follow-up questions correctly use conversation history
3. **Response Accuracy**: ≥90% of responses contain accurate verse references (same as current target)
4. **Mode Toggle**: Switch between mock/real modes in <1 second (environment variable change)
5. **Error Recovery**: 100% of errors display user-friendly messages with retry option

### Performance Success Criteria

1. **Response Time**: 95th percentile query time <10 seconds (philosophical queries)
2. **Conversation Search**: Semantic search over history <500ms
3. **Database Operations**: Save/load state <200ms per operation
4. **Streaming Latency**: First token from LLM displayed <2s

### Quality Success Criteria

1. **Task 2.3 Metrics**: All metrics features work with real workflow (100% feature parity)
2. **Conversation Memory**: Semantic search recalls relevant past turns with ≥80% accuracy
3. **State Persistence**: Sessions resume correctly after close/reopen (100% success rate)
4. **Agent Visibility**: All 5 agents stream execution details in real-time

### Developer Experience Success Criteria

1. **Setup Time**: New developer can set up real workflow integration in <30 minutes
2. **Documentation**: All configuration options documented with examples
3. **Error Messages**: 100% of errors have actionable error messages
4. **Testing**: Mock mode allows UI testing without database/LLM dependencies

---

## Open Questions

**Q1**: **PostgreSQL vs. Redis for state persistence?**
- PostgreSQL: Better for structured data, queryability, pgvector support
- Redis: Faster, simpler, but requires separate vector store
- **Recommendation**: Start with PostgreSQL for all-in-one solution

**Q2**: **Embedding model for conversation history?**
- Options: OpenAI `text-embedding-3-small`, Sentence Transformers `all-MiniLM-L6-v2`
- **Consideration**: Should match or be compatible with main embedding model
- **Recommendation**: Use same model as verse embeddings for consistency

**Q3**: **Session resumption mechanism?**
- Option A: Manual (user provides session ID)
- Option B: Automatic (store session ID in browser local storage)
- Option C: Session list UI (show recent sessions to resume)
- **Recommendation**: Start with A (manual), add B later for UX

**Q4**: **Conversation history pruning strategy?**
- When should old conversation turns be archived or deleted?
- **Consideration**: Storage cost vs. long-term memory value
- **Recommendation**: Archive turns >30 days old, keep session metadata

**Q5**: **LangGraph streaming vs. batch execution?**
- Streaming: Better UX, more complex implementation
- Batch: Simpler, but no progressive updates
- **Recommendation**: Use streaming for better UX (aligns with FR5)

**Q6**: **Fallback behavior when database unavailable?**
- Option A: Block all queries with error message
- Option B: Fallback to in-memory state (lose persistence)
- Option C: Queue queries and retry when DB reconnects
- **Recommendation**: Option B (graceful degradation) per FR4.7

**Q7**: **How to handle conversation branching?**
- If user retries a query, should it create a branch or replace the turn?
- **Consideration**: Affects conversation history integrity
- **Recommendation**: Create new branch (preserve all attempts)

**Q8**: **Integration with existing LangSmith tracing?**
- Should Chainlit sessions be linked to LangSmith traces?
- **Recommendation**: Yes, pass session_id to LangSmith for correlation

---

## Implementation Phases (Suggested)

### Phase 1: Basic Integration (Week 1)
- Implement workflow mode toggle (FR2)
- Connect Chainlit to real LangGraph workflow (FR1)
- Basic error handling and retry (FR7)
- Verify agent streaming works (FR5)

### Phase 2: Conversation Memory (Week 2)
- Implement database schema and state manager (FR4)
- Add conversation history storage (FR3.1, FR3.2)
- Implement semantic search over history (FR3.3, FR3.4)
- Test multi-turn conversations

### Phase 3: Metrics Integration (Week 3)
- Integrate Task 2.3 metrics with real workflow (FR6)
- Verify performance alerts work with actual timing
- Test dashboard with real metrics
- Validate metrics export

### Phase 4: Polish & Testing (Week 4)
- Add workflow mode indicator UI
- Improve error messages and retry UX
- Load testing and performance validation
- Documentation and deployment guide

---

## Acceptance Criteria

**Integration is complete when:**

1. ✅ User can switch between mock and real workflows via `WORKFLOW_MODE` environment variable
2. ✅ Real workflow executes all 5 agents (Classifier, Router, Retrieval, Synthesis, Validator) with actual LLM calls
3. ✅ User can have multi-turn conversations where follow-up questions use conversation context
4. ✅ Conversation history is stored in PostgreSQL/Redis and persists across sessions
5. ✅ Semantic search over conversation history retrieves relevant past turns (top-3)
6. ✅ Agent execution streams in real-time with Chainlit steps showing progress
7. ✅ All Task 2.3 metrics features work with real workflow (alerts, dashboard, export)
8. ✅ Errors display user-friendly messages with retry button
9. ✅ Performance targets met: <10s for philosophical queries, <500ms for history search
10. ✅ Session management works: unique IDs, initialization, cleanup, timeout
11. ✅ Configuration managed via environment variables with validation
12. ✅ Database connection errors handled gracefully (fallback to in-memory)

---

## Related Documentation

- **Current Chainlit Implementation**: Task 2.3 (Performance Metrics & Monitoring UI)
- **Architecture Diagrams**: `analysis/diagrams/agent-architecture.md` (Chainlit section)
- **LangGraph State Schema**: `analysis/diagrams/agent-architecture.md` (State Schema Design section)
- **Mock Workflow**: `src/bhagavad_gita_chatbot/ui/workflow.py:552-904`
- **Task List**: `tasks/0001-subtasks-bhagavad-gita-chatbot.md`

---

## Appendix: Example Conversation Flow

### Example 1: Multi-Turn Conversation with Context

**Turn 1**:
```
User: What does the Gita say about karma yoga?

System: [Executes real workflow]
- Classifier: "thematic" (confidence: 0.85)
- Retrieval: Found 5 verses (BG 2.47, 3.19, 4.18, 18.2, 18.6)
- Synthesis: [LLM generates response with citations]
- Validator: Confidence 0.92

Response: Karma yoga, the path of selfless action, is a central teaching...
[Full response with verse citations]
```

**Turn 2**:
```
User: Tell me more about the verse you mentioned about detachment.

System: [Semantic search over conversation history]
- Found relevant turn: Turn 1 mentioned BG 2.47 about action without attachment
- Added to conversation context

[Executes real workflow with context]
- Classifier: "verse_lookup" (extracted: BG 2.47)
- Retrieval: Direct lookup of BG 2.47
- Synthesis: [Focused response on that specific verse]

Response: Bhagavad Gita 2.47 states: "You have a right to perform your prescribed duty..."
[Detailed explanation of the verse]
```

**Turn 3**:
```
User: How do I apply this in my daily life?

System: [Semantic search finds Turn 1 and Turn 2 context]
- Context: Previous discussion about karma yoga and BG 2.47

[Executes real workflow with context]
- Classifier: "philosophical" (confidence: 0.90)
- Retrieval: Searches for practical application verses
- Synthesis: [LLM synthesizes practical guidance with conversation context]

Response: Building on our earlier discussion of karma yoga and BG 2.47, here are practical ways...
[Personalized guidance referencing previous conversation]
```

---

**End of PRD**
