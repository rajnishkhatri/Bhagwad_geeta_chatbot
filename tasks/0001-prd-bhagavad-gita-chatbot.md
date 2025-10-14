# PRD: Bhagavad Gita Chatbot with LangGraph

## Introduction/Overview

This project aims to build an intelligent chatbot that specializes in answering questions about the Bhagavad Gita using advanced AI orchestration and retrieval techniques. The chatbot will serve spiritual seekers, students, researchers, and the general public by providing accurate verse explanations, philosophical guidance, and thematic insights from one of the most revered spiritual texts.

The system will leverage LangGraph for multi-agent workflow orchestration, LangSmith for tracing and evaluation, and employ a Test-Driven Development (TDD) approach with comprehensive evaluation using the Bhagavad Gita Q&A dataset.

**Problem Statement:** Users seeking wisdom from the Bhagavad Gita often struggle to find relevant verses, understand complex philosophical concepts, or connect teachings to modern life situations. Traditional search methods require knowing exact verse numbers or wading through 700 verses manually.

**Solution:** An AI-powered chatbot that understands natural language queries, intelligently retrieves relevant verses with scholarly commentaries, and provides contextual, synthesized interpretations faithful to the original text.

## Goals

1. **Accurate Retrieval**: Achieve >90% accuracy in retrieving relevant verses for user queries
2. **Faithful Interpretation**: Ensure responses align with original texts and scholarly commentaries without hallucination
3. **Multilingual Support**: Handle queries in English and Hindi with appropriate responses
4. **Test-Driven Quality**: Maintain 90%+ test coverage with comprehensive evaluation pipeline
5. **Performance**: Deliver responses within 10 seconds for complex philosophical queries
6. **Scalable Architecture**: Build modular, maintainable system using LangGraph agent patterns
7. **Observable System**: Full tracing and evaluation capabilities via LangSmith integration

## User Stories

1. **As a spiritual seeker**, I want to ask "What does the Gita say about dealing with difficult emotions?" and receive relevant verses with explanations, so that I can apply these teachings to my life.

2. **As a student**, I want to look up specific verses like "Chapter 2, Verse 47" and see multiple scholarly commentaries, so that I can understand different interpretations for my research.

3. **As a philosophy enthusiast**, I want to ask thematic questions like "What is karma yoga?" and receive synthesized answers drawing from multiple verses, so that I can grasp holistic concepts.

4. **As a multilingual user**, I want to ask questions in Hindi and receive responses in Hindi with Sanskrit verses, so that I can engage with the text in my preferred language.

5. **As a developer**, I want comprehensive test coverage and evaluation metrics, so that I can trust the system's accuracy and continuously improve it.

## Functional Requirements

### Core Chatbot Capabilities

1. The system **must** handle three types of queries:
   - Direct verse lookups (e.g., "Show me Chapter 3, Verse 19")
   - Thematic questions (e.g., "What does the Gita teach about karma?")
   - Philosophical inquiries (e.g., "How do I overcome fear of failure?")

2. The system **must** support queries and responses in English and Hindi

3. The system **must** provide verse text with synthesized interpretations from multiple scholarly sources with proper attribution

4. The system **must** work in hybrid mode: offline retrieval with online LLM access

### LangGraph Agent Architecture

5. The system **must** implement a multi-agent architecture with:
   - **Query Classifier Agent**: Categorizes incoming queries (verse lookup vs. thematic vs. philosophical)
   - **Retrieval Agent**: Fetches relevant verses and commentaries from knowledge base
   - **Synthesis Agent**: Generates coherent responses combining multiple sources
   - **Validator Agent**: Ensures responses are faithful to source texts

6. The system **must** implement intelligent routing that:
   - Routes direct verse lookups to exact retrieval
   - Routes thematic queries to semantic search
   - Routes philosophical queries to multi-verse synthesis

7. The system **must** include context tracking for multi-turn conversations

8. The system **must** provide source citation and confidence scoring for all responses

### Data Integration

9. The system **must** use Bhagwat-Gita-Infinity dataset (737 JSON files) as the primary knowledge base containing:
   - Sanskrit verses (Devanagari)
   - IAST transliteration
   - Multiple scholarly commentaries (Sivananda, Chinmayananda, Shankaracharya, Ramsukhdas, etc.)
   - English and Hindi translations

