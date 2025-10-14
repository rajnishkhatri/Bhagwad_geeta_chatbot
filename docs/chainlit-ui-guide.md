# Chainlit UI Guide - Bhagavad Gita Chatbot

Comprehensive guide for using and understanding the Chainlit-based user interface for the Bhagavad Gita Chatbot.

**Last Updated**: 2025-10-14

---

## Table of Contents

- [Overview](#overview)
- [Getting Started](#getting-started)
- [Workflow Modes](#workflow-modes)
- [UI Features](#ui-features)
- [Performance Dashboard](#performance-dashboard)
- [Configuration](#configuration)
- [Development](#development)
- [Troubleshooting](#troubleshooting)

---

## Overview

The Chainlit UI provides a development testing interface for visualizing and debugging the LangGraph multi-agent workflow. It features:

- **Real-time Agent Visualization**: See each agent's execution with live status updates
- **Performance Metrics**: Track response times, token usage, and cache hits
- **Session Analytics**: Aggregate statistics across multiple queries
- **Mock & Real Modes**: Test with simulated data or actual LangGraph agents
- **Confidence Scoring**: Visual confidence indicators for classifications

**Important**: This UI is designed for development and testing, not production deployment.

---

## Getting Started

### Prerequisites

- Python 3.11+
- uv package manager
- API keys (for real workflow mode):
  - `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`
  - `LANGCHAIN_API_KEY` (optional, for LangSmith tracing)

### Installation

```bash
# Install dependencies
uv sync

# Activate virtual environment
source .venv/bin/activate

# Copy environment configuration
cp env.example .env

# Edit .env with your settings
# Set WORKFLOW_MODE=mock or WORKFLOW_MODE=real
```

### Running the UI

```bash
# Start Chainlit server
chainlit run src/bhagavad_gita_chatbot/ui/app.py -w

# Or use uv
uv run chainlit run src/bhagavad_gita_chatbot/ui/app.py -w
```

The UI will open automatically at `http://localhost:8000`.

**Note**: The `-w` flag enables auto-reload during development.

---

## Workflow Modes

### Mock Mode (Default)

**Purpose**: UI testing and development without API costs

**Features**:
- Simulated agent responses with realistic data
- Deterministic behavior for testing
- No API keys required
- Fast execution (<1 second)

**Configuration**:
```bash
# In .env
WORKFLOW_MODE=mock
```

**Use Cases**:
- UI component testing
- Performance dashboard validation
- Training and demonstrations
- Development without internet

### Real Mode

**Purpose**: Production testing with actual LangGraph agents

**Features**:
- Real LangGraph multi-agent workflow
- Actual API calls to LLM providers
- LangSmith tracing integration
- Accurate performance metrics

**Configuration**:
```bash
# In .env
WORKFLOW_MODE=real
ANTHROPIC_API_KEY=your_key_here
LANGCHAIN_TRACING_V2=true  # Optional
LANGCHAIN_API_KEY=your_langsmith_key  # Optional
```

**Use Cases**:
- End-to-end integration testing
- Performance benchmarking
- Quality assurance
- Production readiness validation

---

## UI Features

### 1. Agent Execution Visualization

Each agent's execution is displayed as a collapsible step with:

- **Agent Name**: Clear identification (Classifier, Retrieval, Synthesis, Validator)
- **Status Indicator**: ⏳ Running, ✅ Complete, ❌ Error
- **Execution Time**: Real-time duration tracking
- **Output Data**: Structured JSON output for inspection

**Example**:
```
🔍 Classifier Agent
├── Status: ✅ Complete (0.8s)
├── Query Type: verse_lookup
├── Confidence: 0.95
└── Reasoning: "Query matches verse lookup pattern: chapter\s+\d+.*verse\s+\d+"
```

### 2. Confidence Score Visualization

Classification confidence is displayed visually:

- **High (>0.8)**: `🟢 Confidence: 0.95 (HIGH)`
- **Medium (0.6-0.8)**: `🟡 Confidence: 0.72 (MEDIUM)`
- **Low (<0.6)**: `🔴 Confidence: 0.45 (LOW)`

This helps identify queries that may need manual review.

### 3. Performance Metrics

Real-time performance tracking for each query:

**Per-Query Metrics**:
- **Total Execution Time**: End-to-end latency
- **Agent Breakdown**: Time spent in each agent
- **Token Usage**: Total tokens consumed (real mode)
- **Cache Performance**: Cache hit rate (mock mode simulated)

**Session Metrics** (displayed at end of session):
- **Average Response Time**: Mean across all queries
- **Total Tokens Used**: Aggregate token consumption
- **Cache Hit Rate**: Percentage of cached responses
- **Query Count**: Total queries in session

### 4. Performance Dashboard

**Trigger**: Displayed when:
- Session ends (user disconnects)
- Query exceeds 10-second threshold (slow query alert)

**Dashboard Components**:

#### Query Performance Summary
```
📊 Query Performance
├── Total Time: 12.5s ⚠️ (exceeded 10s threshold)
├── Classifier: 0.8s
├── Retrieval: 9.2s ⚠️ (bottleneck identified)
├── Synthesis: 1.8s
└── Validator: 0.7s
```

#### Source Analysis
```
📚 Source Analysis
├── Unique Verses Retrieved: 5
├── Total Chunks: 12
├── Average Similarity Score: 0.87 (HIGH)
└── Top Source: Chapter 2 (3 verses)
```

#### Session Analytics
```
📈 Session Analytics
├── Total Queries: 15
├── Average Response Time: 5.2s
├── Total Tokens: 12,450
├── Cache Hit Rate: 33.3% (5/15)
└── Session Duration: 8m 32s
```

### 5. Source Attribution

Retrieved verses are displayed with full attribution:

```
📖 Retrieved Verses:
├── BG 2.47 (Score: 0.92)
│   └── "You have a right to perform your prescribed duties..."
├── BG 3.19 (Score: 0.88)
│   └── "Therefore, without attachment, always perform..."
└── BG 18.46 (Score: 0.85)
    └── "By performing one's duty, a person worships..."
```

---

## Performance Dashboard

### Metrics Explained

#### 1. Response Time Analysis

**Total Time**: End-to-end latency from query submission to final response

**Agent Breakdown**:
- **Classifier**: Time to classify query type
- **Retrieval**: Time to search and retrieve relevant verses
- **Synthesis**: Time to generate coherent response
- **Validator**: Time to validate response accuracy

**Performance Targets** (from PRD):
- Classifier: <2s
- Retrieval: <5s
- Synthesis: <3s
- Validator: <2s
- **Total**: <10s

**Bottleneck Detection**:
- Slowest agent is automatically identified
- Alert displayed if any component exceeds threshold

#### 2. Source Quality Metrics

**Unique Verses**: Number of distinct verses retrieved
- Target: 3-5 verses for comprehensive answers

**Total Chunks**: Number of text chunks retrieved
- Includes verses + commentaries
- Target: <15 chunks to avoid context overload

**Average Similarity Score**: Mean cosine similarity across retrieved sources
- High (>0.8): Excellent relevance
- Medium (0.6-0.8): Good relevance
- Low (<0.6): May need query refinement

**Top Source**: Chapter with most retrieved verses
- Helps understand query focus

#### 3. Session Analytics

**Total Queries**: Number of queries in session
- Tracks user engagement

**Average Response Time**: Mean latency across all queries
- Target: <10s per query

**Total Tokens**: Aggregate token usage
- Helps estimate API costs
- Only available in real mode

**Cache Hit Rate**: Percentage of cached responses
- Target: >30% for repeated queries
- Improves performance and reduces costs

**Session Duration**: Total time user was connected
- Helps understand usage patterns

---

## Configuration

### Environment Variables

**Workflow Configuration**:
```bash
# Workflow mode: "mock" or "real"
WORKFLOW_MODE=mock
```

**LLM Configuration** (Real mode):
```bash
# LLM provider: "anthropic" or "openai"
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_key
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# Or OpenAI
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-4
```

**LangSmith Configuration** (Optional):
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_PROJECT=bhagavad-gita-chatbot
```

**Embedding Configuration**:
```bash
EMBEDDING_PROVIDER=sentence-transformers
EMBEDDING_MODEL=multilingual-e5-large
EMBEDDING_DIMENSION=768
```

**Vector Database Configuration**:
```bash
VECTOR_DB_PROVIDER=chroma
VECTOR_DB_PATH=./data/chroma_db
VECTOR_DB_COLLECTION=bhagavad_gita
```

### Chainlit Settings

**File**: `.chainlit/config.toml`

```toml
[project]
enable_telemetry = false

[UI]
name = "Bhagavad Gita Chatbot - Dev Testing"
default_collapse_content = true
```

---

## Development

### Running in Development Mode

```bash
# Enable auto-reload
chainlit run src/bhagavad_gita_chatbot/ui/app.py -w

# Enable debug logging
LOG_LEVEL=DEBUG chainlit run src/bhagavad_gita_chatbot/ui/app.py -w
```

### Testing UI Components

#### Test Mock Workflow
```bash
# Set mock mode
export WORKFLOW_MODE=mock

# Run UI
chainlit run src/bhagavad_gita_chatbot/ui/app.py -w

# Test queries:
# 1. "Show me chapter 2 verse 47" (verse lookup)
# 2. "What is karma yoga?" (thematic)
# 3. "How do I deal with anxiety?" (philosophical)
```

#### Test Real Workflow
```bash
# Set real mode
export WORKFLOW_MODE=real
export ANTHROPIC_API_KEY=your_key

# Run UI
chainlit run src/bhagavad_gita_chatbot/ui/app.py -w

# Test with actual queries
```

### Adding New UI Features

#### 1. Add New Agent Visualization

**File**: `src/bhagavad_gita_chatbot/ui/workflow.py`

```python
@cl.step(name="New Agent", type="tool")
async def new_agent_step(state: dict[str, Any]) -> dict[str, Any]:
    """Add new agent with Chainlit step visualization.

    Args:
        state: Current workflow state

    Returns:
        Updated state with new agent results
    """
    current_step = cl.context.current_step
    current_step.output = "Processing..."

    # Your agent logic here
    result = await your_agent_function(state)

    current_step.output = json.dumps(result, indent=2)
    return state
```

#### 2. Add New Metrics

**File**: `src/bhagavad_gita_chatbot/ui/workflow.py`

```python
def calculate_new_metric(state: dict[str, Any]) -> dict[str, Any]:
    """Calculate new performance metric.

    Args:
        state: Workflow state with metrics data

    Returns:
        Dictionary with new metric results

    Raises:
        TypeError: If state is not a dict
        ValueError: If required data is missing
    """
    # Step 1: Type checking
    if not isinstance(state, dict):
        raise TypeError("state must be a dict")

    # Step 2: Extract data with defaults
    metrics = state.get("_metrics", {})

    # Step 3: Calculate metric
    new_value = calculate_your_metric(metrics)

    # Step 4: Return result
    return {
        "metric_name": "New Metric",
        "value": new_value,
        "description": "What this metric means"
    }
```

#### 3. Add Custom Dashboard Component

**File**: `src/bhagavad_gita_chatbot/ui/workflow.py`

```python
def format_new_dashboard_section(data: dict[str, Any]) -> str:
    """Format new dashboard section.

    Args:
        data: Dashboard data to format

    Returns:
        Formatted markdown string
    """
    return f"""
### 🆕 New Dashboard Section
- **Metric 1**: {data.get('metric1', 'N/A')}
- **Metric 2**: {data.get('metric2', 'N/A')}
- **Insight**: {data.get('insight', 'No insight available')}
"""
```

### Testing

Run UI-specific tests:
```bash
# Unit tests for workflow functions
uv run pytest tests/test_chainlit_ui.py -v

# Test defensive coding patterns
uv run pytest tests/test_chainlit_ui.py::test_should_raise_error_for_invalid_state_type -v

# Test performance calculations
uv run pytest tests/test_chainlit_ui.py::test_should_detect_slow_query_when_exceeds_10s -v
```

---

## Troubleshooting

### Common Issues

#### 1. UI Not Loading

**Symptom**: Browser shows "Connection refused" or "Cannot connect"

**Solutions**:
```bash
# Check if Chainlit is running
ps aux | grep chainlit

# Check port availability
lsof -i :8000

# Restart with explicit port
chainlit run src/bhagavad_gita_chatbot/ui/app.py -w --port 8001
```

#### 2. Mock Mode Not Working

**Symptom**: UI shows errors or empty responses in mock mode

**Solutions**:
```bash
# Verify environment variable
echo $WORKFLOW_MODE  # Should output: mock

# Check .env file
cat .env | grep WORKFLOW_MODE

# Restart with explicit mode
WORKFLOW_MODE=mock chainlit run src/bhagavad_gita_chatbot/ui/app.py -w
```

#### 3. Real Mode Authentication Errors

**Symptom**: "Invalid API key" or "Authentication failed"

**Solutions**:
```bash
# Verify API key is set
echo $ANTHROPIC_API_KEY | cut -c1-10

# Check key is loaded in settings
python -c "from bhagavad_gita_chatbot.core import get_settings; print(get_settings().anthropic_api_key[:10])"

# Test API key directly
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-3-5-sonnet-20241022","max_tokens":10,"messages":[{"role":"user","content":"Hi"}]}'
```

#### 4. Performance Dashboard Not Showing

**Symptom**: Dashboard doesn't appear after session end

**Solutions**:
- Ensure session has at least one completed query
- Check browser console for JavaScript errors
- Verify `cl.on_chat_end` handler is registered
- Test with slow query (>10s threshold)

#### 5. Agent Steps Not Expanding

**Symptom**: Agent steps show as collapsed and won't expand

**Solutions**:
- Check Chainlit version: `chainlit --version`
- Verify `@cl.step` decorators are present
- Check browser console for errors
- Clear browser cache and reload

### Debug Logging

Enable detailed logging:
```bash
# Set debug level
export LOG_LEVEL=DEBUG

# Run with verbose output
chainlit run src/bhagavad_gita_chatbot/ui/app.py -w --debug
```

Check logs:
```bash
# View Chainlit logs
tail -f ~/.chainlit/logs/chainlit.log

# View application logs
tail -f logs/app.log
```

### Performance Issues

#### Slow Response Times

**Diagnosis**:
1. Check performance dashboard for bottlenecks
2. Identify slowest agent
3. Review agent-specific logs

**Solutions**:
```bash
# For Retrieval bottleneck:
# - Reduce top_k in search queries
# - Enable embedding cache
# - Optimize chunk size

# For Synthesis bottleneck:
# - Use faster LLM model
# - Reduce context size
# - Enable response streaming

# For Validator bottleneck:
# - Simplify validation rules
# - Cache validation results
```

#### High Token Usage

**Diagnosis**:
```bash
# Check session analytics
# Look for "Total Tokens" in dashboard

# Enable LangSmith tracing
export LANGCHAIN_TRACING_V2=true
# Visit https://smith.langchain.com to analyze token usage
```

**Solutions**:
- Use smaller model (e.g., Claude Haiku instead of Sonnet)
- Reduce retrieval chunk size
- Enable prompt caching
- Optimize context templates

---

## Best Practices

### 1. Development Workflow

**Use Mock Mode First**:
- Develop UI features without API costs
- Test edge cases with deterministic data
- Validate performance calculations

**Switch to Real Mode for Testing**:
- Validate end-to-end integration
- Benchmark actual performance
- Test with production data

### 2. Monitoring

**Enable LangSmith Tracing**:
```bash
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY=your_key
```

**Track Key Metrics**:
- Response time trends
- Token usage over time
- Cache hit rates
- Error rates

### 3. User Experience

**Provide Clear Feedback**:
- Show agent progress with step indicators
- Display confidence scores
- Highlight performance issues

**Optimize for Common Queries**:
- Enable embedding cache
- Use cache warming for frequent queries
- Monitor and optimize slow queries

### 4. Error Handling

**Graceful Degradation**:
- Show friendly error messages
- Provide fallback responses
- Log errors for debugging

**Example**:
```python
try:
    result = await run_real_workflow(query)
except Exception as e:
    logger.error(f"Workflow error: {e}")
    await cl.Message(
        content="⚠️ An error occurred. Please try again or rephrase your query."
    ).send()
```

---

## Architecture

### Component Overview

```
┌─────────────────────────────────────────────┐
│           Chainlit UI (app.py)              │
│  - Session management                       │
│  - Event handlers (@cl.on_message)          │
│  - Settings management                      │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│        Workflow Layer (workflow.py)         │
│  - Mock workflow (simulated agents)         │
│  - Real workflow (LangGraph integration)    │
│  - Performance metrics calculation          │
│  - Dashboard formatting                     │
└──────────────────┬──────────────────────────┘
                   │
        ┌──────────┴──────────┐
        ▼                     ▼
┌──────────────┐    ┌──────────────────┐
│  Mock Mode   │    │   Real Mode      │
│  (Testing)   │    │  (Production)    │
└──────────────┘    └─────┬────────────┘
                          │
                          ▼
                ┌─────────────────────┐
                │  LangGraph Agents   │
                │  - Classifier       │
                │  - Retrieval        │
                │  - Synthesis        │
                │  - Validator        │
                └─────────────────────┘
```

### Data Flow

```
User Query
    │
    ▼
on_message() handler
    │
    ▼
Workflow Selection (Mock/Real)
    │
    ▼
Agent Execution (with @cl.step visualization)
    │
    ├─► Classifier Agent
    ├─► Retrieval Agent
    ├─► Synthesis Agent
    └─► Validator Agent
    │
    ▼
Performance Metrics Calculation
    │
    ▼
Response + Dashboard Display
```

---

## Related Documentation

- [API Reference](./api-reference.md) - Complete API documentation
- [Developer Guide](./developer-guide.md) - Development workflows
- [LangGraph Local Development](./langgraph-local-development.md) - LangGraph setup
- [Architecture Diagrams](../analysis/diagrams/) - System design

---

## Contributing

### Adding New Features

1. **Write tests first** (TDD):
   ```bash
   # Create test in tests/test_chainlit_ui.py
   def test_should_format_new_feature_when_valid_input():
       result = format_new_feature({"key": "value"})
       assert result == expected_output
   ```

2. **Implement feature**:
   - Follow defensive coding pattern (5 steps)
   - Add type hints
   - Write comprehensive docstrings

3. **Update documentation**:
   - Add to this guide
   - Update API reference
   - Add usage examples

### Code Quality

**Before submitting PR**:
```bash
# Run tests
uv run pytest tests/test_chainlit_ui.py -v

# Format code
uv run ruff format .

# Lint
uv run ruff check . --fix

# Type check
mypy src/bhagavad_gita_chatbot/ui/
```

---

**Last Updated**: 2025-10-14
**Version**: 0.2.0
**Maintainers**: Bhagavad Gita Chatbot Team
