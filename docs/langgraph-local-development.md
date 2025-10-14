# LangGraph Local Development Guide

**Version**: 1.0.0
**Last Updated**: 2025-10-12
**Status**: Production Ready

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Architecture Overview](#architecture-overview)
3. [Available Endpoints](#available-endpoints)
4. [Studio UI Features](#studio-ui-features)
5. [Development Workflow](#development-workflow)
6. [Testing](#testing)
7. [Debugging](#debugging)
8. [Production Deployment](#production-deployment)
9. [Troubleshooting](#troubleshooting)

---

## Quick Start

### 1. Start Local Server

```bash
# From project root
uv run langgraph dev --port 2024
```

**You should see**:
```
✅ 3 graphs loaded
🚀 Server running on http://localhost:2024
🎨 Studio UI: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
📚 API Docs: http://127.0.0.1:2024/docs
```

### 2. Access Studio UI

**Option 1**: Direct Browser Access
```
http://localhost:2024/studio
```

**Option 2**: Via LangSmith Dashboard
1. Navigate to https://smith.langchain.com
2. Click **Studio** tab
3. Connect to local server: `http://localhost:2024`

### 3. Send Test Query

```bash
# Quick test
uv run python scripts/send_query.py "What is dharma?"

# Comprehensive test suite
uv run python scripts/test_local_server.py
```

---

## Architecture Overview

### LangGraph StateGraph

The chatbot uses a **StateGraph** with the following nodes:

```
START → classify_query → retrieve_verses → synthesize_response → END
```

#### Nodes

1. **classify_query** (`classify_query_node`)
   - Uses `QueryClassifier` agent
   - Determines query type (verse_lookup, thematic, philosophical)
   - Returns confidence score and reasoning
   - **Traced to LangSmith** ✅

2. **retrieve_verses** (`retrieve_verses_node`)
   - Retrieves relevant verses from vector database
   - Currently placeholder (Phase 3 implementation)
   - Will use `RetrievalAgent` with ChromaDB

3. **synthesize_response** (`synthesize_response_node`)
   - Combines retrieved verses into coherent response
   - Currently returns classification results
   - Will use `SynthesisAgent` with LLM

#### State Schema

See `src/bhagavad_gita_chatbot/agents/state.py`:

```python
class ChatbotState(TypedDict):
    messages: list[BaseMessage]          # Conversation history
    query: str                           # Current user query
    query_type: str                      # verse_lookup | thematic | philosophical
    classification_confidence: float     # 0.0 - 1.0
    classification_reasoning: str        # Why this classification
    retrieved_verses: list[dict]         # Retrieved verse data
    response_text: str                   # Final response
    citations: list[str]                 # Verse citations
    # ... additional fields
```

---

## Available Endpoints

### Health Check
```bash
GET /health

curl http://localhost:2024/health
```

**Response**:
```json
{
  "status": "ok"
}
```

### List Graphs
```bash
GET /graphs

curl http://localhost:2024/graphs
```

**Response**:
```json
{
  "bhagavad_gita_chatbot": {
    "graph_id": "bhagavad_gita_chatbot",
    "assistant_id": "bhagavad_gita_chatbot"
  }
}
```

### API Documentation
```bash
GET /docs

# Open in browser
open http://localhost:2024/docs
```

Provides interactive **Swagger UI** with all endpoints.

### Run Graph (Streaming)
```bash
POST /runs/stream
```

**Example**:
```bash
curl -X POST http://localhost:2024/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "bhagavad_gita_chatbot",
    "input": {
      "messages": [
        {"role": "user", "content": "What is karma yoga?"}
      ]
    }
  }'
```

### Create Thread
```bash
POST /threads

curl -X POST http://localhost:2024/threads
```

**Response**:
```json
{
  "thread_id": "01234567-89ab-cdef-0123-456789abcdef",
  "created_at": "2025-10-12T00:00:00Z"
}
```

### Get Thread State
```bash
GET /threads/{thread_id}/state

curl http://localhost:2024/threads/{thread_id}/state
```

---

## Studio UI Features

### Graph Visualization

- **Interactive Diagram**: See nodes, edges, conditional routing
- **State Flow**: Visualize how state changes through nodes
- **Zoom & Pan**: Navigate complex graphs

### Interactive Testing

1. **Send Query**: Type query directly in Studio UI
2. **Real-Time Updates**: Watch state updates as they happen
3. **Inspect State**: View full state at each node
4. **View Traces**: Click "View in LangSmith" for detailed trace

### Debugging Tools

- **Breakpoints**: Pause execution at specific nodes (coming soon)
- **State Inspector**: Deep dive into state structure
- **Execution Timeline**: See timing for each node
- **Error Display**: Stack traces for failures

### Tracing Integration

Every run automatically traced to LangSmith:
- **Node-by-node execution**: See each step
- **LLM calls**: Token usage, prompts, responses
- **Latency metrics**: Identify bottlenecks
- **Error tracking**: Debug failures

**Access traces**:
```
https://smith.langchain.com/projects/bhagavad-gita-chatbot
```

---

## Development Workflow

### 1. Make Code Changes

Edit files in `src/bhagavad_gita_chatbot/agents/`:
- `classifier.py` - QueryClassifier agent
- `graph.py` - StateGraph definition
- `state.py` - State schema

### 2. Server Auto-Reloads

`langgraph dev` watches for file changes and reloads automatically.

**You'll see**:
```
🔄 3 changes detected
🔃 Reloading graphs...
✅ Reload complete
```

### 3. Test in Studio

1. Send query via Studio UI
2. Verify changes work correctly
3. Inspect state at each node
4. Check traces in LangSmith

### 4. Run Test Suite

```bash
# All tests
uv run pytest tests/ -v

# Only new LangGraph tests
uv run pytest tests/test_graph.py -v

# Integration tests
uv run pytest -m integration
```

### 5. Commit Changes

```bash
git add .
git commit -m "feat: enhance graph with new agent node"
git push
```

---

## Testing

### Quick Manual Test

```bash
# Test classification
uv run python scripts/send_query.py "What does BG 2.47 say?"

# Expected output:
# ✓ Classification: verse_lookup
# ✓ Confidence: 1.00
# ✓ Reasoning: Query matches verse lookup pattern
```

### Comprehensive Test Suite

```bash
# Run all tests
uv run python scripts/test_local_server.py
```

**Tests include**:
1. Query classification (3 query types)
2. Streaming responses
3. State inspection
4. Thread management

### Integration Testing

```bash
# Start server (terminal 1)
uv run langgraph dev

# Run integration tests (terminal 2)
uv run pytest tests/integration/test_graph_integration.py -v
```

---

## Debugging

### View Server Logs

**Verbose mode**:
```bash
uv run langgraph dev --verbose
```

**Follow logs**:
```bash
tail -f /tmp/langgraph_server.log
```

### Check Graph State

```python
from langgraph_sdk import get_client

client = get_client(url="http://localhost:2024")

# Create thread and run query
thread = await client.threads.create()
await client.runs.stream(
    thread["thread_id"],
    "bhagavad_gita_chatbot",
    input={"messages": [{"role": "user", "content": "test"}]}
)

# Get final state
state = await client.threads.get_state(thread["thread_id"])
print(state)
```

### Inspect Traces

1. Go to https://smith.langchain.com
2. Navigate to project: `bhagavad-gita-chatbot`
3. Click on recent run
4. Explore node-by-node execution
5. View LLM calls, inputs, outputs

### Common Issues

**Issue**: ImportError when loading graph
**Solution**: Install project in editable mode
```bash
uv pip install -e .
```

**Issue**: Port already in use
**Solution**: Kill existing processes
```bash
pkill -f "langgraph dev"
lsof -ti:2024 | xargs kill -9
```

**Issue**: Graph not found
**Solution**: Verify `langgraph.json` configuration
```bash
cat langgraph.json
```

---

## Production Deployment

### Switch to Persistent Storage

Replace `MemorySaver` with `PostgresSaver` in `graph.py`:

```python
from langgraph.checkpoint.postgres import PostgresSaver

# Instead of:
# checkpointer = MemorySaver()

# Use:
checkpointer = PostgresSaver.from_conn_string(
    "postgresql://user:password@localhost:5432/chatbot_db"
)
graph = workflow.compile(checkpointer=checkpointer)
```

### Deploy to LangGraph Cloud

```bash
# Login to LangSmith
langgraph login

# Deploy
langgraph deploy --name bhagavad-gita-chatbot

# You'll get a production URL:
# https://your-deployment.langgraph.app
```

See: https://docs.langchain.com/langgraph-platform/deployment

### Environment Variables for Production

```bash
# Production .env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_prod_key
LANGCHAIN_PROJECT=bhagavad-gita-chatbot-prod

ANTHROPIC_API_KEY=your_prod_anthropic_key

# Database
POSTGRES_URL=postgresql://...

# Redis (for caching)
REDIS_URL=redis://...
```

---

## Troubleshooting

### Server Won't Start

**Check 1**: Is port 2024 available?
```bash
lsof -i:2024
```

**Check 2**: Are dependencies installed?
```bash
uv pip list | grep langgraph
```

**Check 3**: Is project installed?
```bash
uv pip show bhagavad-gita-chatbot
```

### Graphs Not Loading

**Check 1**: Verify langgraph.json
```bash
cat langgraph.json
```

**Check 2**: Test import manually
```bash
uv run python -c "from bhagavad_gita_chatbot.agents.graph import graph; print('✅ Graph loaded')"
```

### Traces Not Appearing in LangSmith

**Check 1**: Verify environment variables
```bash
echo $LANGCHAIN_TRACING_V2
echo $LANGCHAIN_API_KEY
```

**Check 2**: Test LangSmith connection
```bash
uv run python -c "from langsmith import Client; c = Client(); print(f'✅ Connected: {c.api_url}')"
```

**Check 3**: Check project name
```bash
echo $LANGCHAIN_PROJECT
# Should be: bhagavad-gita-chatbot
```

### Performance Issues

**Issue**: Slow classification
**Solution**: Use regex instead of LLM fallback when possible

**Issue**: High latency
**Solution**: Enable response caching
```python
# In graph.py
from langchain.cache import InMemoryCache
llm.cache = InMemoryCache()
```

---

## Additional Resources

### Official Documentation
- [LangGraph Platform Docs](https://docs.langchain.com/langgraph-platform)
- [LangGraph Studio](https://docs.langchain.com/langgraph-platform/studio)
- [LangSmith Tracing](https://docs.langchain.com/langsmith)

### Project Documentation
- [API Reference](./api-reference.md)
- [Developer Guide](./developer-guide.md)
- [Agent Architecture](../analysis/diagrams/agent-architecture.md)

### Support
- GitHub Issues: [Report bugs or request features](https://github.com/anthropics/claude-code/issues)
- LangSmith Community: https://smith.langchain.com/community

---

**Last Updated**: 2025-10-12
**Maintained by**: Bhagavad Gita Chatbot Team