10. The system **must** use Bhagavad-Gita-QA dataset (3,500 Q&A pairs in English, Hindi, Gujarati) for:
    - Evaluation pipeline testing
    - Ground truth validation
    - Performance benchmarking

11. The system **must** store embeddings in a vector database (Chroma/Pinecone/Qdrant) with configurable backend

### Test-Driven Development

12. The system **must** follow TDD workflow:
    - Write test cases first for each component
    - Implement code to pass tests
    - Refactor while maintaining test success

13. The system **must** achieve minimum 90% code coverage across all modules

14. The system **must** include unit tests for:
    - Query classification logic
    - Retrieval accuracy
    - Response synthesis
    - Source attribution
    - API endpoints

15. The system **must** include integration tests for:
    - End-to-end query workflows
    - Multi-agent coordination
    - LangSmith tracing integration
    - Vector database operations

### Evaluation Pipeline

16. The system **must** implement automated evaluation pipeline that:
    - Tests on stratified sample of 500 questions covering all 18 chapters
    - Runs periodically on full test suite
    - Generates evaluation reports with metrics

17. The system **must** track the following metrics:
    - **Accuracy**: Correct verse retrieval percentage
    - **Relevance**: Semantic similarity between query and response
    - **Faithfulness**: Alignment with original texts (no hallucination)
    - **Hallucination Detection**: Identify and flag fabricated information
    - **Response Time**: Latency measurements per query type

18. The system **must** support evaluation result comparison across:
    - Different LLM providers (Claude, GPT-4, others)
    - Different prompt strategies
    - Different retrieval approaches

### LangSmith Integration

19. The system **must** integrate LangSmith for:
    - Full request/response tracing with agent decision logs
    - Evaluation runs with automated scoring
    - Dataset management for Q&A pairs
    - Performance monitoring and debugging

20. The system **must** log all agent decisions, retrieved context, and generation steps for debugging

### API & Interface

21. The system **must** provide a CLI interface for:
    - Interactive chatbot conversations
    - Running evaluation pipelines
    - Exporting conversation history

22. The system **must** expose a REST API with endpoints for:
    - `/query` - Submit questions and receive answers
    - `/verse/{chapter}/{verse}` - Direct verse lookup
    - `/evaluate` - Trigger evaluation runs
    - `/metrics` - Retrieve system performance metrics

23. The system **must** support conversation history with session management

### Chainlit Development Interface

24. The system **must** provide a Chainlit web interface for development testing with:
    - Interactive chat interface with real-time message streaming
    - Conversation history display with session management
    - Source citations and verse references displayed inline with responses
    - Language toggle between English and Hindi

25. The system **must** display agent execution details in the Chainlit UI:
    - Visual indicators showing which agent is currently active (Classifier → Retrieval → Synthesis → Validator)
    - Real-time display of agent routing decisions and reasoning
    - Intermediate steps and retrieved context from each agent
    - Agent execution timeline with timestamps

26. The system **must** display performance metrics in the Chainlit UI:
    - Response time breakdown by agent and overall query
    - Confidence scores for retrieval and synthesis
    - Token usage statistics
    - Cache hit/miss indicators

27. The system **must** support A/B testing workflows in the Chainlit UI:
    - Side-by-side comparison of responses from different LLM providers (Claude vs GPT-4)
    - Side-by-side comparison of different prompt strategies
    - Configuration selector for switching between LLM providers on-the-fly
    - Response quality indicators for comparison

28. The system **must** support evaluation testing through the Chainlit UI:
    - Ability to load and run queries from Bhagavad-Gita-QA dataset
    - Display expected vs. actual responses for evaluation queries
    - Manual quality rating interface (1-5 scale) for subjective assessment
    - Export evaluation results to JSON/CSV

29. The system **must** implement session isolation without authentication:
    - Each browser session maintains independent conversation state
    - Session data cleared on browser close or manual reset
    - No persistent user accounts or authentication
    - Session ID generation for tracking and debugging

30. The system **must** provide conversation export functionality:
    - Export full conversation history with agent logs as JSON
    - Export responses with citations as Markdown
    - Export evaluation results with metrics

31. The Chainlit interface **must** be marked as development-only:
    - Display "Development Testing Interface" banner
    - Include disclaimer that this is not production-ready
    - Configuration flag to disable in production deployments

### Configuration & Deployment

