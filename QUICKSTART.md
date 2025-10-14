# Bhagavad Gita Chatbot - Quick Start Guide

Get the chatbot running locally in **5 minutes**! ⏱️

---

## 🚀 Quick Start (5 Steps)

### 1️⃣ Install Dependencies

```bash
uv sync
```

### 2️⃣ Set Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your API keys:
# - ANTHROPIC_API_KEY (for classification)
# - LANGCHAIN_API_KEY (for tracing)
```

**Required variables**:
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key_here
LANGCHAIN_PROJECT=bhagavad-gita-chatbot
ANTHROPIC_API_KEY=your_anthropic_key_here
```

### 3️⃣ Start LangGraph Server

```bash
uv run langgraph dev --port 2024
```

**You should see**:
```
✅ 3 graphs loaded
🚀 Server running on http://localhost:2024
🎨 Studio UI: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

### 4️⃣ Open Studio UI

**Option A**: Direct browser
```
http://localhost:2024/studio
```

**Option B**: Via LangSmith
1. Navigate to: https://smith.langchain.com
2. Click **Studio** tab
3. Connect to: `http://localhost:2024`

### 5️⃣ Send a Query

**Terminal** (in new window):
```bash
uv run python scripts/send_query.py "What is karma yoga?"
```

**Studio UI**:
- Type query in input box
- Click "Run"
- Watch real-time state updates
- View traces in LangSmith

---

## 📊 View Traces

Every query is automatically traced to LangSmith!

1. Visit: https://smith.langchain.com
2. Navigate to project: `bhagavad-gita-chatbot`
3. Click on your recent run
4. Explore node-by-node execution

---

## ✅ Verify Installation

### Check Server Health
```bash
curl http://localhost:2024/health
```

### List Available Graphs
```bash
curl http://localhost:2024/graphs
```

### Run Test Suite
```bash
uv run python scripts/test_local_server.py
```

---

## 🎓 What's Running?

### Architecture

```
User Query
    ↓
Classify Query Node (QueryClassifier)
    ↓
Retrieve Verses Node (ChromaDB)
    ↓
Synthesize Response Node (LLM)
    ↓
Final Response
```

### Current Features

✅ **Query Classification**
- Verse lookup: "Show me BG 2.47"
- Thematic: "What is karma yoga?"
- Philosophical: "How do I deal with anxiety?"

✅ **LangSmith Tracing**
- Every query traced automatically
- Full observability of agent workflow

✅ **Studio UI**
- Visual graph debugging
- Real-time state inspection
- Interactive testing

🚧 **Coming Soon** (Phase 3)
- Vector database retrieval
- Multi-verse synthesis
- Response validation

---

## 📖 Next Steps

### Learn More

- **[Developer Guide](docs/developer-guide.md)** - TDD workflow, testing
- **[LangGraph Local Development](docs/langgraph-local-development.md)** - Complete guide
- **[API Reference](docs/api-reference.md)** - Module documentation
- **[Agent Architecture](analysis/diagrams/agent-architecture.md)** - Design overview

### Development Workflow

1. Make code changes in `src/bhagavad_gita_chatbot/agents/`
2. Server auto-reloads (hot reload enabled)
3. Test in Studio UI
4. Verify traces in LangSmith
5. Run tests: `uv run pytest`

### Add New Agent

```python
# In graph.py
@traceable(name="new_agent_node", run_type="chain")
def new_agent_node(state: GraphState) -> GraphState:
    # Your agent logic here
    return {"new_field": "value"}

# Add to workflow
workflow.add_node("new_agent", new_agent_node)
workflow.add_edge("classify_query", "new_agent")
```

---

## 🐛 Troubleshooting

### Server won't start?

**Issue**: Port already in use
```bash
pkill -f "langgraph dev"
lsof -ti:2024 | xargs kill -9
```

**Issue**: Import errors
```bash
uv pip install -e .
```

### Traces not appearing?

**Check environment variables**:
```bash
echo $LANGCHAIN_TRACING_V2  # should be "true"
echo $LANGCHAIN_API_KEY      # should be set
```

**Test connection**:
```bash
uv run python -c "from langsmith import Client; print('✅ Connected:', Client().api_url)"
```

### Need Help?

- **Documentation**: [docs/langgraph-local-development.md](docs/langgraph-local-development.md)
- **Troubleshooting Guide**: [LANGSMITH_TROUBLESHOOTING.md](LANGSMITH_TROUBLESHOOTING.md)
- **GitHub Issues**: Report bugs or ask questions

---

## 🎯 Example Queries

Try these queries to test different classification types:

### Verse Lookup
```bash
uv run python scripts/send_query.py "Show me chapter 2 verse 47"
uv run python scripts/send_query.py "What does BG 3.19 say?"
```

### Thematic
```bash
uv run python scripts/send_query.py "What is karma yoga?"
uv run python scripts/send_query.py "Explain the concept of dharma"
```

### Philosophical
```bash
uv run python scripts/send_query.py "How should I deal with anxiety?"
uv run python scripts/send_query.py "What should I do when confused?"
```

---

## 🚀 Ready to Deploy?

See **[Production Deployment](docs/langgraph-local-development.md#production-deployment)** for:
- Persistent storage (PostgreSQL)
- Cloud deployment (`langgraph deploy`)
- Production configuration

---

**🎉 You're all set! Start chatting with the Bhagavad Gita!**

For detailed information, see:
- [LangGraph Local Development Guide](docs/langgraph-local-development.md)
- [Developer Guide](docs/developer-guide.md)
- [API Reference](docs/api-reference.md)
