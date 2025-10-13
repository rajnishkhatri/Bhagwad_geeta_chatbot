# Bhagavad Gita Chatbot - System Overview

## Complete System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI[CLI Interface<br/>Interactive Chat]
        API[REST API<br/>FastAPI]
        ChainlitUI[Chainlit UI<br/>Development Testing]
    end

    subgraph "API Gateway Layer"
        CLI --> APIEndpoints[API Endpoints]
        API --> APIEndpoints
        ChainlitUI --> MockWorkflow[Mock Workflow<br/>Development Only]

        APIEndpoints --> QueryEndpoint[/query]
        APIEndpoints --> VerseEndpoint[/verse/{chapter}/{verse}]
        APIEndpoints --> EvalEndpoint[/evaluate]
        APIEndpoints --> MetricsEndpoint[/metrics]
    end

    subgraph "LangGraph Orchestration Layer"
        QueryEndpoint --> EntryAgent[Entry Point Agent]
        VerseEndpoint --> EntryAgent

        EntryAgent --> ClassifierAgent[Query Classifier Agent]
        ClassifierAgent --> RouterAgent[Router Agent]

        RouterAgent -->|Verse Lookup| RetrievalBasic[Retrieval Agent<br/>Phase 1]
        RouterAgent -->|Thematic| RetrievalSemantic[Retrieval Agent<br/>Phase 1]
        RouterAgent -->|Philosophical| SynthesisAgent[Synthesis Agent<br/>Phase 3]

        RetrievalBasic --> ResponseFormatter[Response Formatter]
        RetrievalSemantic --> ResponseFormatter
        SynthesisAgent --> ValidatorAgent[Validator Agent<br/>Phase 4]
        ValidatorAgent --> ResponseFormatter
    end

    subgraph "Data & Knowledge Layer"
        ResponseFormatter --> VectorDB[(Vector Database<br/>ChromaDB/Pinecone)]
        RetrievalBasic --> VectorDB
        RetrievalSemantic --> VectorDB
        SynthesisAgent --> VectorDB

        VectorDB --> VerseCollection[Verses Collection<br/>737 documents]
        VectorDB --> CommentaryCollection[Commentaries Collection<br/>~2,500 chunks]
        VectorDB --> QACollection[Q&A Collection<br/>3,500 pairs]
    end

    subgraph "External Services Layer"
        SynthesisAgent --> LLMProvider{LLM Provider}
        ValidatorAgent --> LLMProvider

        LLMProvider -->|Default| Anthropic[Anthropic Claude<br/>claude-3-5-sonnet]
        LLMProvider -->|Alternative| OpenAI[OpenAI GPT-4<br/>gpt-4-turbo]

        ClassifierAgent --> EmbeddingProvider{Embedding Provider}
        EmbeddingProvider -->|Default| OpenAIEmbed[OpenAI<br/>text-embedding-3-large]
        EmbeddingProvider -->|Alternative| STEmbed[Sentence Transformers<br/>Local]
    end

    subgraph "Observability Layer"
        ResponseFormatter --> LangSmith[LangSmith Tracing]
        LangSmith --> Traces[(Trace Store)]
        LangSmith --> EvalRuns[(Evaluation Runs)]
        LangSmith --> Datasets[(Datasets)]

        MetricsEndpoint --> MetricsCollector[Metrics Collector]
        MetricsCollector --> Metrics[(Metrics Store)]
    end

    subgraph "Evaluation Pipeline"
        EvalEndpoint --> EvalOrchestrator[Evaluation Orchestrator]
        EvalOrchestrator --> DatasetLoader[Dataset Loader]
        DatasetLoader --> QACollection

        EvalOrchestrator --> MetricsCalculator[Metrics Calculator]
        MetricsCalculator --> Accuracy[Accuracy Metric]
        MetricsCalculator --> Relevance[Relevance Metric]
        MetricsCalculator --> Faithfulness[Faithfulness Metric]
        MetricsCalculator --> Hallucination[Hallucination Metric]

        Accuracy --> EvalReport[Evaluation Report]
        Relevance --> EvalReport
        Faithfulness --> EvalReport
        Hallucination --> EvalReport

        EvalReport --> EvalRuns
    end

    subgraph "Storage Layer"
        ConversationStore[(Conversation<br/>History)]
        CacheStore[(Response<br/>Cache)]
        LogStore[(Application<br/>Logs)]

        ResponseFormatter --> ConversationStore
        ResponseFormatter --> CacheStore
        APIEndpoints --> LogStore
    end

    ResponseFormatter --> FinalResponse[Final Response]
    FinalResponse --> APIEndpoints

    style CLI fill:#e1f5e1
    style API fill:#e1f5e1
    style FinalResponse fill:#e1f5e1
    style VectorDB fill:#e1e1e1
    style LangSmith fill:#f0e1ff
    style Anthropic fill:#e1f0ff
    style OpenAI fill:#e1f0ff