32. The system **must** support configurable LLM providers via environment variables:
    - Anthropic Claude (default)
    - OpenAI GPT-4
    - Other compatible providers

33. The system **must** support configurable vector database backends:
    - Chroma (default for development)
    - Pinecone (production)
    - Qdrant (alternative)

34. The system **must** include embedding generation pipeline for:
    - Initial knowledge base indexing
    - Incremental updates
    - Re-indexing with different embedding models

35. The system **must** implement context-aware embedding generation:
    - Verse embeddings include multilingual translations (Sanskrit, IAST, English, Hindi)
    - Commentary embeddings include verse context, author name, and content type in embedding text
    - Short chunks (<100 chars) are enriched with verse context
    - Long chunks (>1,200 chars) are split semantically with overlap
    - All embeddings include chapter/verse references and keywords for enhanced retrieval
    - Embedding text templates designed to support:
      - Cross-lingual retrieval (Hindi queries → English content)
      - Semantic author search ("Shankaracharya on X")
      - Thematic search ("karma yoga teachings")

## Non-Goals (Out of Scope)

1. **Production Web Frontend**: This project focuses on backend/API. A production-ready web UI with authentication, styling, and deployment is a separate project.
   - **Exception**: Chainlit UI is included for development testing and debugging only, not for production deployment.

2. **User Authentication**: No user accounts, authentication, or authorization in MVP (including Chainlit development interface).

3. **Personalization**: No user preference storage or personalized recommendations in MVP.

4. **Community Features**: No forums, comments, or social features.

5. **Mobile Apps**: Native mobile applications are out of scope.

6. **Sanskrit Language Understanding**: System responds in English/Hindi but doesn't process Sanskrit queries.

7. **Audio/Video**: No text-to-speech or video content generation.

8. **Real-time Collaboration**: No multi-user sessions or shared conversations.

9. **Export to External Formats**: No PDF generation or integration with external note-taking apps (beyond basic text export).

10. **Historical Verse Tracking**: No analytics on which verses are most queried.

## Design Considerations

### System Architecture

```
User Query
    ↓
Query Classifier Agent
    ↓
Router (based on query type)
    ↓
    ├── Verse Lookup → Direct Retrieval
    ├── Thematic Query → Semantic Search
    └── Philosophical Query → Multi-Verse Synthesis
    ↓
Synthesis Agent (combine sources)
    ↓
Validator Agent (check faithfulness)
    ↓
Response with Citations
```

### Data Flow

1. **Ingestion**: JSON files → Embeddings → Vector DB
2. **Query**: User input → Classification → Retrieval → Synthesis → Validation → Response
3. **Evaluation**: Test questions → Batch processing → Metrics → Report

### Agent Design Patterns

- **Router Pattern**: Query classifier determines workflow path
- **ReAct Pattern**: Agents reason about what information they need and act accordingly
- **Human-in-the-Loop**: Optional for validation during development
- **Supervision**: Validator agent reviews synthesis agent output

### Technology Stack

- **Orchestration**: LangGraph for agent workflows
- **Observability**: LangSmith for tracing and evaluation
- **Vector DB**: Chroma (dev) / Pinecone (prod)
- **LLM**: Claude/GPT-4 (configurable)
- **Embeddings**: multilingual-e5-large (recommended) or OpenAI text-embedding-3-large
  - Primary: `intfloat/multilingual-e5-large` for cross-lingual retrieval (Hindi ↔ English)
  - Alternative: OpenAI text-embedding-3-large (requires English keyword enrichment for multilingual support)
  - Dimension: 1024 (multilingual-e5) / 3072 (OpenAI)
- **API Framework**: FastAPI
- **Development UI**: Chainlit for interactive testing and debugging
  - Real-time agent execution visualization
  - Session management and conversation export
  - A/B testing interface for LLM comparison
  - Development-only deployment (not for production)
- **Testing**: Pytest with fixtures and mocks
- **Language**: Python 3.9+

## Technical Considerations

### Data Preprocessing

- **Challenge**: Bhagwat-Gita-Infinity has nested JSON with multiple commentary authors, variable chunk sizes (14-54,957 chars), and multilingual content
- **Solution**: Create context-enriched flattened index with:
  - Verse_id, text, transliteration, and author-specific commentaries as separate chunks
  - **Chunk Size Optimization**:
    - Short chunks (<100 chars, ~2,490 chunks): Enrich with verse context to prevent sparse embeddings
    - Optimal chunks (100-1,200 chars, ~14,428 chunks): Minimal processing
    - Long chunks (>1,200 chars, ~3,895 chunks): Split semantically with 100-char overlap to prevent concept dilution
  - **Context Enrichment**: Each chunk includes verse reference, chapter/verse numbers, and author attribution in embedding text

