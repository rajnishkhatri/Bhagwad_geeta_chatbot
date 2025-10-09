# Bhagavad Gita Chatbot - System Overview

## Complete System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI[CLI Interface<br/>Interactive Chat]
        API[REST API<br/>FastAPI]
        WebUI[Web UI<br/>Future: Separate Project]
    end

    subgraph "API Gateway Layer"
        CLI --> APIEndpoints[API Endpoints]
        API --> APIEndpoints
        WebUI -.-> APIEndpoints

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

---

**Document Version**: 1.0
**Created**: 2025-10-06
**Related**: All tasks in `0001-subtasks-bhagavad-gita-chatbot.md`