```

## Component Interaction Matrix

| Component | Interacts With | Purpose | Protocol |
|-----------|---------------|---------|----------|
| CLI | API Endpoints | User interaction | HTTP/REST |
| Chainlit UI | Mock Workflow | Development testing & visualization | Function calls |
| Mock Workflow | Chainlit Session | State management & metrics tracking | In-memory |
| Metrics Functions | Chainlit UI | Performance monitoring (Task 2.3) | Function calls |
| Dashboard | Chainlit Session | Real-time metrics aggregation | In-memory |
| API Endpoints | LangGraph Agents | Query processing | Function calls |
| Classifier Agent | Embedding Provider | Query classification | API |
| Retrieval Agent | Vector DB | Semantic search | gRPC/HTTP |
| Synthesis Agent | LLM Provider | Response generation | API |
| Validator Agent | LLM Provider | Hallucination detection | API |
| All Agents | LangSmith | Tracing & logging | API |
| Evaluation Pipeline | Vector DB | Test data retrieval | gRPC/HTTP |
| Metrics Collector | Metrics Store | Performance tracking | Direct write |

## Data Flow Diagram

```mermaid
flowchart LR
    subgraph Input
        A1[User Query: Text]
        A2[Query Parameters]
        A3[Session ID]
    end

    subgraph Processing
        B1[Language Detection]
        B2[Query Classification]
        B3[Vector Search]
        B4[LLM Synthesis]
        B5[Validation]
    end

    subgraph Output
        C1[Response Text]
        C2[Citations]
        C3[Confidence Score]
        C4[Metadata]
    end

    subgraph Storage
        D1[(Vector DB)]
        D2[(Conversation)]
        D3[(Cache)]
        D4[(Logs)]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1

    B1 --> B2
    B2 --> B3
    B3 --> D1
    D1 --> B4
    B4 --> B5

    B5 --> C1
    B5 --> C2
    B5 --> C3
    B5 --> C4

    C1 --> D2
    C1 --> D3
    B1 --> D4
    B2 --> D4
    B3 --> D4
    B4 --> D4
    B5 --> D4

    style A1 fill:#e1f5e1
    style C1 fill:#e1f5e1
```

## Technology Stack Mapping

```mermaid
mindmap
  root((Bhagavad Gita<br/>Chatbot))
    Framework
      LangGraph Orchestration
      LangChain Components
      FastAPI REST API
      Chainlit Development UI
      Pydantic Data Validation
    LLM Providers
      Anthropic Claude 3.5
      OpenAI GPT-4
      Fallback Support
    Vector Databases
      ChromaDB Development
      Pinecone Production
      Qdrant Alternative
    Embeddings
      OpenAI text-embedding-3
      Sentence Transformers
      Configurable Models
    Observability
      LangSmith Tracing
      Structured Logging loguru
      Metrics Collection
      Performance Monitoring
    Testing
      pytest Unit Tests
      Integration Tests
      Evaluation Pipeline
      TDD Workflow
    Data Sources
      Bhagwat-Gita-Infinity
      Bhagavad-Gita-QA
      JSON + CSV Formats
    Quality Tools
      Ruff Formatting
      MyPy Type Checking
      Pre-commit Hooks
      Coverage Reports