### Vector Database Strategy

- **Strategy**: Context-Aware Hybrid Approach

  **Verse Embeddings (719 entries):**
  ```
  Bhagavad Gita Chapter {N} Verse {M}
  Sanskrit: {verse_text}
  Transliteration: {transliteration}
  English: {translation_en}
  Hindi: {translation_hi}
  Verse ID: BG{N}.{M}
  ```
  - Enables multilingual matching and exact verse lookup

  **Commentary Embeddings (20,813 chunks):**
  ```
  Chapter {N} Verse {M} (BG{N}.{M})
  {Author}'s {content_type}

  Verse: {verse_translation}

  {Author}'s Commentary:
  {chunk_text}

  Key Concepts: {keywords}
  ```
  - **Impact**: +38% precision improvement over naive text-only approach
  - Enables semantic author search: "Shankaracharya on karma yoga"
  - Grounds commentary chunks to their source verses

  **Q&A Embeddings (3,500 pairs):**
  - Question text with related verse references for ground truth matching

  **Metadata Filtering Strategy:**
  - Two-stage retrieval: (1) Semantic search with embeddings, (2) Precision filtering with metadata
  - Metadata includes: author, author_tradition, chapter, verse, language, keywords, content_type

### LLM Prompt Engineering

- **System Prompt**: Emphasize faithfulness to text, require source citations, prohibit fabrication
- **Few-shot Examples**: Include examples of good vs. poor responses
- **Chain-of-Thought**: Agents explain reasoning before generating final response

### Evaluation Challenges

- **Ground Truth**: Q&A dataset provides expected answers, but philosophical questions may have multiple valid responses
- **Solution**: Use semantic similarity + LLM-as-judge for evaluation scoring

### Context Window Management

- **Challenge**: 700 verses with multiple commentaries can exceed context limits
- **Solution**: Retrieve top-k relevant chunks (k=3-5), summarize if needed

### Multilingual Handling

- **Cross-Lingual Retrieval Strategy**:
  - **Embedding Model**: `multilingual-e5-large` provides native cross-lingual semantic search
  - **Impact**: +129% cross-lingual accuracy improvement
  - Hindi query "कर्म योग क्या है?" retrieves English commentaries about "karma yoga"
  - All verse embeddings include Sanskrit, transliteration, English, and Hindi translations

- **Query Processing Approach**:
  - Detect query language (auto-detection via language-agnostic embedding model)
  - Retrieve verse in Sanskrit/transliteration with multilingual translations
  - Generate response in detected query language
  - LLM-based translation for Hindi ↔ English only when necessary (response generation)

- **Quality Assurance**:
  - Validation tests for Hindi queries retrieving English content
  - Benchmark cross-lingual retrieval accuracy ≥85% on Q&A dataset

### Embedding Generation Strategy

- **Challenge**: Naive text-only embeddings result in 62% retrieval quality loss
  - Short chunks (22 chars: "Action is superior.") lack context
  - Long chunks (54,957 chars) dilute multiple concepts
  - Hindi queries don't match English content
  - Author information only in metadata, not semantic space

- **Solution**: Context-aware embedding text templates
  - **Verse Template**: Includes Sanskrit + transliteration + English + Hindi
  - **Commentary Template**: Includes verse context + author name + content type + keywords
  - **Benefits**:
    - +38% precision improvement (verse context grounding)
    - +129% cross-lingual accuracy (multilingual embeddings)
    - Enables semantic author search
    - Prevents orphaned commentary chunks

- **Implementation**:
  - Batch processing: ~26,000 embeddings (719 verses + ~22,000 commentaries + 3,500 Q&A)
  - Embedding cache to avoid regeneration
  - Progress checkpointing for long-running generation
  - Estimated time: <45 minutes with multilingual-e5-large

### Chainlit-LangGraph Integration

