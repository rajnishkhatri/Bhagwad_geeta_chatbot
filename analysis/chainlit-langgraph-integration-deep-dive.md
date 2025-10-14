# Chainlit + LangGraph Integration: Deep Dive Analysis & Implementation Plan

**Document ID**: Analysis-002
**Related PRD**: 0002-prd-chainlit-langgraph-integration.md
**Created**: 2025-10-13
**Status**: Planning

---

## Table of Contents

1. [Technical Challenges Analysis](#technical-challenges-analysis)
2. [Risk Assessment & Mitigation](#risk-assessment--mitigation)
3. [Architecture Deep Dive](#architecture-deep-dive)
4. [Detailed Implementation Plan](#detailed-implementation-plan)
5. [Code Examples & Patterns](#code-examples--patterns)
6. [Testing Strategy](#testing-strategy)
7. [Performance Analysis](#performance-analysis)
8. [Migration Path](#migration-path)

---

## Technical Challenges Analysis

### Challenge 1: LangGraph Streaming Integration with Chainlit

**Problem**: LangGraph uses `astream()` which yields events per node execution. Chainlit expects step-based UI updates. Mapping between these two models is non-trivial.

**Complexity**: ⚠️⚠️⚠️ HIGH

**Details**:

LangGraph streaming produces events like:
```python
async for event in workflow.astream(input_state):
    # event = {
    #   "node_name": "classifier",
    #   "output": {...},
    #   "metadata": {...}
    # }
```

Chainlit steps require:
```python
async with cl.Step(name="Classifier", type="tool") as step:
    step.input = "..."
    step.output = "..."
    step.language = "json"
```

**Challenges**:
1. **Event Timing**: LangGraph emits events AFTER node execution completes. We need BEFORE and AFTER events for proper "loading → completed" UI state.
2. **Nested Steps**: If an agent calls tools internally, we need nested Chainlit steps.
3. **Parallel Execution**: If LangGraph runs nodes in parallel, how do we display concurrent steps?
4. **Error Events**: Failed nodes may not emit standard events. Need error event handling.
5. **State Updates**: Events contain partial state updates. Need to merge them to maintain complete state.

**Mitigation Strategies**:

**Strategy 1: Event Wrapper with State Machine**
```python
class ChainlitStreamAdapter:
    """Adapts LangGraph streaming events to Chainlit steps."""

    def __init__(self):
        self.active_steps = {}  # node_name -> cl.Step
        self.state = {}  # Accumulated state

    async def handle_event(self, event: dict):
        node_name = event.get("node_name")
        event_type = event.get("type")  # "start", "output", "error"

        if event_type == "start":
            # Create Chainlit step
            step = cl.Step(name=self._format_name(node_name), type="tool")
            await step.send()
            self.active_steps[node_name] = step

        elif event_type == "output":
            # Update step with output
            step = self.active_steps.get(node_name)
            if step:
                output = event.get("output", {})
                step.output = self._format_output(output)
                await step.update()

        elif event_type == "error":
            # Mark step as failed
            step = self.active_steps.get(node_name)
            if step:
                step.is_error = True
                step.output = str(event.get("error"))
                await step.update()

        # Merge state
        self.state.update(event.get("output", {}))
```

**Strategy 2: Pre-announce Steps**
```python
async def run_real_workflow_with_streaming(query: str):
    # Pre-create all steps (known workflow structure)
    steps = {
        "classifier": cl.Step(name="Query Classifier", type="tool"),
        "router": cl.Step(name="Router", type="tool"),
        "retrieval": cl.Step(name="Retrieval Agent", type="tool"),
        "synthesis": cl.Step(name="Synthesis Agent", type="tool"),
        "validator": cl.Step(name="Validator Agent", type="tool"),
    }

    # Send all steps at once (show as "queued")
    for step in steps.values():
        await step.send()

    # Execute workflow and update steps as events arrive
    async for event in workflow.astream(input_state):
        node_name = event["node_name"]
        if node_name in steps:
            steps[node_name].output = format_output(event["output"])
            await steps[node_name].update()
```

**Recommendation**: Use Strategy 2 (Pre-announce Steps) for predictable workflow structure. Add Strategy 1 (Event Wrapper) if workflow becomes dynamic.

---

### Challenge 2: Conversation History with Semantic Search

**Problem**: Implementing RAG over conversation history requires embedding generation, vector storage, and semantic search - all adding latency to each query.

**Complexity**: ⚠️⚠️⚠️ HIGH

**Details**:

For each query with conversation context:
1. **Embed the query** (~100-300ms with OpenAI API, ~50ms with local model)
2. **Search conversation history** (Vector similarity in database)
3. **Retrieve top-k turns** (May need to fetch full turn data)
4. **Inject into LangGraph state** (Serialize and add to context)

Total overhead: **200-500ms per query**

**Challenges**:

1. **Embedding Cost**: OpenAI embeddings cost $0.0001 per 1K tokens. For 100 queries/day with 50-token queries: ~$0.005/day = $1.50/year. Negligible but adds up at scale.

2. **Vector Search Performance**:
   - PostgreSQL with pgvector: ~10-50ms for <10K vectors, degrades to 100-500ms at >100K vectors
   - Need indexing strategy (IVFFlat or HNSW)
   - Index build time can block inserts

3. **Context Window Management**:
   - LLMs have token limits (Claude 200K, GPT-4 128K)
   - Conversation history + query + retrieved verses + prompt can exceed limits
   - Need intelligent truncation strategy

4. **Relevance Quality**:
   - Semantic search may retrieve irrelevant turns
   - Need relevance threshold (e.g., cosine similarity > 0.7)
   - May need re-ranking with cross-encoder

5. **Cold Start**: First query in session has no history to search. Need graceful handling.

**Mitigation Strategies**:

**Strategy 1: Lazy Embedding (Only When Needed)**
```python
async def get_conversation_context(query: str, session_id: str) -> list:
    """Get conversation context only if query suggests follow-up."""

    # Heuristic: Check if query seems like a follow-up
    follow_up_indicators = [
        "tell me more", "what about", "that verse", "you mentioned",
        "earlier", "previous", "that chapter", "more details"
    ]

    is_follow_up = any(indicator in query.lower() for indicator in follow_up_indicators)

    if not is_follow_up:
        return []  # Skip semantic search for standalone queries

    # Only embed and search if likely to be useful
    query_embedding = await embed_text(query)
    context = await search_history(query_embedding, session_id, top_k=3)

    return context
```

**Strategy 2: Hybrid Search (Keyword + Semantic)**
```python
async def search_history(query: str, session_id: str, top_k: int = 3):
    """Hybrid search: fast keyword filtering + semantic re-ranking."""

    # Step 1: Fast keyword filter (no embedding needed)
    # Extract key terms from query
    keywords = extract_keywords(query)  # e.g., ["karma", "yoga"]

    # PostgreSQL full-text search (very fast)
    candidate_turns = await db.execute(
        """
        SELECT turn_id, user_query, bot_response, embedding
        FROM conversation_turns
        WHERE session_id = $1
          AND (
            to_tsvector('english', user_query) @@ to_tsquery($2)
            OR to_tsvector('english', bot_response) @@ to_tsquery($2)
          )
        ORDER BY turn_number DESC
        LIMIT 20  -- Get more candidates
        """,
        session_id, " | ".join(keywords)
    )

    if not candidate_turns:
        return []

    # Step 2: Semantic re-ranking on candidates only
    query_embedding = await embed_text(query)

    scored_turns = []
    for turn in candidate_turns:
        similarity = cosine_similarity(query_embedding, turn["embedding"])
        if similarity > 0.7:  # Relevance threshold
            scored_turns.append((similarity, turn))

    # Return top-k most similar
    scored_turns.sort(key=lambda x: x[0], reverse=True)
    return [turn for _, turn in scored_turns[:top_k]]
```

**Strategy 3: Embedding Caching**
```python
class EmbeddingCache:
    """Cache embeddings to avoid redundant API calls."""

    def __init__(self):
        self.cache = {}  # query_hash -> embedding
        self.max_size = 10000

    async def get_embedding(self, text: str) -> list:
        text_hash = hashlib.sha256(text.encode()).hexdigest()

        if text_hash in self.cache:
            return self.cache[text_hash]

        # Generate embedding
        embedding = await openai_embed(text)

        # Cache it
        if len(self.cache) < self.max_size:
            self.cache[text_hash] = embedding

        return embedding
```

**Recommendation**: Implement Strategy 1 (Lazy Embedding) + Strategy 2 (Hybrid Search) for best performance/cost tradeoff. Add Strategy 3 (Caching) if embedding API becomes bottleneck.

---

### Challenge 3: Database Persistence & Connection Management

**Problem**: Adding database persistence introduces new failure modes (connection loss, deadlocks, slow queries) that mock workflow didn't have.

**Complexity**: ⚠️⚠️ MEDIUM-HIGH

**Details**:

**PostgreSQL Challenges**:

1. **Connection Pooling**:
   - Each Chainlit session needs database connection
   - Connection pool exhaustion can block new queries
   - Need monitoring and tuning

2. **Schema Migrations**:
   - Adding new fields to conversation_turns requires migration
   - Need migration strategy (Alembic, manual SQL)
   - Downtime considerations

3. **pgvector Setup**:
   - Requires PostgreSQL extension installation
   - Need specific PostgreSQL version (≥11 for pgvector)
   - May not be available on all hosting platforms

4. **Query Performance**:
   - Without proper indexes, queries slow down linearly with data growth
   - Index maintenance overhead on inserts
   - Need query optimization

5. **Backup & Recovery**:
   - Conversation data is valuable user data
   - Need backup strategy
   - Point-in-time recovery considerations

**Redis Challenges**:

1. **Memory Limits**:
   - Redis stores everything in RAM
   - Conversation history can grow large (multi-turn, embeddings)
   - Need eviction policy or archival strategy

2. **Persistence Configuration**:
   - RDB snapshots vs AOF logs tradeoff
   - Snapshot frequency affects data loss risk
   - AOF rewrite can cause latency spikes

3. **Vector Search**:
   - Redis doesn't have native vector search (need RediSearch module)
   - RediSearch vector similarity slower than pgvector for large datasets
   - Module installation complexity

4. **Data Structures**:
   - Need to serialize conversation turns to Redis-compatible format
   - JSON vs MessagePack vs custom format
   - Deserialization overhead on reads

**Mitigation Strategies**:

**Strategy 1: Connection Pool with Health Checks**
```python
import asyncpg
from asyncpg.pool import Pool

class DatabaseManager:
    """Manages PostgreSQL connection pool with health monitoring."""

    def __init__(self):
        self.pool: Optional[Pool] = None
        self.health_check_interval = 60  # seconds

    async def initialize(self):
        """Initialize connection pool with proper settings."""
        self.pool = await asyncpg.create_pool(
            dsn=os.getenv("DATABASE_URL"),
            min_size=5,          # Minimum connections
            max_size=20,         # Maximum connections
            max_queries=50000,   # Recycle connection after N queries
            max_inactive_connection_lifetime=300,  # Recycle idle connections
            command_timeout=30,  # Query timeout
        )

        # Start health check loop
        asyncio.create_task(self._health_check_loop())

    async def _health_check_loop(self):
        """Periodically check pool health."""
        while True:
            await asyncio.sleep(self.health_check_interval)
            try:
                async with self.pool.acquire() as conn:
                    await conn.fetchval("SELECT 1")
            except Exception as e:
                logger.error(f"Database health check failed: {e}")
                # Alert or trigger reconnection

    async def execute(self, query: str, *args):
        """Execute query with automatic retry on connection errors."""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                async with self.pool.acquire() as conn:
                    return await conn.fetch(query, *args)
            except asyncpg.exceptions.ConnectionDoesNotExistError:
                if attempt == max_retries - 1:
                    raise
                await asyncio.sleep(0.5 * (2 ** attempt))  # Exponential backoff
```

**Strategy 2: Graceful Degradation**
```python
async def save_conversation_turn(session_id: str, query: str, response: str):
    """Save conversation turn with graceful fallback."""

    try:
        # Attempt database save
        await db.insert_turn(session_id, query, response)
        logger.info(f"Saved turn to database: {session_id}")

    except DatabaseConnectionError as e:
        # Fallback: Save to in-memory session
        logger.warning(f"Database unavailable, using in-memory storage: {e}")

        session_data = cl.user_session.get("conversation_history", [])
        session_data.append({
            "query": query,
            "response": response,
            "timestamp": datetime.now().isoformat()
        })
        cl.user_session.set("conversation_history", session_data)

        # Display warning to user
        await cl.Message(
            content="⚠️ **Note**: Database temporarily unavailable. "
                    "Conversation history will not persist after this session.",
            author="system"
        ).send()

    except Exception as e:
        # Log unexpected errors but don't crash
        logger.error(f"Failed to save conversation turn: {e}", exc_info=True)
```

**Strategy 3: Schema Migration with Alembic**
```python
# alembic/versions/001_initial_schema.py
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

def upgrade():
    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('session_id', sa.UUID(), primary_key=True),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False),
        sa.Column('last_active_at', sa.TIMESTAMP(), nullable=False),
        sa.Column('message_count', sa.Integer(), default=0),
        sa.Column('workflow_mode', sa.String(10)),
        sa.Column('metadata', sa.JSON()),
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
        sa.Column('embedding', Vector(1536)),  # OpenAI embedding dimension
    )

    # Create indexes
    op.create_index('idx_session_turns', 'conversation_turns', ['session_id', 'turn_number'])
    op.create_index('idx_embedding_ivfflat', 'conversation_turns', ['embedding'],
                    postgresql_using='ivfflat',
                    postgresql_with={'lists': 100})

def downgrade():
    op.drop_table('conversation_turns')
    op.drop_table('conversations')
```

**Recommendation**: Use Strategy 1 (Connection Pool) + Strategy 2 (Graceful Degradation) for robustness. Implement Strategy 3 (Alembic Migrations) from the start for schema evolution.

**Decision: PostgreSQL vs Redis**

| Criterion | PostgreSQL | Redis | Winner |
|-----------|-----------|-------|--------|
| Structured Data | ✅ Native SQL | ❌ Needs serialization | PostgreSQL |
| Vector Search | ✅ pgvector (fast) | ⚠️ RediSearch (slower) | PostgreSQL |
| Persistence | ✅ Disk-based | ⚠️ RAM + snapshots | PostgreSQL |
| Query Flexibility | ✅ SQL, indexes | ❌ Limited queries | PostgreSQL |
| Performance | ⚠️ Slower writes | ✅ Faster reads/writes | Redis |
| Setup Complexity | ⚠️ Extension needed | ⚠️ Module needed | Tie |
| Cost | ✅ Low (disk) | ❌ High (RAM) | PostgreSQL |

**Recommendation**: **PostgreSQL with pgvector** for this use case. Better for structured conversation data, vector search, and cost-effectiveness.

---

### Challenge 4: State Schema Compatibility & Reducers

**Problem**: LangGraph state uses TypedDict with reducers (e.g., `Annotated[List[Dict], add]`). Chainlit doesn't understand reducers. Need to handle state updates correctly.

**Complexity**: ⚠️⚠️ MEDIUM

**Details**:

LangGraph state with reducer:
```python
from typing import Annotated
from operator import add

class ChatbotState(TypedDict):
    query: str
    conversation_history: Annotated[List[Dict], add]  # Reducer: append items
```

When agent updates state:
```python
# Agent returns:
{"conversation_history": [{"turn": 2, "query": "new query"}]}

# LangGraph applies 'add' reducer:
# Existing: [{"turn": 1, "query": "old query"}]
# New: [{"turn": 2, "query": "new query"}]
# Result: [{"turn": 1, "query": "old query"}, {"turn": 2, "query": "new query"}]
```

**Challenges**:

1. **Reducer Logic Outside LangGraph**: If we extract state from LangGraph events, we need to manually apply reducer logic.

2. **State Serialization**: PostgreSQL stores state as JSON. Need to serialize/deserialize while preserving reducer semantics.

3. **Partial Updates**: Agents may return partial state updates. Need to merge correctly.

4. **Type Safety**: TypedDict + Annotated types may not serialize directly to JSON.

**Mitigation Strategies**:

**Strategy 1: Let LangGraph Handle Reducers**
```python
async def run_real_workflow(query: str):
    """Let LangGraph manage state, extract final state only."""

    # Prepare input
    input_state = {
        "query": query,
        "session_id": session_id,
        "conversation_history": []  # Will be loaded by checkpointer
    }

    # Execute workflow (LangGraph applies reducers internally)
    config = {"configurable": {"thread_id": session_id}}
    final_state = await workflow.ainvoke(input_state, config)

    # Extract final state (reducers already applied)
    return final_state
```

**Strategy 2: Custom State Manager**
```python
class StateManager:
    """Manages state with reducer-aware updates."""

    def __init__(self):
        self.reducers = {
            "conversation_history": self._add_reducer,
            "citations": self._add_reducer,
        }

    def _add_reducer(self, existing: list, new: list) -> list:
        """Add reducer: append new items to existing list."""
        return existing + new

    def apply_update(self, current_state: dict, update: dict) -> dict:
        """Apply state update with reducer logic."""
        new_state = current_state.copy()

        for key, value in update.items():
            if key in self.reducers:
                # Apply reducer
                reducer = self.reducers[key]
                existing_value = new_state.get(key, [])
                new_state[key] = reducer(existing_value, value)
            else:
                # Simple overwrite
                new_state[key] = value

        return new_state
```

**Recommendation**: Use Strategy 1 (Let LangGraph Handle Reducers) - simplest and most reliable. LangGraph checkpointing already handles this correctly.

---

### Challenge 5: Multi-Turn Context Injection

**Problem**: Injecting conversation history into LangGraph state without breaking agent logic or exceeding token limits.

**Complexity**: ⚠️⚠️ MEDIUM

**Details**:

**Where to inject conversation history?**

Option A: In initial state (before workflow starts)
```python
input_state = {
    "query": "Tell me more about karma",
    "conversation_history": [
        {"query": "What is karma yoga?", "response": "..."},
        {"query": "What did Arjuna ask Krishna?", "response": "..."}
    ]
}
```

Option B: In Classifier agent (modify agent logic)
```python
def classify_query(state: ChatbotState) -> ChatbotState:
    query = state["query"]
    history = state.get("conversation_history", [])

    # Use history to improve classification
    context = "\n".join([f"Q: {h['query']}" for h in history[-3:]])
    full_query = f"Context:\n{context}\n\nCurrent Query: {query}"

    classification = llm.classify(full_query)
    ...
```

Option C: In Synthesis agent (context for response generation)
```python
def synthesize_response(state: ChatbotState) -> ChatbotState:
    query = state["query"]
    history = state.get("conversation_history", [])
    verses = state["retrieved_verses"]

    # Include relevant history in synthesis prompt
    context = format_conversation_context(history)
    prompt = f"""
    Conversation Context:
    {context}

    Current Query: {query}

    Retrieved Verses:
    {format_verses(verses)}

    Synthesize a response...
    """
    ...
```

**Token Limit Management**:
- Claude 3.5 Sonnet: 200K tokens context window
- Average conversation turn: ~500 tokens (query + response + metadata)
- Conversation history (3 turns): ~1,500 tokens
- Retrieved verses (5 verses): ~3,000 tokens
- System prompt + synthesis prompt: ~2,000 tokens
- **Total: ~6,500 tokens** (well within limits)

But at scale:
- 100 turns conversation: ~50,000 tokens (still OK)
- 200 turns: ~100,000 tokens (approaching limit)
- Need truncation strategy

**Mitigation Strategies**:

**Strategy 1: Staged Context Injection**
```python
async def prepare_state_with_context(query: str, session_id: str) -> dict:
    """Prepare state with relevant conversation context."""

    # Get relevant history (semantic search top-3)
    relevant_history = await search_conversation_history(query, session_id, top_k=3)

    # Get recent history (last 2 turns for continuity)
    recent_history = await get_recent_history(session_id, limit=2)

    # Combine and deduplicate
    combined_history = deduplicate_turns(relevant_history + recent_history)

    # Prepare state
    return {
        "query": query,
        "session_id": session_id,
        "conversation_history": combined_history,  # Max 5 turns
        "language": "en"
    }
```

**Strategy 2: Token Budget Management**
```python
def format_conversation_context(history: list, max_tokens: int = 2000) -> str:
    """Format conversation history within token budget."""

    formatted_turns = []
    token_count = 0

    # Sort by relevance (from semantic search scores)
    history_sorted = sorted(history, key=lambda x: x.get("relevance", 0), reverse=True)

    for turn in history_sorted:
        turn_text = f"Q: {turn['query']}\nA: {turn['response'][:500]}..."  # Truncate responses
        turn_tokens = estimate_tokens(turn_text)

        if token_count + turn_tokens > max_tokens:
            break  # Budget exceeded

        formatted_turns.append(turn_text)
        token_count += turn_tokens

    return "\n\n".join(formatted_turns)
```

**Strategy 3: Hierarchical Summarization**
```python
async def get_conversation_summary(session_id: str, max_turns: int = 10) -> str:
    """Get a summarized version of older conversation for long sessions."""

    # Get all turns
    all_turns = await db.get_all_turns(session_id)

    if len(all_turns) <= max_turns:
        return None  # No summarization needed

    # Summarize older turns (beyond last max_turns)
    older_turns = all_turns[:-max_turns]

    # Use LLM to create summary
    turns_text = "\n".join([f"Q: {t['query']}\nA: {t['response']}" for t in older_turns])
    summary_prompt = f"""
    Summarize this conversation about the Bhagavad Gita in 3-5 sentences:

    {turns_text}

    Summary:
    """
    summary = await llm.generate(summary_prompt)

    return summary
```

**Recommendation**: Use Strategy 1 (Staged Context Injection) + Strategy 2 (Token Budget Management) for most cases. Add Strategy 3 (Hierarchical Summarization) for sessions with >50 turns.

---

### Challenge 6: Error Propagation & Recovery

**Problem**: Errors can occur at any stage (Classifier, Retrieval, Synthesis, Validator, Database). Need comprehensive error handling without losing user context.

**Complexity**: ⚠️⚠️ MEDIUM

**Error Scenarios**:

1. **LLM API Error**:
   - Rate limit exceeded
   - Timeout
   - Invalid API key
   - Model unavailable

2. **Vector DB Error**:
   - Connection timeout
   - Index not found
   - Query format invalid

3. **Database Error**:
   - Connection lost
   - Query timeout
   - Constraint violation

4. **LangGraph Error**:
   - Node execution failed
   - State validation failed
   - Infinite loop (max iterations exceeded)

5. **Chainlit Error**:
   - Step update failed
   - Session expired
   - WebSocket disconnected

**Mitigation Strategies**:

**Strategy 1: Hierarchical Error Handling**
```python
class WorkflowError(Exception):
    """Base class for workflow errors."""
    def __init__(self, message: str, recoverable: bool = True, context: dict = None):
        self.message = message
        self.recoverable = recoverable
        self.context = context or {}
        super().__init__(message)

class LLMError(WorkflowError):
    """LLM API error."""
    pass

class VectorDBError(WorkflowError):
    """Vector database error."""
    pass

class DatabaseError(WorkflowError):
    """PostgreSQL/Redis error."""
    pass

async def handle_workflow_error(error: WorkflowError, state: dict):
    """Handle workflow error with user-friendly message and retry logic."""

    # Log error
    logger.error(f"Workflow error: {error.message}", extra={
        "error_type": type(error).__name__,
        "recoverable": error.recoverable,
        "context": error.context,
        "state": state
    })

    # Send to LangSmith
    await langsmith_client.log_error(error)

    # Determine user message
    if isinstance(error, LLMError):
        user_message = f"""
❌ **LLM Service Error**

{error.message}

**What happened**: The language model service encountered an issue.

**What you can do**:
- Click the retry button below
- Try rephrasing your query
- Try again in a few moments

[Retry Button]
"""
    elif isinstance(error, VectorDBError):
        user_message = f"""
❌ **Search Service Error**

{error.message}

**What happened**: The verse search service is temporarily unavailable.

**What you can do**:
- Click retry to try again
- Ask for a specific verse by chapter and number (e.g., "BG 2.47")

[Retry Button]
"""
    elif isinstance(error, DatabaseError):
        user_message = f"""
⚠️ **Storage Service Warning**

{error.message}

**What happened**: Conversation history storage is temporarily unavailable.

**Impact**: Your conversation will continue, but history may not persist after this session.

[Continue Anyway]
"""
    else:
        user_message = f"""
❌ **Unexpected Error**

An unexpected error occurred while processing your query.

**Error Details**: {error.message}

**What you can do**:
- Click retry to try again
- Contact support if the issue persists

[Retry Button] [Report Issue]
"""

    # Send error message to user
    await cl.Message(content=user_message, author="system").send()

    # Return whether retry is possible
    return error.recoverable
```

**Strategy 2: Retry with Exponential Backoff**
```python
async def execute_with_retry(func, max_retries: int = 3, base_delay: float = 1.0):
    """Execute function with exponential backoff retry."""

    for attempt in range(max_retries):
        try:
            return await func()

        except (LLMError, VectorDBError) as e:
            if attempt == max_retries - 1:
                raise  # Final attempt failed

            # Calculate delay
            delay = base_delay * (2 ** attempt) + random.uniform(0, 1)
            logger.warning(f"Attempt {attempt + 1} failed, retrying in {delay:.1f}s: {e}")

            # Show progress to user
            await cl.Message(
                content=f"⏳ Retrying... (Attempt {attempt + 2}/{max_retries})",
                author="system"
            ).send()

            await asyncio.sleep(delay)

        except DatabaseError as e:
            # Don't retry database errors (use fallback instead)
            raise
```

**Strategy 3: State Checkpointing for Recovery**
```python
async def run_real_workflow_with_checkpoints(query: str, session_id: str):
    """Execute workflow with state checkpointing for recovery."""

    checkpointer = PostgresSaver(connection_string=DATABASE_URL)
    config = {
        "configurable": {
            "thread_id": session_id,
            "checkpoint_ns": "workflow"
        }
    }

    try:
        # Execute workflow
        state = await workflow.ainvoke(input_state, config, checkpointer=checkpointer)
        return state

    except WorkflowError as e:
        # Load last successful checkpoint
        last_checkpoint = await checkpointer.aget(config)

        if last_checkpoint:
            logger.info(f"Recovered state from checkpoint: {last_checkpoint.id}")

            # Resume from checkpoint
            state = await workflow.ainvoke(
                last_checkpoint.state,
                config,
                checkpointer=checkpointer
            )
            return state
        else:
            raise  # No checkpoint to recover from
```

**Recommendation**: Implement all three strategies for comprehensive error handling:
1. Hierarchical error classes with clear user messages
2. Automatic retry with backoff for transient errors
3. State checkpointing for crash recovery

---

## Risk Assessment & Mitigation

### Risk Matrix

| Risk | Probability | Impact | Severity | Mitigation |
|------|------------|--------|----------|------------|
| LangGraph streaming breaks Chainlit UI | Medium | High | 🔴 HIGH | Pre-announce steps, event wrapper |
| Conversation search adds >500ms latency | High | Medium | 🟡 MEDIUM | Hybrid search, lazy embedding |
| Database connection pool exhaustion | Medium | High | 🔴 HIGH | Pool monitoring, graceful degradation |
| Token limit exceeded in long conversations | Low | Medium | 🟡 MEDIUM | Token budget management, summarization |
| LLM API rate limits | Medium | Medium | 🟡 MEDIUM | Retry with backoff, fallback models |
| Vector search returns irrelevant history | High | Low | 🟢 LOW | Relevance threshold, hybrid search |
| State serialization bugs with reducers | Low | High | 🟡 MEDIUM | Let LangGraph handle, extensive testing |
| Session state memory leak | Medium | Medium | 🟡 MEDIUM | Session timeout, cleanup on close |
| pgvector setup complexity | Medium | Low | 🟢 LOW | Docker compose, setup script |
| Cold start: no conversation history | N/A | Low | 🟢 LOW | Graceful handling, heuristics |

### Critical Path Risks

**Risk 1: LangGraph + Chainlit Integration Incompatibility**

**Scenario**: LangGraph streaming events don't map cleanly to Chainlit steps, causing UI to freeze or show incorrect progress.

**Impact**: Complete feature blocker. Integration cannot proceed.

**Likelihood**: Medium (LangGraph streaming is well-documented, but Chainlit integration is novel)

**Mitigation**:
1. **Phase 0 POC**: Build minimal POC with single agent to validate streaming integration BEFORE full implementation
2. **Fallback Plan**: If streaming fails, use batch execution with "Processing..." indicator
3. **Community Research**: Check Chainlit Discord/GitHub for LangGraph integration examples

**Risk 2: Performance Degradation**

**Scenario**: Real workflow + conversation search + database operations exceed 10s target latency.

**Impact**: Poor user experience, failure to meet success metrics.

**Likelihood**: High (adding multiple latency sources)

**Mitigation**:
1. **Performance Budget**: Allocate max latency per component (LLM: 5s, DB: 200ms, Search: 300ms, Overhead: 500ms)
2. **Async Operations**: Run independent operations in parallel (embed query while waiting for DB)
3. **Performance Monitoring**: Add detailed timing metrics (per-component) to identify bottlenecks
4. **Circuit Breaker**: Disable conversation search if it consistently exceeds 500ms

---

## Architecture Deep Dive

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Chainlit UI Layer                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ @on_chat_start│  │  @on_message │  │  @on_chat_end│          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                   │
│         ▼                  ▼                  ▼                   │
│  ┌──────────────────────────────────────────────────┐           │
│  │           Session Manager                         │           │
│  │  - session_id, user_session state                 │           │
│  │  - Dashboard message tracking                     │           │
│  └──────────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Workflow Orchestration Layer                  │
│                                                                   │
│  ┌────────────────────────────────────────────────────────┐     │
│  │  Workflow Router (config.py)                           │     │
│  │                                                          │     │
│  │  if WORKFLOW_MODE == "mock":                            │     │
│  │      └─> run_mock_workflow() [existing]                 │     │
│  │                                                          │     │
│  │  elif WORKFLOW_MODE == "real":                          │     │
│  │      └─> run_real_workflow() [NEW]                      │     │
│  └────────────────────────────────────────────────────────┘     │
│                                                                   │
│  ┌────────────────────────────────────────────────────────┐     │
│  │  Real Workflow Integration (real_workflow.py)          │     │
│  │                                                          │     │
│  │  1. Load conversation context                           │     │
│  │     └─> ConversationMemory.search_history()             │     │
│  │                                                          │     │
│  │  2. Prepare LangGraph state                             │     │
│  │     └─> inject conversation_history                     │     │
│  │                                                          │     │
│  │  3. Execute workflow with streaming                     │     │
│  │     └─> workflow.astream() with checkpointer            │     │
│  │                                                          │     │
│  │  4. Stream agent steps to Chainlit                      │     │
│  │     └─> ChainlitStreamAdapter                           │     │
│  │                                                          │     │
│  │  5. Save conversation turn                              │     │
│  │     └─> StateManager.save_turn()                        │     │
│  └────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                     LangGraph Workflow Layer                     │
│                       (graph.py - existing)                      │
│                                                                   │
│   Input State ──> Classifier ──> Router ──> Retrieval ──>       │
│                                                                   │
│   Synthesis ──> Validator ──> Final Response                    │
│                                                                   │
│   └─> Each node streams events via astream()                    │
└─────────────────────────────────────────────────────────────────┘
         │                │              │               │
         ▼                ▼              ▼               ▼
┌──────────────┐  ┌──────────────┐  ┌────────────┐  ┌──────────┐
│ LLM Provider │  │  Vector DB   │  │ PostgreSQL │  │ LangSmith│
│ (Claude/GPT) │  │  (ChromaDB)  │  │ (pgvector) │  │ (Tracing)│
└──────────────┘  └──────────────┘  └────────────┘  └──────────┘
```

### Data Flow

**Query Execution Flow**:

```
1. User submits query in Chainlit
   └─> @on_message triggered

2. Session Manager loads session state
   └─> session_id, message_count, conversation_history

3. Workflow Router selects mode
   └─> Check WORKFLOW_MODE environment variable

4. [IF REAL MODE] ConversationMemory searches history
   ├─> Hybrid search: Keyword filter + semantic ranking
   ├─> Retrieve top-3 relevant turns
   └─> Format as conversation context (JSON)

5. Real Workflow prepares LangGraph state
   ├─> Inject query, session_id, conversation_history
   └─> Load last checkpoint from StateManager

6. LangGraph workflow.astream() executes
   ├─> Stream events: {"node_name": "classifier", "output": {...}}
   ├─> ChainlitStreamAdapter converts to cl.Step updates
   └─> User sees real-time agent progress

7. Each agent executes:
   ├─> Classifier: LLM call (Claude/GPT) + confidence score
   ├─> Router: Conditional routing based on query_type
   ├─> Retrieval: Vector DB search (ChromaDB) + verses
   ├─> Synthesis: LLM call with verses + conversation context
   └─> Validator: LLM call for hallucination detection

8. StateManager saves state checkpoint
   └─> PostgreSQL: conversation_turns table with embedding

9. Response Builder formats final output
   ├─> Apply Task 2.3 metrics (performance alert, source counts, etc.)
   ├─> Update real-time dashboard
   └─> Send final message to user

10. Session Manager updates session
    ├─> Increment message_count
    ├─> Update conversation_history in user_session
    └─> Update last_active_at in database
```

### Component Interfaces

**1. ConversationMemory**

```python
class ConversationMemory:
    """RAG-enhanced conversation history with semantic search."""

    async def search_history(
        self,
        query: str,
        session_id: str,
        top_k: int = 3
    ) -> list[dict]:
        """
        Search conversation history for relevant context.

        Args:
            query: Current user query
            session_id: Session identifier
            top_k: Number of relevant turns to retrieve

        Returns:
            List of relevant conversation turns with scores:
            [
                {
                    "turn_number": 5,
                    "query": "What is karma yoga?",
                    "response": "Karma yoga is...",
                    "relevance": 0.89,
                    "timestamp": "2025-10-13T10:30:00"
                },
                ...
            ]
        """

    async def add_turn(
        self,
        session_id: str,
        query: str,
        response: str,
        state: dict
    ) -> None:
        """
        Add conversation turn with embedding.

        Args:
            session_id: Session identifier
            query: User query
            response: Bot response
            state: Full LangGraph state
        """

    async def get_recent_turns(
        self,
        session_id: str,
        limit: int = 2
    ) -> list[dict]:
        """Get most recent conversation turns for continuity."""
```

**2. StateManager**

```python
class StateManager:
    """Manages LangGraph state persistence with PostgreSQL."""

    def __init__(self):
        self.checkpointer = PostgresSaver(connection_string=DATABASE_URL)
        self.db_manager = DatabaseManager()

    async def save_turn(
        self,
        session_id: str,
        query: str,
        response: str,
        state: dict
    ) -> None:
        """
        Save conversation turn with full state.

        Args:
            session_id: Session identifier
            query: User query
            response: Bot response
            state: Complete LangGraph state
        """

    async def load_session(
        self,
        session_id: str
    ) -> dict:
        """
        Load session metadata and configuration.

        Returns:
            {
                "session_id": "...",
                "created_at": datetime,
                "message_count": 10,
                "workflow_mode": "real",
                "metadata": {...}
            }
        """

    async def get_checkpoint(
        self,
        session_id: str
    ) -> Optional[dict]:
        """Get last LangGraph checkpoint for session."""
```

**3. ChainlitStreamAdapter**

```python
class ChainlitStreamAdapter:
    """Adapts LangGraph streaming events to Chainlit UI updates."""

    async def stream_workflow(
        self,
        workflow: CompiledGraph,
        input_state: dict,
        config: dict
    ) -> dict:
        """
        Execute workflow and stream to Chainlit.

        Args:
            workflow: Compiled LangGraph workflow
            input_state: Initial state
            config: LangGraph configuration

        Returns:
            Final state after workflow execution
        """

    async def handle_event(
        self,
        event: dict
    ) -> None:
        """
        Handle single LangGraph event and update Chainlit UI.

        Args:
            event: LangGraph event
                {
                    "node_name": "classifier",
                    "output": {...},
                    "metadata": {...}
                }
        """
```

---

## Detailed Implementation Plan

### Phase 0: Proof of Concept (Week 0 - 3 days)

**Goal**: Validate core integration feasibility

**Tasks**:

1. **Minimal LangGraph + Chainlit POC**
   - [ ] Create simple LangGraph workflow with 2 nodes
   - [ ] Integrate with Chainlit using astream()
   - [ ] Test event-to-step mapping
   - [ ] Measure latency overhead
   - **Success Criteria**: Events stream to Chainlit steps without freezing UI

2. **PostgreSQL + pgvector Setup**
   - [ ] Install PostgreSQL with pgvector extension
   - [ ] Create test database
   - [ ] Test vector similarity search performance
   - [ ] Benchmark insert/search latency
   - **Success Criteria**: Vector search <100ms for 1K vectors

3. **Conversation Search POC**
   - [ ] Implement basic semantic search
   - [ ] Test with sample conversation history
   - [ ] Measure embedding + search latency
   - **Success Criteria**: End-to-end search <500ms

**Deliverables**:
- POC code in `experiments/chainlit_langgraph_poc.py`
- Performance benchmarks document
- Go/No-Go decision for full integration

---

### Phase 1: Core Integration (Week 1 - 5 days)

**Goal**: Connect Chainlit to real LangGraph workflow

**Day 1-2: Workflow Mode Toggle**

**Tasks**:
1. Create `src/bhagavad_gita_chatbot/ui/config.py`
   ```python
   def get_workflow_mode() -> Literal["mock", "real"]:
       """Get workflow mode from environment."""
       mode = os.getenv("WORKFLOW_MODE", "mock").lower()
       if mode not in ("mock", "real"):
           raise ValueError(f"Invalid WORKFLOW_MODE: {mode}")
       return mode

   def validate_config():
       """Validate all configuration at startup."""
       required_vars = {
           "real": ["DATABASE_URL", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"],
           "mock": []
       }
       mode = get_workflow_mode()
       for var in required_vars[mode]:
           if not os.getenv(var):
               raise ValueError(f"Missing required env var: {var}")
   ```

2. Modify `app.py` to use workflow router
   ```python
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

3. Add workflow mode indicator to UI
   ```python
   @cl.on_chat_start
   async def on_chat_start():
       workflow_mode = get_workflow_mode()
       mode_banner = f"""
       **Mode**: {'🟡 MOCK (Development)' if workflow_mode == 'mock' else '🟢 REAL (Production)'}
       """
       await cl.Message(content=mode_banner, author="system").send()
   ```

**Tests**:
- [ ] Switch between modes via environment variable
- [ ] Verify mode indicator displays correctly
- [ ] Test config validation (missing required vars)

**Day 3-4: Real Workflow Integration**

**Tasks**:
1. Create `src/bhagavad_gita_chatbot/ui/real_workflow.py`
   ```python
   from bhagavad_gita_chatbot.graph import create_workflow
   import chainlit as cl

   async def run_real_workflow(query: str) -> dict:
       """Execute real LangGraph workflow."""

       # Get session info
       session_id = cl.user_session.get("session_id")

       # Prepare input state
       input_state = {
           "query": query,
           "session_id": session_id,
           "language": "en",
           "conversation_history": []  # Empty for now, Phase 2 adds this
       }

       # Create workflow
       workflow = create_workflow()

       # Execute workflow (no streaming yet, just basic integration)
       config = {"configurable": {"thread_id": session_id}}
       final_state = await workflow.ainvoke(input_state, config)

       return final_state
   ```

2. Test with existing `graph.py` workflow
3. Verify all agents execute correctly
4. Handle basic errors (LLM API failures)

**Tests**:
- [ ] Query executes through real Classifier agent
- [ ] Retrieval agent connects to vector DB
- [ ] Synthesis agent generates response with real LLM
- [ ] Validator agent completes successfully
- [ ] Final response displays in Chainlit

**Day 5: Agent Streaming**

**Tasks**:
1. Implement `ChainlitStreamAdapter`
   ```python
   class ChainlitStreamAdapter:
       def __init__(self):
           self.steps = {}

       async def stream_workflow(self, workflow, input_state, config):
           # Pre-create steps
           step_names = ["Classifier", "Router", "Retrieval", "Synthesis", "Validator"]
           for name in step_names:
               step = cl.Step(name=name, type="tool")
               await step.send()
               self.steps[name.lower()] = step

           # Stream workflow
           final_state = {}
           async for event in workflow.astream(input_state, config):
               await self.handle_event(event)
               final_state.update(event)

           return final_state

       async def handle_event(self, event):
           node_name = event.get("node_name", "").lower()
           if node_name in self.steps:
               step = self.steps[node_name]
               step.output = json.dumps(event.get("output", {}), indent=2)
               await step.update()
   ```

2. Integrate streaming into `run_real_workflow()`
3. Test with multiple queries

**Tests**:
- [ ] Agent steps display in real-time
- [ ] Step outputs show correct data
- [ ] All steps complete successfully
- [ ] Streaming doesn't block UI

**Deliverables**:
- `config.py` with workflow mode toggle
- `real_workflow.py` with basic integration
- Streaming adapter working
- All tests passing

---

### Phase 2: Conversation Memory (Week 2 - 5 days)

**Goal**: Implement RAG-enhanced conversation history

**Day 1-2: Database Schema & Setup**

**Tasks**:
1. Create Alembic migration
   ```bash
   alembic init alembic
   alembic revision -m "initial_schema"
   ```

2. Define schema in migration file
   ```python
   def upgrade():
       # Create pgvector extension
       op.execute("CREATE EXTENSION IF NOT EXISTS vector")

       # Create conversations table
       op.create_table(...)  # As defined in Challenge 3

       # Create indexes
       op.create_index(...)
   ```

3. Create Docker Compose for PostgreSQL + pgvector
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
   volumes:
     postgres_data:
   ```

4. Create setup script
   ```bash
   #!/bin/bash
   # scripts/setup_database.sh
   docker-compose up -d postgres
   sleep 5
   alembic upgrade head
   python scripts/verify_database.py
   ```

**Tests**:
- [ ] Database starts successfully
- [ ] pgvector extension installed
- [ ] Tables created with correct schema
- [ ] Can insert and query test data

**Day 3: Conversation Memory Implementation**

**Tasks**:
1. Create `src/bhagavad_gita_chatbot/ui/conversation_memory.py`
   ```python
   from sentence_transformers import SentenceTransformer
   import asyncpg

   class ConversationMemory:
       def __init__(self):
           self.model = SentenceTransformer('all-MiniLM-L6-v2')
           self.db_pool = None

       async def initialize(self):
           self.db_pool = await asyncpg.create_pool(
               dsn=os.getenv("DATABASE_URL"),
               min_size=5,
               max_size=20
           )

       async def search_history(self, query: str, session_id: str, top_k: int = 3):
           # Hybrid search implementation
           ...

       async def add_turn(self, session_id: str, query: str, response: str, state: dict):
           # Generate embedding
           combined_text = f"Query: {query}\nResponse: {response}"
           embedding = self.model.encode(combined_text).tolist()

           # Insert into database
           async with self.db_pool.acquire() as conn:
               await conn.execute(
                   """
                   INSERT INTO conversation_turns
                   (session_id, turn_number, timestamp, user_query, bot_response, state, embedding)
                   VALUES ($1, $2, $3, $4, $5, $6, $7)
                   """,
                   session_id, turn_number, datetime.now(), query, response,
                   json.dumps(state), embedding
               )
   ```

2. Implement hybrid search (keyword + semantic)
3. Add embedding caching

**Tests**:
- [ ] Embeddings generated correctly
- [ ] Turns saved to database with embeddings
- [ ] Search returns relevant results
- [ ] Hybrid search faster than pure semantic

**Day 4: Multi-Turn Context Integration**

**Tasks**:
1. Modify `run_real_workflow()` to load conversation context
   ```python
   async def run_real_workflow(query: str) -> dict:
       session_id = cl.user_session.get("session_id")

       # Load conversation context
       conv_memory = ConversationMemory()
       context = await conv_memory.search_history(query, session_id, top_k=3)

       # Prepare state with context
       input_state = {
           "query": query,
           "session_id": session_id,
           "conversation_history": context,
           "language": "en"
       }

       # Execute workflow
       workflow = create_workflow()
       config = {"configurable": {"thread_id": session_id}}
       final_state = await workflow.ainvoke(input_state, config)

       # Save turn
       await conv_memory.add_turn(
           session_id,
           query,
           final_state["final_response"],
           final_state
       )

       return final_state
   ```

2. Test with follow-up questions
3. Verify context improves responses

**Tests**:
- [ ] Follow-up questions use conversation context
- [ ] Context improves LLM response quality
- [ ] Search latency <500ms
- [ ] Total query latency <10s

**Day 5: Session Management**

**Tasks**:
1. Implement session initialization
   ```python
   @cl.on_chat_start
   async def on_chat_start():
       session_id = str(uuid.uuid4())
       cl.user_session.set("session_id", session_id)

       # Create session in database
       state_manager = StateManager()
       await state_manager.create_session(
           session_id=session_id,
           workflow_mode=get_workflow_mode()
       )

       # Display session info
       await cl.Message(
           content=f"Session started: `{session_id}`\n\nYou can resume this session later.",
           author="system"
       ).send()
   ```

2. Implement session cleanup
   ```python
   @cl.on_chat_end
   async def on_chat_end():
       session_id = cl.user_session.get("session_id")

       # Update last_active_at
       state_manager = StateManager()
       await state_manager.close_session(session_id)

       # Log stats
       message_count = cl.user_session.get("message_count", 0)
       logger.info(f"Session {session_id} ended. Messages: {message_count}")
   ```

3. Add session timeout handling

**Tests**:
- [ ] Session created on chat start
- [ ] Session data persists across queries
- [ ] Session cleanup on chat end
- [ ] Timeout closes inactive sessions

**Deliverables**:
- Database schema with migrations
- ConversationMemory implementation
- Multi-turn context working
- Session management complete
- All tests passing

---

### Phase 3: Metrics Integration (Week 3 - 3 days)

**Goal**: Integrate Task 2.3 metrics with real workflow

**Day 1: Metrics Collection from Real Agents**

**Tasks**:
1. Extract real metrics from LangGraph events
   ```python
   async def stream_workflow_with_metrics(workflow, input_state, config):
       metrics = {
           "timing": {},
           "tokens": {},
           "cache": {},
           "confidence": {}
       }

       start_time = time.time()

       async for event in workflow.astream(input_state, config):
           node_name = event.get("node_name")
           output = event.get("output", {})

           # Extract timing
           metrics["timing"][node_name] = output.get("execution_time", 0)

           # Extract tokens
           if "token_usage" in output:
               metrics["tokens"][node_name] = output["token_usage"]

           # Extract confidence
           if "confidence" in output:
               metrics["confidence"][node_name] = output["confidence"]

           # Stream to UI
           await stream_adapter.handle_event(event)

       metrics["total_time"] = time.time() - start_time

       return metrics
   ```

2. Modify agents to return metrics in output
3. Test metrics extraction

**Tests**:
- [ ] Timing metrics accurate
- [ ] Token usage tracked correctly
- [ ] Confidence scores extracted
- [ ] Cache status available

**Day 2: Task 2.3 Features Integration**

**Tasks**:
1. Integrate performance alerts
   ```python
   from bhagavad_gita_chatbot.ui.workflow import check_performance_alert

   # After workflow execution
   alert = check_performance_alert(final_state, threshold=10.0)
   if alert["is_slow"]:
       await cl.Message(
           content=f"⚠️ **Performance Alert**\n{alert['message']}\n"
                   f"**Slowest Agent**: {alert['slowest_agent']} ({alert['slowest_time']:.2f}s)",
           author="system"
       ).send()
   ```

2. Integrate source counts, similarity scores, dashboard
3. Verify metrics export works

**Tests**:
- [ ] Performance alerts trigger correctly
- [ ] Source attribution displays
- [ ] Similarity scores show real data
- [ ] Dashboard updates with real metrics
- [ ] Export includes real workflow data

**Day 3: Dashboard Polish**

**Tasks**:
1. Update dashboard to distinguish mock vs real
2. Add database connection status
3. Improve formatting for real metrics

**Deliverables**:
- Real metrics integrated
- All Task 2.3 features working
- Dashboard polished

---

### Phase 4: Polish & Testing (Week 4 - 4 days)

**Goal**: Production-ready integration

**Day 1: Error Handling & Retry**

**Tasks**:
1. Implement hierarchical error handling
2. Add retry button to error messages
3. Test all error scenarios
4. Add graceful degradation for database failures

**Tests**:
- [ ] LLM errors show retry button
- [ ] Vector DB errors display helpful message
- [ ] Database errors fallback to in-memory
- [ ] Retry works correctly

**Day 2: Performance Optimization**

**Tasks**:
1. Profile query execution
2. Optimize slow components
3. Add parallel execution where possible
4. Tune database connection pool

**Tests**:
- [ ] 95th percentile query time <10s
- [ ] Conversation search <500ms
- [ ] Database operations <200ms

**Day 3: Documentation**

**Tasks**:
1. Write setup guide
2. Document configuration options
3. Create troubleshooting guide
4. Add architecture diagrams

**Deliverables**:
- `docs/chainlit-langgraph-integration.md`
- `docs/setup-guide.md`
- `docs/troubleshooting.md`

**Day 4: Integration Testing**

**Tasks**:
1. Test all user flows
2. Test error scenarios
3. Test multi-turn conversations
4. Load testing (10 concurrent sessions)

**Final Acceptance**:
- [ ] All 12 acceptance criteria met
- [ ] All tests passing
- [ ] Documentation complete
- [ ] Performance targets achieved

---

## Code Examples & Patterns

### Example 1: Complete Real Workflow Integration

```python
# src/bhagavad_gita_chatbot/ui/real_workflow.py

import asyncio
import time
from typing import Dict, Any
import chainlit as cl
from bhagavad_gita_chatbot.graph import create_workflow
from bhagavad_gita_chatbot.ui.conversation_memory import ConversationMemory
from bhagavad_gita_chatbot.ui.state_manager import StateManager
from bhagavad_gita_chatbot.ui.config import get_workflow_mode

class ChainlitStreamAdapter:
    """Adapts LangGraph streaming to Chainlit steps."""

    def __init__(self):
        self.steps = {}
        self.state = {}
        self.metrics = {
            "timing": {},
            "tokens": {},
            "confidence": {},
            "cache": {}
        }

    async def initialize_steps(self):
        """Pre-create Chainlit steps for known workflow."""
        step_configs = [
            ("classifier", "Query Classifier", "🔍"),
            ("router", "Router", "🔀"),
            ("retrieval", "Retrieval Agent", "📚"),
            ("synthesis", "Synthesis Agent", "✍️"),
            ("validator", "Validator Agent", "✅"),
        ]

        for step_id, name, icon in step_configs:
            step = cl.Step(name=f"{icon} {name}", type="tool")
            step.input = "Waiting to execute..."
            await step.send()
            self.steps[step_id] = step

    async def handle_event(self, event: Dict[str, Any]):
        """Handle LangGraph event and update corresponding step."""
        node_name = event.get("node_name", "").lower()
        output = event.get("output", {})

        if node_name not in self.steps:
            return

        step = self.steps[node_name]

        # Update step output
        formatted_output = self._format_output(node_name, output)
        step.output = formatted_output

        # Extract metrics
        if "execution_time" in output:
            self.metrics["timing"][node_name] = output["execution_time"]

        if "token_usage" in output:
            self.metrics["tokens"][node_name] = output["token_usage"]

        if "confidence" in output:
            self.metrics["confidence"][f"{node_name}_confidence"] = output["confidence"]

        # Update step
        await step.update()

        # Update accumulated state
        self.state.update(output)

    def _format_output(self, node_name: str, output: Dict[str, Any]) -> str:
        """Format output for display in Chainlit step."""
        if node_name == "classifier":
            return f"""
**Query Type**: {output.get('query_type', 'unknown')}
**Confidence**: {output.get('confidence', 0):.0%}
**Reasoning**: {output.get('reasoning', 'N/A')}
"""
        elif node_name == "retrieval":
            verses = output.get('retrieved_verses', [])
            return f"""
**Verses Retrieved**: {len(verses)}
**Top Verse**: {verses[0].get('verse_id', 'N/A') if verses else 'None'}
**Avg Similarity**: {sum(v.get('similarity_score', 0) for v in verses) / len(verses):.0%if verses else 0}
"""
        elif node_name == "synthesis":
            return f"""
**Response Length**: {len(output.get('synthesized_response', ''))} characters
**Citations**: {', '.join(output.get('citations', []))}
"""
        elif node_name == "validator":
            return f"""
**Confidence Score**: {output.get('confidence_score', 0):.0%}
**Validation Status**: {output.get('validation_result', {}).get('status', 'unknown')}
**Hallucinations Detected**: {len(output.get('hallucinated_claims', []))}
"""
        else:
            return f"```json\n{json.dumps(output, indent=2)[:500]}\n```"


async def run_real_workflow(query: str) -> Dict[str, Any]:
    """
    Execute real LangGraph workflow with conversation context.

    Args:
        query: User query string

    Returns:
        Complete workflow state with metrics
    """
    # Initialize components
    session_id = cl.user_session.get("session_id")
    conv_memory = ConversationMemory()
    state_manager = StateManager()
    stream_adapter = ChainlitStreamAdapter()

    # Initialize Chainlit steps
    await stream_adapter.initialize_steps()

    # Show status message
    status_msg = await cl.Message(
        content="🔄 Loading conversation context...",
        author="system"
    ).send()

    try:
        # Load conversation context (with timeout)
        context_start = time.time()
        context = await asyncio.wait_for(
            conv_memory.search_history(query, session_id, top_k=3),
            timeout=1.0  # 1 second timeout
        )
        context_time = time.time() - context_start

        # Update status
        status_msg.content = f"✅ Context loaded ({context_time:.2f}s) - {len(context)} relevant turns found"
        await status_msg.update()

    except asyncio.TimeoutError:
        context = []
        status_msg.content = "⚠️ Context search timed out, continuing without history"
        await status_msg.update()
    except Exception as e:
        context = []
        logger.warning(f"Failed to load conversation context: {e}")
        status_msg.content = "⚠️ Could not load conversation history"
        await status_msg.update()

    # Prepare input state
    input_state = {
        "query": query,
        "session_id": session_id,
        "conversation_history": context,
        "language": "en"
    }

    # Create workflow with checkpointing
    workflow = create_workflow(
        checkpointer=state_manager.checkpointer
    )

    # Execute workflow with streaming
    workflow_start = time.time()
    config = {
        "configurable": {
            "thread_id": session_id,
            "checkpoint_ns": "workflow"
        }
    }

    final_state = {}
    try:
        async for event in workflow.astream(input_state, config):
            await stream_adapter.handle_event(event)
            final_state.update(event)

    except Exception as e:
        logger.error(f"Workflow execution failed: {e}", exc_info=True)
        raise WorkflowError(
            message=f"Failed to execute workflow: {str(e)}",
            recoverable=True,
            context={"session_id": session_id, "query": query}
        )

    workflow_time = time.time() - workflow_start

    # Add metrics to final state
    final_state["_metrics"] = stream_adapter.metrics
    final_state["_metrics"]["timing"]["total"] = workflow_time
    final_state["total_time"] = workflow_time

    # Save conversation turn
    try:
        await conv_memory.add_turn(
            session_id=session_id,
            query=query,
            response=final_state.get("final_response", ""),
            state=final_state
        )
    except Exception as e:
        logger.error(f"Failed to save conversation turn: {e}")
        # Don't fail the request if save fails

    return final_state
```

### Example 2: Hybrid Conversation Search

```python
# src/bhagavad_gita_chatbot/ui/conversation_memory.py

import hashlib
import asyncpg
from sentence_transformers import SentenceTransformer
import numpy as np

class ConversationMemory:
    """RAG-enhanced conversation history with hybrid search."""

    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.db_pool = None
        self.embedding_cache = {}
        self.max_cache_size = 10000

    async def initialize(self):
        """Initialize database connection pool."""
        self.db_pool = await asyncpg.create_pool(
            dsn=os.getenv("DATABASE_URL"),
            min_size=5,
            max_size=20,
            command_timeout=10
        )

    async def search_history(
        self,
        query: str,
        session_id: str,
        top_k: int = 3
    ) -> list[dict]:
        """
        Hybrid search: Fast keyword filter + semantic re-ranking.

        Args:
            query: Current query
            session_id: Session identifier
            top_k: Number of relevant turns to return

        Returns:
            List of relevant conversation turns
        """
        # Heuristic: Skip search for standalone queries
        if not self._is_follow_up_query(query):
            return []

        # Step 1: Extract keywords from query
        keywords = self._extract_keywords(query)
        if not keywords:
            return []

        # Step 2: Fast keyword-based filtering (PostgreSQL full-text search)
        async with self.db_pool.acquire() as conn:
            candidate_turns = await conn.fetch(
                """
                SELECT
                    turn_id,
                    turn_number,
                    user_query,
                    bot_response,
                    query_type,
                    timestamp,
                    embedding
                FROM conversation_turns
                WHERE session_id = $1
                  AND (
                    to_tsvector('english', user_query) @@ to_tsquery('english', $2)
                    OR to_tsvector('english', bot_response) @@ to_tsquery('english', $2)
                  )
                ORDER BY turn_number DESC
                LIMIT 20
                """,
                session_id,
                " | ".join(keywords)  # OR query
            )

        if not candidate_turns:
            return []

        # Step 3: Generate query embedding (with caching)
        query_embedding = await self._get_embedding(query)

        # Step 4: Semantic re-ranking
        scored_turns = []
        for turn in candidate_turns:
            turn_embedding = np.array(turn["embedding"])
            similarity = self._cosine_similarity(query_embedding, turn_embedding)

            # Relevance threshold
            if similarity > 0.7:
                scored_turns.append({
                    "turn_number": turn["turn_number"],
                    "query": turn["user_query"],
                    "response": turn["bot_response"][:500],  # Truncate long responses
                    "query_type": turn["query_type"],
                    "timestamp": turn["timestamp"].isoformat(),
                    "relevance": float(similarity)
                })

        # Sort by relevance and return top-k
        scored_turns.sort(key=lambda x: x["relevance"], reverse=True)
        return scored_turns[:top_k]

    def _is_follow_up_query(self, query: str) -> bool:
        """Heuristic to determine if query is a follow-up."""
        follow_up_indicators = [
            "tell me more", "what about", "that verse", "you mentioned",
            "earlier", "previous", "that chapter", "more details",
            "what did you say", "can you explain", "more about",
            "the one", "that one", "same", "also", "too"
        ]
        query_lower = query.lower()
        return any(indicator in query_lower for indicator in follow_up_indicators)

    def _extract_keywords(self, query: str) -> list[str]:
        """Extract key terms from query for keyword search."""
        # Simple keyword extraction (could use NLP library like spaCy)
        stop_words = {
            "the", "a", "an", "is", "are", "was", "were", "be", "been",
            "what", "how", "why", "when", "where", "who", "which",
            "tell", "me", "you", "about", "more", "please"
        }

        # Tokenize and filter
        words = query.lower().split()
        keywords = [w.strip(".,!?;:") for w in words if w not in stop_words and len(w) > 2]

        return keywords[:10]  # Limit to 10 keywords

    async def _get_embedding(self, text: str) -> np.ndarray:
        """Get embedding with caching."""
        # Create cache key
        cache_key = hashlib.md5(text.encode()).hexdigest()

        if cache_key in self.embedding_cache:
            return self.embedding_cache[cache_key]

        # Generate embedding
        embedding = self.model.encode(text, convert_to_numpy=True)

        # Cache it (with size limit)
        if len(self.embedding_cache) < self.max_cache_size:
            self.embedding_cache[cache_key] = embedding

        return embedding

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

    async def add_turn(
        self,
        session_id: str,
        query: str,
        response: str,
        state: dict
    ) -> None:
        """Add conversation turn with embedding."""
        # Generate embedding
        combined_text = f"Query: {query}\nResponse: {response}"
        embedding = await self._get_embedding(combined_text)

        # Get turn number
        async with self.db_pool.acquire() as conn:
            # Get max turn number
            max_turn = await conn.fetchval(
                "SELECT MAX(turn_number) FROM conversation_turns WHERE session_id = $1",
                session_id
            )
            turn_number = (max_turn or 0) + 1

            # Insert turn
            await conn.execute(
                """
                INSERT INTO conversation_turns
                (session_id, turn_number, timestamp, user_query, bot_response,
                 query_type, state, embedding)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                """,
                session_id,
                turn_number,
                datetime.now(),
                query,
                response,
                state.get("query_type"),
                json.dumps(state),
                embedding.tolist()
            )

            # Update session last_active_at
            await conn.execute(
                """
                UPDATE conversations
                SET last_active_at = $1, message_count = message_count + 1
                WHERE session_id = $2
                """,
                datetime.now(),
                session_id
            )
```

---

## Testing Strategy

### Unit Tests

**test_conversation_memory.py**:
```python
import pytest
from bhagavad_gita_chatbot.ui.conversation_memory import ConversationMemory

@pytest.mark.asyncio
async def test_should_search_history_with_relevant_results(db_session):
    """Test semantic search returns relevant conversation turns."""
    memory = ConversationMemory()
    await memory.initialize()

    # Add sample conversation
    await memory.add_turn(
        session_id="test-session",
        query="What is karma yoga?",
        response="Karma yoga is the path of selfless action...",
        state={}
    )
    await memory.add_turn(
        session_id="test-session",
        query="How do I practice it?",
        response="To practice karma yoga, perform your duties...",
        state={}
    )

    # Search with follow-up query
    results = await memory.search_history(
        query="Tell me more about practicing that path",
        session_id="test-session",
        top_k=2
    )

    assert len(results) > 0
    assert results[0]["relevance"] > 0.7
    assert "karma yoga" in results[0]["query"].lower()


@pytest.mark.asyncio
async def test_should_skip_search_for_standalone_queries(db_session):
    """Test that standalone queries don't trigger semantic search."""
    memory = ConversationMemory()
    await memory.initialize()

    # Standalone query
    results = await memory.search_history(
        query="What does the Gita say about dharma?",
        session_id="test-session",
        top_k=3
    )

    assert len(results) == 0  # No search performed


@pytest.mark.asyncio
async def test_should_cache_embeddings(db_session):
    """Test that embeddings are cached to reduce API calls."""
    memory = ConversationMemory()

    # First call - generates embedding
    embedding1 = await memory._get_embedding("test query")

    # Second call - should use cache
    embedding2 = await memory._get_embedding("test query")

    assert (embedding1 == embedding2).all()
    assert len(memory.embedding_cache) > 0
```

### Integration Tests

**test_real_workflow_integration.py**:
```python
@pytest.mark.integration
@pytest.mark.asyncio
async def test_should_execute_real_workflow_end_to_end():
    """Test complete real workflow execution."""
    # Setup
    session_id = str(uuid.uuid4())
    query = "What is karma yoga?"

    # Execute
    state = await run_real_workflow(query)

    # Assertions
    assert state["query"] == query
    assert state["query_type"] in ["verse_lookup", "thematic", "philosophical"]
    assert len(state["retrieved_verses"]) > 0
    assert state["synthesized_response"]
    assert state["confidence_score"] >= 0.7
    assert state["total_time"] < 10.0  # Performance target


@pytest.mark.integration
@pytest.mark.asyncio
async def test_should_use_conversation_context_in_follow_up():
    """Test that follow-up questions use conversation context."""
    session_id = str(uuid.uuid4())

    # First query
    state1 = await run_real_workflow("What is karma yoga?")
    assert "karma yoga" in state1["synthesized_response"].lower()

    # Follow-up query
    state2 = await run_real_workflow("Tell me more about that path")

    # Assertions
    assert state2["conversation_history"]  # Context was loaded
    assert len(state2["conversation_history"]) > 0
    # Response should reference karma yoga (from context)
    assert "karma" in state2["synthesized_response"].lower()
```

### Performance Tests

**test_performance.py**:
```python
@pytest.mark.performance
@pytest.mark.asyncio
async def test_should_meet_latency_targets():
    """Test that workflow meets performance targets."""
    session_id = str(uuid.uuid4())
    queries = [
        ("What is dharma?", "thematic", 5.0),  # Target: <5s
        ("BG 2.47", "verse_lookup", 2.0),  # Target: <2s
        ("How do I deal with fear?", "philosophical", 10.0)  # Target: <10s
    ]

    for query, expected_type, max_time in queries:
        start = time.time()
        state = await run_real_workflow(query)
        elapsed = time.time() - start

        assert state["query_type"] == expected_type
        assert elapsed < max_time, f"Query took {elapsed:.2f}s, expected <{max_time}s"


@pytest.mark.performance
@pytest.mark.asyncio
async def test_conversation_search_latency():
    """Test that conversation search meets <500ms target."""
    memory = ConversationMemory()
    await memory.initialize()

    # Populate with 100 turns
    for i in range(100):
        await memory.add_turn(
            session_id="perf-test",
            query=f"Test query {i}",
            response=f"Test response {i}",
            state={}
        )

    # Search
    start = time.time()
    results = await memory.search_history(
        query="Tell me more about test query 50",
        session_id="perf-test",
        top_k=3
    )
    elapsed = time.time() - start

    assert len(results) > 0
    assert elapsed < 0.5, f"Search took {elapsed:.3f}s, expected <0.5s"
```

---

## Performance Analysis

### Latency Budget Breakdown

For philosophical query (10s target):

| Component | Target | Expected | Buffer |
|-----------|--------|----------|--------|
| Conversation Search | 500ms | 300ms | +200ms |
| Classifier (LLM) | 1000ms | 800ms | +200ms |
| Router | 10ms | 5ms | +5ms |
| Retrieval (Vector DB) | 1000ms | 500ms | +500ms |
| Synthesis (LLM) | 5000ms | 4000ms | +1000ms |
| Validator (LLM) | 1500ms | 1200ms | +300ms |
| Database Save | 200ms | 100ms | +100ms |
| Overhead | 500ms | 300ms | +200ms |
| **Total** | **9.71s** | **7.21s** | **+2.5s buffer** |

### Optimization Opportunities

**High Impact**:
1. **Parallel LLM Calls**: Run Classifier + Vector DB search in parallel (save ~500ms)
2. **Streaming Synthesis**: Start displaying response before complete (perceived latency ↓)
3. **Connection Pooling**: Reuse database connections (save ~50ms per query)

**Medium Impact**:
4. **Embedding Caching**: Cache query embeddings (save ~100ms on repeated queries)
5. **Local Embedding Model**: Use Sentence Transformers instead of OpenAI (save ~200ms)
6. **Index Optimization**: Tune pgvector index (IVFFlat → HNSW, save ~100ms at scale)

**Low Impact**:
7. **Response Caching**: Cache exact match queries (rare for philosophical questions)
8. **Query Batching**: Batch multiple DB operations (complex, minimal gain)

### Scalability Analysis

**Current Architecture Limits**:
- **Concurrent Users**: ~50 (limited by database connection pool)
- **Conversation History Size**: ~100K turns per session before performance degrades
- **Database Size**: ~10GB (100K sessions × 100 turns × 1KB per turn)

**Scaling Strategy**:
1. **Short-term** (<100 users): Current architecture sufficient
2. **Medium-term** (100-1000 users): Add read replicas for database
3. **Long-term** (>1000 users): Horizontal scaling with session affinity

---

## Migration Path

### Rollout Strategy

**Phase 1: Internal Testing (Week 1)**
- Deploy with `WORKFLOW_MODE=real` to internal team
- Collect feedback and metrics
- Fix critical bugs

**Phase 2: Beta Testing (Week 2-3)**
- Invite limited users to test real workflow
- Monitor performance and errors
- Compare quality vs mock workflow

**Phase 3: Gradual Rollout (Week 4+)**
- 10% traffic to real workflow
- Monitor metrics (latency, error rate, quality)
- Increase to 50%, then 100%

### Rollback Plan

If critical issues discovered:
1. Set `WORKFLOW_MODE=mock` (instant rollback)
2. Investigate root cause
3. Fix in development
4. Re-test before re-deploying

### Data Migration

**Conversation History**:
- No migration needed (fresh start)
- Old mock workflow data stays in session storage
- Real workflow creates new database records

**Metrics**:
- Export mock workflow metrics to JSON
- Keep for comparison with real workflow
- Archive after integration complete

---

## Summary & Next Steps

### Critical Success Factors

1. **LangGraph Streaming POC** - Must validate feasibility BEFORE full implementation
2. **Performance Budget** - Stay within 10s latency target
3. **Error Handling** - Graceful degradation on all failure modes
4. **Conversation Search Quality** - Relevance >80% on follow-up questions

### Immediate Next Steps

1. **Create Phase 0 POC** (This week)
   - Build minimal LangGraph + Chainlit integration
   - Test streaming event mapping
   - Validate performance assumptions

2. **Setup Development Environment**
   - Docker Compose for PostgreSQL + pgvector
   - Install required dependencies
   - Run Alembic migrations

3. **Review PRD with Team**
   - Validate technical approach
   - Adjust timeline if needed
   - Assign implementation owners

### Open Questions for Decision

1. **PostgreSQL confirmed?** (vs Redis) - Recommendation: Yes
2. **Embedding model?** - Recommendation: Same as verse embeddings
3. **Session resumption?** - Recommendation: Manual (session ID) for v1
4. **Error handling priority?** - Recommendation: LLM errors > DB errors > Vector DB errors

---

**Document Status**: Ready for Implementation
**Next Review**: After Phase 0 POC completion
**Owner**: [To be assigned]
**Estimated Timeline**: 4 weeks (20 working days)