```

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        Dev[Local Development]
        DevVectorDB[ChromaDB<br/>Local File]
        DevLLM[LLM APIs<br/>Rate Limited]
    end

    subgraph "Staging Environment"
        Stage[Staging Server]
        StageVectorDB[ChromaDB<br/>Persistent Volume]
        StageLLM[LLM APIs<br/>Shared Keys]
    end

    subgraph "Production Environment"
        Prod[Production Server]
        LoadBalancer[Load Balancer]
        App1[App Instance 1]
        App2[App Instance 2]
        AppN[App Instance N]

        LoadBalancer --> App1
        LoadBalancer --> App2
        LoadBalancer --> AppN

        App1 --> ProdVectorDB[Pinecone<br/>Cloud Hosted]
        App2 --> ProdVectorDB
        AppN --> ProdVectorDB

        App1 --> ProdLLM[LLM APIs<br/>Production Keys]
        App2 --> ProdLLM
        AppN --> ProdLLM

        App1 --> Redis[Redis Cache<br/>Shared]
        App2 --> Redis
        AppN --> Redis
    end

    subgraph "Monitoring & Logging"
        LangSmithProd[LangSmith<br/>Production Project]
        LogAggregator[Log Aggregator]
        MetricsDashboard[Grafana Dashboard]
    end

    Dev --> DevVectorDB
    Dev --> DevLLM
    Dev -.CI/CD.-> Stage

    Stage --> StageVectorDB
    Stage --> StageLLM
    Stage -.CD.-> Prod

    App1 --> LangSmithProd
    App2 --> LangSmithProd
    AppN --> LangSmithProd

    App1 --> LogAggregator
    App2 --> LogAggregator
    AppN --> LogAggregator

    ProdVectorDB --> MetricsDashboard
    Redis --> MetricsDashboard
    LangSmithProd --> MetricsDashboard

    style Dev fill:#fff4e1
    style Stage fill:#e1f0ff
    style Prod fill:#e1f5e1
```

## Security & Privacy

```mermaid
graph TB
    A[User Request] --> B{Authentication}
    B -->|Invalid| C[401 Unauthorized]
    B -->|Valid| D{Rate Limiting}

    D -->|Exceeded| E[429 Too Many Requests]
    D -->|Within Limits| F[Process Request]

    F --> G{Input Validation}
    G -->|Invalid| H[400 Bad Request]
    G -->|Valid| I[Sanitize Input]

    I --> J[LangGraph Processing]
    J --> K{Output Filtering}

    K -->|Contains API Keys| L[Redact Sensitive Data]
    K -->|Clean| M[Return Response]

    L --> M
    M --> N[Log Sanitized Request]
    N --> O[Return to User]

    style A fill:#e1f5e1
    style O fill:#e1f5e1
    style C fill:#ffe1e1
    style E fill:#ffe1e1
    style H fill:#ffe1e1
```

## Scalability Considerations

| Component | Scaling Strategy | Max Load | Notes |
|-----------|-----------------|----------|-------|
| API Server | Horizontal (N instances) | 1000 req/s | Stateless design |
| Vector DB | Sharding + Replication | 10M vectors | Pinecone auto-scales |
| LLM API | Rate limiting + queueing | Provider limits | Fallback to alternative |
| Cache | Distributed (Redis) | 100k entries | TTL-based eviction |
| Evaluation | Async batch processing | 10k queries/hr | Background jobs |

## Chainlit Development Interface

**Status**: ✅ **IMPLEMENTED** (Task 2.3 completed 2025-10-13)

### Overview

The Chainlit UI serves as a development testing interface for visualizing and debugging the LangGraph multi-agent workflow. It provides real-time streaming, performance metrics monitoring, and session analytics **for development purposes only**.

**Key Features**:
- Real-time agent execution visualization with step-by-step streaming
- Comprehensive performance metrics dashboard (Task 2.3)
- Mock workflow simulation (no LangGraph deployment required)
- Session-level analytics and metrics aggregation
- JSON metrics export for analysis

### Architecture Diagram