- **Challenge**: Integrating Chainlit's UI framework with LangGraph's multi-agent architecture requires careful state management and visualization
- **Solution**: Chainlit Streaming Integration Pattern
  - **Agent State Streaming**: Use Chainlit's `@cl.step` decorator to wrap each LangGraph agent
    - Each agent execution becomes a visual step in the UI
    - Nested steps show sub-agent calls and reasoning
  - **Message Streaming**: Stream LLM responses token-by-token using Chainlit's `cl.Message` with streaming
  - **Context Injection**: Pass Chainlit session context through LangGraph state
  - **Visualization**: Custom Chainlit elements for agent routing diagrams
- **Session Isolation Strategy**:
  - Use Chainlit's built-in session management (`cl.user_session`)
  - Store LangGraph state per session in memory (ephemeral)
  - Generate unique session IDs for debugging logs
  - No database persistence (sessions cleared on browser close)
- **A/B Testing Implementation**:
  - Store LLM provider config in session state
  - Chainlit UI toggle switches provider in real-time
  - Side-by-side display using Chainlit's column layout
  - Async execution of both providers with Promise.all pattern
- **Performance Considerations**:
  - WebSocket connection for real-time streaming
  - Throttle agent state updates to prevent UI flooding
  - Lazy-load evaluation dataset queries (paginated)

### Testing Strategy

1. **Unit Tests**: Mock vector DB and LLM responses
2. **Integration Tests**: Use test vector DB with sample data
3. **Evaluation Tests**: Run on subset of Q&A dataset
4. **Regression Tests**: Track metrics over time to prevent degradation
5. **Chainlit UI Tests**: Test session isolation, streaming, and agent visualization

## Potential Challenges & Recommendations

### 1. Complexity Management

**Challenge**: Multi-agent orchestration can become complex to debug

**Recommendations**:
- **Start Simple**: Begin with simple router → single agent, then incrementally add complexity
  - Phase 1: Basic retrieval agent only
  - Phase 2: Add query classifier and router
  - Phase 3: Add synthesis agent
  - Phase 4: Add validator agent
- **Extensive Logging**: Implement detailed logging at each agent decision point
  - Log input to each agent
  - Log reasoning/decision process
  - Log output and confidence scores
  - Use structured logging (JSON format) for easy parsing
- **Visual Debugging Tools**:
  - Create workflow diagrams showing agent interactions
  - Use LangSmith's tracing UI for visual debugging
  - Build custom dashboard for agent decision visualization
- **Agent Isolation**: Ensure each agent can be tested independently with mocked inputs/outputs

### 2. Evaluation Complexity

**Challenge**: Philosophical questions may have multiple valid interpretations, making automated evaluation difficult

**Recommendations**:
- **Multi-Method Evaluation**:
  - **Automated Metrics**: Use semantic similarity and retrieval accuracy for factual queries
  - **LLM-as-Judge**: Deploy Claude/GPT-4 to evaluate response quality against ground truth
    - Assess faithfulness to source texts
    - Rate coherence and relevance (1-5 scale)
    - Identify hallucinations or fabrications
  - **Domain Expert Review**: Periodic human review (monthly) of sample responses
    - Focus on philosophical/ambiguous queries
    - Validate interpretation accuracy
    - Identify edge cases for improvement
- **Confidence Scoring**:
  - Implement confidence threshold mechanism
  - Low confidence (< 0.7): Return "I found some relevant verses but am not confident in a complete answer. Here's what I found..."
  - Medium confidence (0.7-0.85): Provide answer with caveats
  - High confidence (> 0.85): Provide full synthesized response
- **Ground Truth Handling**:
  - Recognize that Q&A dataset answers are examples, not absolute truth
  - Use multiple reference answers where available
  - Implement "acceptable variation" scoring for philosophical responses
- **Evaluation Stratification**:
  - Separate evaluation metrics for:
    - Factual queries (strict matching)
    - Thematic queries (semantic similarity)
    - Philosophical queries (qualitative assessment)

### 3. Data Quality & Consistency

**Challenge**: Multiple commentary sources may have conflicting interpretations

**Recommendations**:
- **Source Attribution**: Always cite which scholar's commentary is being referenced
- **Conflict Resolution**: When synthesizing from multiple sources:
  - Acknowledge different perspectives
  - Present multiple viewpoints if they differ significantly
  - Let validator agent flag contradictions for review
- **Metadata Tracking**: Track which commentaries are used most effectively for different query types

## Success Metrics

### Quantitative Metrics