```mermaid
graph TB
    subgraph "Chainlit Development Interface"
        User[Developer] --> ChainlitApp[Chainlit App<br/>app.py]
        ChainlitApp --> SessionMgr[Session Manager<br/>cl.user_session]

        SessionMgr --> Handlers[Event Handlers]
        Handlers --> OnStart[@on_chat_start]
        Handlers --> OnMessage[@on_message]
        Handlers --> OnEnd[@on_chat_end]

        OnMessage --> MockFlow[Mock Workflow<br/>workflow.py]
    end

    subgraph "Mock Workflow Simulation"
        MockFlow --> Step1[1. Classifier Agent<br/>Pattern Matching]
        Step1 --> Step2[2. Router<br/>Route by Type]
        Step2 --> Step3[3. Retrieval<br/>Mock Verses]
        Step3 --> Step4[4. Synthesis<br/>Template Response]
        Step4 --> Step5[5. Validator<br/>Confidence Scoring]
    end

    subgraph "Task 2.3: Metrics Collection"
        Step1 --> MetricsCollector[Metrics Collector]
        Step2 --> MetricsCollector
        Step3 --> MetricsCollector
        Step4 --> MetricsCollector
        Step5 --> MetricsCollector

        MetricsCollector --> TimingMetrics[Timing Metrics<br/>Per Agent]
        MetricsCollector --> TokenMetrics[Token Usage<br/>Prompt + Completion]
        MetricsCollector --> CacheMetrics[Cache Status<br/>Hit/Miss]
        MetricsCollector --> ConfidenceMetrics[Confidence Scores<br/>All Stages]

        TimingMetrics --> StateDict[State Dictionary<br/>_metrics field]
        TokenMetrics --> StateDict
        CacheMetrics --> StateDict
        ConfidenceMetrics --> StateDict
    end

    subgraph "Task 2.3: UI Features"
        StateDict --> PerfAlert[Performance Alerts<br/>check_performance_alert]
        StateDict --> SourceCounts[Source Attribution<br/>calculate_source_counts]
        StateDict --> SimScores[Similarity Scores<br/>format_similarity_score]

        PerfAlert --> ResponseMsg[Response Message]
        SourceCounts --> ResponseMsg
        SimScores --> ResponseMsg

        StateDict --> SessionData[Session Data Store]
        SessionData --> Dashboard[Real-Time Dashboard<br/>aggregate_session_metrics]
        Dashboard --> DashboardMsg[Dashboard Message<br/>Updated Live]

        SessionData --> Export[Metrics Export<br/>export_session_metrics]
        Export --> JSONOutput[JSON File<br/>outputs/session_metrics_*.json]
    end

    ResponseMsg --> User
    DashboardMsg --> User

    style ChainlitApp fill:#e1f5e1
    style MockFlow fill:#fff4e1
    style MetricsCollector fill:#e1e1e1
    style Dashboard fill:#e1f0ff
    style JSONOutput fill:#f0e1ff
```

### Mock Workflow vs. Production Workflow

| Aspect | Mock Workflow (Chainlit) | Production Workflow (Future) |
|--------|---------------------------|------------------------------|
| **Entry Point** | `@on_message` handler → `run_mock_workflow()` | REST API → LangGraph compiled graph |
| **Agents** | Simulated with templates and random values | Real LLM-powered agents |
| **Classifier** | Regex pattern matching | Pattern + LLM fallback (Claude/GPT-4) |
| **Retrieval** | Returns hardcoded mock verses | ChromaDB/Pinecone vector search |
| **Synthesis** | Template-based response generation | LLM synthesis with prompt engineering |
| **Validator** | Random confidence scores (0.85-0.95) | LLM-based hallucination detection |
| **Streaming** | `asyncio.sleep()` to simulate delays | Real agent execution streaming |
| **State Management** | In-memory dict (Chainlit session) | LangGraph state with checkpointing |
| **Persistence** | None (session-only) | PostgreSQL + Redis |
| **Authentication** | None | API key + rate limiting |
| **Deployment** | `chainlit run app.py` (local dev) | Docker + Kubernetes (cloud) |
| **Purpose** | UI development and testing | User-facing production queries |

### Environment Control

**Configuration Variable**: `ENABLE_CHAINLIT`

**Default**: `true` (enabled)

**Usage**:
```bash
# Development: Run Chainlit UI
export ENABLE_CHAINLIT=true
chainlit run src/bhagavad_gita_chatbot/ui/app.py

# Production: Disable Chainlit (use REST API)
export ENABLE_CHAINLIT=false
python -m bhagavad_gita_chatbot.main
```

**Implementation** (`app.py:252-259`):
```python
def is_chainlit_enabled() -> bool:
    return os.getenv("ENABLE_CHAINLIT", "true").lower() in ("true", "1", "yes")
```

### Task 2.3 Features Summary

#### 1. Performance Alert System
- **Threshold**: 10 seconds
- **Detection**: Automatic on every query
- **Alert Content**: Total time, slowest agent, optimization suggestion
- **Location**: `workflow.py:301-344`

#### 2. Source Attribution
- **Metrics**: Unique verses, total chunks, commentaries by author
- **Display**: Integrated into response metadata
- **Location**: `workflow.py:357-400`

#### 3. Similarity Scores
- **Indicators**: 🟢 High (≥85%), 🟡 Medium (≥70%), 🔴 Low (<70%)
- **Stats**: Average, min, max, high-confidence count
- **Location**: `workflow.py:403-492`

#### 4. Real-Time Dashboard
- **Metrics**: Total queries, avg response time, total tokens, slow query count
- **Update**: After each query (message update, not append)
- **Location**: `workflow.py:231-296`

#### 5. Metrics Export
- **Format**: JSON with timestamp
- **Content**: Session summary + per-query details (timing, tokens, cache, confidence)
- **Location**: `workflow.py:495-549`

### Session Management Architecture

```mermaid
stateDiagram-v2
    [*] --> SessionStart: User Opens UI

    state SessionStart {
        [*] --> InitializeSession
        InitializeSession --> SetVariables
        SetVariables --> DisplayWelcome
        DisplayWelcome --> CreateDashboard
        CreateDashboard --> [*]
    }

    SessionStart --> Ready: Session Ready

    state Ready {
        [*] --> AwaitQuery
        AwaitQuery --> ProcessQuery: User Submits
        ProcessQuery --> RunWorkflow
        RunWorkflow --> CollectMetrics
        CollectMetrics --> DisplayResponse
        DisplayResponse --> UpdateDashboard
        UpdateDashboard --> StoreInSession
        StoreInSession --> AwaitQuery
    }

    Ready --> SessionEnd: User Closes

    state SessionEnd {
        [*] --> Cleanup
        Cleanup --> LogStats
        LogStats --> [*]
    }

    SessionEnd --> [*]
```

**Session Variables**:
- `message_count`: Number of queries in session
- `session_id`: Unique session identifier
- `query_history`: List of queries (for cache simulation)
- `session_data`: List of complete state dicts (for aggregation)
- `dashboard_message_id`: ID of dashboard message (for live updates)

### Component Interaction: Chainlit Edition

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant UI as Chainlit UI
    participant Mock as Mock Workflow
    participant Metrics as Metrics Functions
    participant Session as Session Store

    Dev->>UI: Open Chainlit Interface
    UI->>Session: Initialize session variables
    UI->>Dev: Display welcome + empty dashboard

    Dev->>UI: Submit query
    UI->>Mock: run_mock_workflow(query)

    loop For Each Agent
        Mock->>UI: Stream agent step
        Mock->>Metrics: Record timing
        UI->>Dev: Display agent progress
    end

    Mock-->>UI: Complete state with _metrics

    UI->>Metrics: check_performance_alert(state)
    alt Is Slow (>10s)
        Metrics-->>UI: Alert data
        UI->>Dev: ⚠️ Performance alert
    end

    UI->>Metrics: calculate_source_counts(verses)
    UI->>Metrics: calculate_similarity_stats(verses)

    UI->>Dev: 📖 Response with metadata

    UI->>Session: Append state to session_data
    Session-->>UI: Updated session_data

    UI->>Metrics: aggregate_session_metrics(session_data)
    Metrics-->>UI: Aggregated metrics

    UI->>Dev: 📊 Dashboard update (live)