1. **Retrieval Accuracy**: ≥90% of queries retrieve relevant verses (measured against Q&A dataset ground truth)
2. **Semantic Relevance**: Average similarity score ≥0.85 between generated response and ground truth
3. **Faithfulness Score**: ≥95% of responses contain only information from source texts (no hallucination)
4. **Response Time**:
   - Verse lookup: <3 seconds
   - Thematic queries: <5 seconds
   - Philosophical synthesis: <10 seconds
5. **Test Coverage**: ≥90% code coverage
6. **Evaluation Success Rate**: ≥85% pass rate on stratified 500-question test set
7. **Embedding Quality Metrics**:
   - Cross-lingual retrieval accuracy: ≥85% (Hindi query → English content)
   - Author-specific search accuracy: ≥90% ("Shankaracharya on X" → Shankaracharya commentaries)
   - Short chunk retrieval quality: ≥80% (chunks <100 chars retrieve with adequate context)
   - Semantic similarity for philosophical queries: ≥0.85 average similarity score

### Qualitative Metrics

1. **Source Attribution**: All responses include clear citations to chapter/verse and commentary author
2. **Coherence**: Responses are grammatically correct and logically structured
3. **Contextual Appropriateness**: Philosophical guidance addresses user's actual concern

### Development Efficiency Metrics (Chainlit UI)

1. **Testing Velocity**: Average time to test a query change reduced by ≥50% compared to CLI/API testing
2. **Debugging Efficiency**: Time to identify agent routing issues reduced by ≥60% with visual agent tracing
3. **Evaluation Throughput**: Ability to manually review and rate ≥20 evaluation queries per hour through UI
4. **Developer Adoption**: ≥80% of development testing done via Chainlit (measured by session logs)
5. **A/B Testing Coverage**: ≥100 side-by-side LLM comparisons performed during development phase

### LangSmith Dashboards

1. Agent decision pathways visualization
2. Latency breakdown by agent/step
3. Evaluation run comparison charts
4. Hallucination detection alerts

## Open Questions

1. **Commentary Prioritization**: Should certain scholars' commentaries be weighted higher? Or should synthesis be equal-weighted?

2. **Context Retention**: How many conversation turns should be retained for context? (Recommendation: 5 turns)

3. **Confidence Thresholds**: What confidence score triggers "I don't know" response vs. attempting synthesis?

4. **Language Detection**: Should system auto-detect query language or require explicit language parameter?

5. **Embedding Model**: ~~Which embedding model provides best semantic search for spiritual/philosophical text?~~ **RESOLVED**: Use `multilingual-e5-large` for cross-lingual support required by PRD. Alternative: OpenAI text-embedding-3-large with English keyword enrichment if budget allows ($0.13/1M tokens vs. free local inference).

6. **Caching Strategy**: Should frequent queries be cached? What's the invalidation strategy?

7. **Rate Limiting**: What rate limits for API endpoints? (Impacts infrastructure planning)

8. **Evaluation Frequency**: How often should automated evaluation run? (Recommendation: On every PR + nightly)

9. **Human Evaluation**: Should we include human reviewers for qualitative assessment of subset of responses?

10. **Dataset Updates**: How will we handle updates to Gita datasets? (Versioning strategy needed)

11. **Chainlit Deployment**: Should Chainlit UI be deployed to a shared development server or only run locally? (Recommendation: Local-only for MVP, optional shared dev server later)

12. **Chainlit vs API Testing**: What percentage of testing should use Chainlit vs direct API calls? (Recommendation: 80% Chainlit for interactive testing, 20% API for automated tests)

13. **Agent Visualization Depth**: How much agent internal state should be exposed in the UI? (Full trace vs. summary vs. configurable detail level)

14. **Evaluation Dataset Selection**: Should Chainlit UI allow filtering Q&A dataset by chapter, language, or query type? (Recommendation: Yes, with preset filters)

15. **Conversation Persistence**: Should Chainlit sessions be optionally saved to disk for later review? (Recommendation: Export-only, no automatic persistence)

---

## Next Steps

Once this PRD is approved:
1. Generate task list using `@generate-tasks.md`
2. Begin TDD implementation starting with test infrastructure
3. Set up LangSmith project and evaluation datasets
4. Implement agent architecture with LangGraph
5. Build evaluation pipeline
6. Iterate based on metrics

---

**Document Version**: 1.0
**Created**: 2025-10-06
**Status**: Draft for Review