```

### File Structure

```
src/bhagavad_gita_chatbot/ui/
├── __init__.py
├── app.py                      # Chainlit application (275 lines)
│   ├── @on_chat_start          # Initialize session
│   ├── @on_message             # Handle queries
│   ├── @on_chat_end            # Cleanup
│   ├── @on_settings_update     # Handle settings
│   └── is_chainlit_enabled()   # Environment check
└── workflow.py                 # Mock workflow + metrics (920 lines)
    ├── run_mock_workflow()             # Main simulation (552-904)
    ├── check_performance_alert()       # Task 2.3 (301-344)
    ├── calculate_source_counts()       # Task 2.3 (357-400)
    ├── extract_similarity_scores()     # Task 2.3 (403-425)
    ├── calculate_similarity_stats()    # Task 2.3 (428-459)
    ├── format_similarity_score()       # Task 2.3 (462-492)
    ├── export_session_metrics()        # Task 2.3 (495-549)
    ├── aggregate_session_metrics()     # Dashboard (234-257)
    ├── format_dashboard_message()      # Dashboard (260-296)
    └── calculate_total_tokens()        # Helper (299-316)

.chainlit/
├── config.toml                 # Chainlit configuration
│   ├── [project] enabled: false
│   ├── [features] prompt_playground: false
│   ├── [UI] name: "Bhagavad Gita Chatbot"
│   ├── [UI] default_theme: "light"
│   └── [UI] layout: "wide"
└── translations/               # i18n support (future)

tests/
├── test_chainlit_ui.py         # 31 tests (100% pass)
│   ├── Basic setup tests (9)
│   ├── Performance alerts (6)
│   ├── Source counts (5)
│   ├── Similarity scores (4)
│   └── Metrics export (3)
└── test_chainlit_workflow.py   # Workflow simulation tests
```

### Testing Strategy

**Test Pyramid for Chainlit UI**:

```mermaid
graph TB
    A[Unit Tests<br/>31 tests] --> B[Integration Tests<br/>Future]
    B --> C[Manual UI Testing<br/>Current]
    C --> D[E2E Tests<br/>Future]

    A1[Metrics Functions] --> A
    A2[Session Management] --> A
    A3[Environment Config] --> A

    C1[Visual Inspection] --> C
    C2[Streaming Behavior] --> C
    C3[Dashboard Updates] --> C

    style A fill:#e1f5e1
    style C fill:#fff4e1
    style B fill:#e1e1e1
    style D fill:#e1e1e1
```

**Current Coverage**:
- ✅ Unit tests: 31 tests, 100% pass rate
- ⏳ Integration tests: Planned (Task 2.4+)
- ✅ Manual UI testing: Continuous during development
- ⏳ E2E tests: Planned (Task 2.4+)

### Limitations & Future Work

**Current Limitations**:
1. Single-user session management (no multi-user support)
2. No data persistence (metrics lost after session ends)
3. Mock workflow only (no real LangGraph integration)
4. No authentication or authorization
5. Local development only (no cloud deployment)
6. Limited export formats (JSON only, no CSV/Markdown)
7. No A/B testing capabilities
8. No advanced filtering or search

**Future Enhancements** (Post-Task 2.3):
- **Task 2.4**: A/B Testing Interface
- **Task 2.5**: Session Management & Export (CSV/Markdown)
- **Task 3.x**: Real LangGraph Integration Toggle
- Multi-user session support with authentication
- Persistent metrics storage (PostgreSQL/MongoDB)
- Advanced analytics dashboard (charts, graphs)
- Custom theme and branding support
- Admin panel for monitoring multiple sessions

### Related Documentation

- **Detailed Architecture**: `analysis/diagrams/agent-architecture.md` (Chainlit section)
- **Task Implementation**: `tasks/0001-subtasks-bhagavad-gita-chatbot.md` (Task 2.3)
- **Code Review**: Grade A+ (2025-10-13)
- **Test Results**: 31 tests passing
- **Commit**: `08b0856` (2025-10-13)

---

**Document Version**: 1.0
**Created**: 2025-10-06
**Related**: All tasks in `0001-subtasks-bhagavad-gita-chatbot.md`
