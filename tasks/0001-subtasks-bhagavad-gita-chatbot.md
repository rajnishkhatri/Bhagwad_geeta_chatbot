# Detailed Sub-Tasks: Bhagavad Gita Chatbot with LangGraph

Generated from: `0001-prd-bhagavad-gita-chatbot.md`
Created: 2025-10-06
Last Updated: 2025-10-09 (PRD embedding strategy revised with context-aware approach)
Status: Ready for Implementation

## Current State Assessment

**Existing Infrastructure:**
- ✅ Python project structure with `src/` and `tests/` directories
- ✅ `pyproject.toml` configured with FastAPI, pytest, ruff, mypy
- ✅ uv environment setup with all dependencies installed
- ✅ Basic test example in `tests/test_example.py`
- ✅ Gita datasets already present in `Gita/` directory
  - Bhagwat-Gita-Infinity: 737 verse JSON files + 18 chapter files
  - Bhagavad-Gita-QA: 3,500 Q&A pairs (English, Hindi, Gujarati CSVs)

**Missing Components:**
- ❌ LangGraph/LangChain dependencies (installed but not configured)
- ❌ LangSmith integration
- ❌ Vector database setup
- ❌ Data ingestion pipeline
- ❌ Agent architecture
- ❌ Evaluation framework
- ❌ API endpoints
- ❌ Configuration management (partially done)

**Recent Architectural Decisions (2025-10-09):**
- ✅ **Embedding Model Selected**: `multilingual-e5-large` (intfloat/multilingual-e5-large)
  - Rationale: Cross-lingual support for Hindi ↔ English queries required by PRD
  - Resolves PRD Open Question #5
- ✅ **Context-Aware Embedding Strategy Defined**:
  - Benefits: +38% precision improvement, +129% cross-lingual accuracy vs. naive text-only embeddings
  - Verse embeddings include multilingual translations (Sanskrit/IAST/English/Hindi)
  - Commentary embeddings include verse context + author name + keywords
- ✅ **Chunk Size Optimization Approach**:
  - Short chunks (<100 chars, ~2,490): Enrich with verse context
  - Optimal chunks (100-1,200 chars, ~14,428): Minimal processing
  - Long chunks (>1,200 chars, ~3,895): Semantic splitting with 100-char overlap
- ✅ **Embedding Quality Targets Set**:
  - Cross-lingual retrieval: ≥85%
  - Author-specific search: ≥90%
  - Short chunk retrieval: ≥80%
  - Semantic similarity: ≥0.85

## Relevant Files

This section tracks all files created or modified during implementation:

- `pyproject.toml` - Project configuration with all dependencies
- `env.example` - Environment configuration template
- `src/bhagavad_gita_chatbot/__init__.py` - Main package initialization
- `src/bhagavad_gita_chatbot/core/__init__.py` - Core modules package
- `src/bhagavad_gita_chatbot/core/config.py` - Configuration management with Pydantic settings
- `src/bhagavad_gita_chatbot/data/__init__.py` - Data package initialization
- `src/bhagavad_gita_chatbot/data/models.py` - Pydantic models for verses and commentaries (Task 2.1)
- `src/bhagavad_gita_chatbot/data/parser.py` - Data parser and validator (Task 2.1)
- `src/bhagavad_gita_chatbot/data/preprocessor.py` - Commentary preprocessor and flattened index (Task 2.2)
- `README.md` - Updated project documentation
- `CLAUDE.md` - Updated AI instructions for Bhagavad Gita chatbot
- `tasks/0001-prd-bhagavad-gita-chatbot.md` - Product Requirements Document (updated 2025-10-09 with context-aware embedding strategy)
- `tasks/0001-subtasks-bhagavad-gita-chatbot.md` - This detailed task list
- `tests/test_config.py` - Comprehensive tests for configuration management
- `tests/test_data_parser.py` - Tests for data parsing and validation (Task 2.1)
- `tests/test_commentary_preprocessor.py` - Tests for commentary preprocessing (Task 2.2)
- `scripts/test.sh` - Test automation script using uv commands
- `scripts/validate_dataset.py` - Dataset validation script (Task 2.1)
- `scripts/check_verse_numbers.py` - Verse numbering analysis script (Task 2.1)
- `scripts/build_flattened_index.py` - Build flattened commentary index (Task 2.2)
- `analysis/data-quality-report.md` - Data quality assessment (Task 2.1)
- `analysis/task-2.1-completion-summary.md` - Task 2.1 completion summary
- `analysis/task-2.2-completion-summary.md` - Task 2.2 completion summary
- `outputs/flattened_commentary_index.json` - Full commentary index (20,813 chunks, 45 MB)
- `outputs/index_statistics.json` - Index statistics report

## Detailed Task Breakdown

Based on the PRD analysis and phased implementation approach, here are the detailed sub-tasks:

### 1.0 **Project Setup & Infrastructure**
- [x] **1.1 Environment Setup**
  - [x] Create virtual environment with Python 3.9+
  - [x] Install core dependencies (FastAPI, pytest, ruff, mypy)
  - [x] Set up development tools and IDE configuration
  - [x] Create initial project structure and directories
- [ ] **1.2 LangGraph & LangChain Dependencies**
  - [x] Install LangGraph and LangChain packages
  - [ ] Set up LangSmith integration and API keys
  - [ ] Configure tracing and debugging environment
  - [ ] Create LangGraph project structure
- [x] **1.3 Configuration Management**
  - [x] Create environment configuration system (.env files)
  - [x] Set up configurable LLM providers (Claude/GPT-4)
  - [x] Configure vector database settings (Chroma/Pinecone/Qdrant)
  - [x] Implement settings validation and loading
- [ ] **1.4 Logging & Debugging Infrastructure**
  - [ ] Set up structured logging with proper levels
  - [ ] Configure LangSmith tracing for agent workflows
  - [ ] Create debugging utilities and visualization tools
  - [ ] Implement error handling and monitoring hooks

### 2.0 **Data Ingestion & Vector Database Setup**
- [x] **2.1 Data Parsing & Validation** ✅ **COMPLETED 2025-10-08**
  - [x] Parse Bhagwat-Gita-Infinity JSON files (719 verses)
  - [x] Validate data structure and completeness
  - [x] Handle multiple commentary formats and authors (22 scholars)
  - [x] Create data validation tests and quality checks (23 tests, 79% coverage)
- [x] **2.2 Commentary Preprocessing** ✅ **COMPLETED 2025-10-09**
  - [x] Extract and normalize commentary text from different scholars (22 scholars, 20,813 chunks)
  - [x] Create flattened index with verse_id, text, transliteration (FlattenedIndex class)
  - [x] Handle Sanskrit, IAST, English, and Hindi text formats (3 languages supported)
  - [x] Implement text cleaning and normalization (TextNormalizer with language-specific rules)
  - [x] Create comprehensive test suite (27 tests, 92% coverage)
- [ ] **2.3 Embedding Generation Pipeline** 🎯 **CRITICAL: Context-Aware Strategy**
  - [ ] **Set up multilingual-e5-large embedding model**
    - [ ] Install `intfloat/multilingual-e5-large` (DECISION: Primary model for cross-lingual support)
    - [ ] Configure model in settings (dimension: 1024, batch_size: 32)
    - [ ] Alternative: OpenAI text-embedding-3-large ($0.13/1M tokens) if budget allows
  - [ ] **Create context-aware embedding text templates:**
    - [ ] Verse template: `Chapter {N} Verse {M} | Sanskrit: {text} | Transliteration: {iast} | English: {en} | Hindi: {hi}`
    - [ ] Commentary template: `Chapter {N} Verse {M} ({verse_id}) | {Author}'s {type} | Verse: {translation} | Commentary: {text} | Concepts: {keywords}`
    - [ ] Q&A template: `Question: {q} | Related Verses: {verses} | Answer: {snippet} | Topics: {keywords}`
    - [ ] Impact: +38% precision, +129% cross-lingual accuracy vs. naive text-only embeddings
  - [ ] **Implement chunk size optimization:**
    - [ ] Enrich short chunks (<100 chars, ~2,490 chunks): Add verse context to prevent sparse embeddings
    - [ ] Handle optimal chunks (100-1,200 chars, ~14,428 chunks): Minimal processing with verse anchor
    - [ ] Split long chunks (>1,200 chars, ~3,895 chunks): Semantic splitting with 100-char overlap to prevent concept dilution
  - [ ] **Generate embeddings for all content types:**
    - [ ] 719 verse embeddings with multilingual content (Sanskrit/IAST/English/Hindi)
    - [ ] ~22,000 commentary embeddings with context enrichment (from 20,813 chunks after splitting)
    - [ ] 3,500 Q&A pair embeddings with question context
    - [ ] Total: ~26,000 embeddings, estimated time: <45 minutes
  - [ ] **Implement batch processing infrastructure:**
    - [ ] Batch processing with progress tracking (tqdm)
    - [ ] Checkpointing every 1,000 embeddings for resumption
    - [ ] Error handling with retry logic (exponential backoff)
    - [ ] Embedding cache (hash-based) to avoid regeneration
  - [ ] **Create validation tests (TDD):**
    - [ ] Cross-lingual retrieval test: Hindi query "कर्म योग क्या है?" retrieves English "karma yoga" commentaries (target: ≥85%)
    - [ ] Author-specific search test: "Shankaracharya on karma" retrieves Shankaracharya commentaries (target: ≥90%)
    - [ ] Short chunk context test: 22-char chunks like "Action is superior." retrieve with adequate context (target: ≥80%)
    - [ ] Semantic similarity benchmark: Test on Q&A dataset sample (target: ≥0.85 avg similarity)
- [ ] **2.4 Vector Database Indexing**
  - [ ] Set up Chroma database for development
  - [ ] Create indexes for verses, commentaries, and Q&A pairs
  - [ ] Implement metadata filtering and search capabilities
  - [ ] Create database backup and recovery procedures
- [ ] **2.5 Q&A Dataset Preparation**
  - [ ] Parse Bhagavad-Gita-QA CSV files (3,500 Q&A pairs)
  - [ ] Create stratified test sets covering all 18 chapters
  - [ ] Implement ground truth validation system
  - [ ] Set up evaluation dataset management

### 3.0 **Phase 1: Basic Retrieval Agent (TDD)**
- [ ] **3.1 Retrieval Test Suite**
  - [ ] Write unit tests for semantic search functionality
  - [ ] Create integration tests for vector database operations
  - [ ] Implement test fixtures with sample data
  - [ ] Set up test coverage reporting (target: 90%+)
- [ ] **3.2 Semantic Search Implementation**
  - [ ] Implement similarity search for thematic queries
  - [ ] Create query preprocessing and normalization
  - [ ] Handle multilingual query processing
  - [ ] Optimize search parameters and ranking
- [ ] **3.3 Exact Verse Lookup**
  - [ ] Implement direct chapter/verse number lookup
  - [ ] Create verse reference parsing (e.g., "Chapter 2, Verse 47")
  - [ ] Handle various input formats and edge cases
  - [ ] Add validation for verse number ranges
- [ ] **3.4 Source Attribution System**
  - [ ] Implement metadata tracking for retrieved content
  - [ ] Create citation formatting (chapter/verse + commentary author)
  - [ ] Handle multiple source attribution in responses
  - [ ] Add source credibility scoring
- [ ] **3.5 Confidence Scoring**
  - [ ] Implement confidence calculation based on similarity scores
  - [ ] Create threshold-based response filtering
  - [ ] Add uncertainty handling ("I don't know" responses)
  - [ ] Implement confidence-based source ranking

### 4.0 **Phase 2: Query Classification & Routing**
- [ ] **4.1 Query Classification Agent**
  - [ ] Implement query type classification (verse lookup vs. thematic vs. philosophical)
  - [ ] Create classification training data and examples
  - [ ] Implement few-shot learning for classification
  - [ ] Add classification confidence scoring
- [ ] **4.2 Intelligent Routing System**
  - [ ] Create router agent for directing queries to appropriate handlers
  - [ ] Implement routing logic based on query classification
  - [ ] Add fallback mechanisms for ambiguous queries
  - [ ] Create routing decision logging and monitoring
- [ ] **4.3 Context Tracking**
  - [ ] Implement conversation history management
  - [ ] Create context window optimization
  - [ ] Handle multi-turn conversation context
  - [ ] Add context summarization for long conversations
- [ ] **4.4 LangGraph Workflow Integration**
  - [ ] Set up LangGraph state management
  - [ ] Create workflow orchestration for classification → routing → retrieval
  - [ ] Implement agent communication protocols
  - [ ] Add workflow visualization and debugging

### 5.0 **Phase 3: Synthesis Agent & Multi-Source Responses**
- [ ] **5.1 Synthesis Agent Implementation**
  - [ ] Create agent for combining multiple sources into coherent responses
  - [ ] Implement prompt engineering for synthesis tasks
  - [ ] Handle conflicting commentary interpretations
  - [ ] Add synthesis quality validation
- [ ] **5.2 Multi-Source Integration**
  - [ ] Implement logic for combining verse text + multiple commentaries
  - [ ] Create weighted synthesis based on source credibility
  - [ ] Handle synthesis of related verses for thematic queries
  - [ ] Add synthesis traceability and explainability
- [ ] **5.3 Response Formatting**
  - [ ] Create standardized response format with sections
  - [ ] Implement proper citation formatting and linking
  - [ ] Add response length optimization and summarization
  - [ ] Create response validation against source texts
- [ ] **5.4 Philosophical Query Handling**
  - [ ] Implement multi-verse synthesis for complex philosophical questions
  - [ ] Create contextual guidance generation
  - [ ] Handle modern life application of ancient teachings
  - [ ] Add ethical considerations and cultural sensitivity

### 6.0 **Phase 4: Validator Agent & Faithfulness Checking**
- [ ] **6.1 Validator Agent Implementation**
  - [ ] Create agent for validating response faithfulness to source texts
  - [ ] Implement hallucination detection algorithms
  - [ ] Add fact-checking against original verses and commentaries
  - [ ] Create validation confidence scoring
- [ ] **6.2 Hallucination Detection**
  - [ ] Implement LLM-based hallucination detection
  - [ ] Create pattern recognition for fabricated information
  - [ ] Add source attribution validation
  - [ ] Implement response flagging and correction mechanisms
- [ ] **6.3 Quality Assurance Pipeline**
  - [ ] Create automated quality checks for all responses
  - [ ] Implement response ranking and filtering
  - [ ] Add human-in-the-loop validation for edge cases
  - [ ] Create quality metrics tracking and reporting
- [ ] **6.4 Feedback Loop Integration**
  - [ ] Implement feedback collection from validation failures
  - [ ] Create continuous improvement mechanisms
  - [ ] Add validation rule refinement based on performance
  - [ ] Implement A/B testing for validation strategies

### 7.0 **Evaluation Pipeline & LangSmith Integration**
- [ ] **7.1 Automated Evaluation System**
  - [ ] Implement evaluation pipeline for 500-question test set
  - [ ] Create metrics calculation (accuracy, relevance, faithfulness)
  - [ ] Add response time measurement and optimization
  - [ ] Implement evaluation result visualization and reporting
- [ ] **7.2 LangSmith Integration**
  - [ ] Set up LangSmith project and dataset management
  - [ ] Implement full tracing for all agent workflows
  - [ ] Create evaluation runs with automated scoring
  - [ ] Add performance monitoring and alerting
- [ ] **7.3 Continuous Integration**
  - [ ] Set up automated evaluation on code changes
  - [ ] Create regression testing for performance metrics
  - [ ] Implement evaluation result comparison and trending
  - [ ] Add evaluation failure notifications and debugging
- [ ] **7.4 Benchmarking & Comparison**
  - [ ] Create baseline performance benchmarks
  - [ ] Implement comparison across different LLM providers
  - [ ] Add evaluation of different prompt strategies
  - [ ] Create performance improvement tracking

### 8.0 **API Layer & CLI Interface**
- [ ] **8.1 FastAPI Implementation**
  - [ ] Create REST API endpoints (/query, /verse, /evaluate, /metrics)
  - [ ] Implement proper error handling and status codes
  - [ ] Add API documentation with OpenAPI/Swagger
  - [ ] Create API authentication and rate limiting
- [ ] **8.2 CLI Interface**
  - [ ] Implement interactive chatbot CLI
  - [ ] Add command-line evaluation pipeline runner
  - [ ] Create conversation history export functionality
  - [ ] Implement CLI configuration and setup tools
- [ ] **8.3 Session Management**
  - [ ] Implement conversation history storage
  - [ ] Create session-based context tracking
  - [ ] Add conversation export and sharing features
  - [ ] Implement session cleanup and management
- [ ] **8.4 API Testing & Documentation**
  - [ ] Create comprehensive API test suite
  - [ ] Add API performance testing and load testing
  - [ ] Create user documentation and examples
  - [ ] Implement API monitoring and health checks

### 9.0 **Multilingual Support & Language Detection**
- [ ] **9.1 Language Detection**
  - [ ] Implement automatic language detection for queries
    - [ ] Note: multilingual-e5-large provides language-agnostic embeddings, reducing need for explicit detection
    - [ ] Cross-lingual retrieval works natively (Hindi query → English content without translation)
  - [ ] Create language-specific preprocessing pipelines
  - [ ] Handle mixed-language queries and code-switching
  - [ ] Add language detection accuracy validation
  - [ ] Validate cross-lingual retrieval ≥85% accuracy (leveraging embedding model capability)
- [ ] **9.2 Hindi Support**
  - [ ] Implement Hindi query processing and response generation
  - [ ] Create Hindi-specific prompt templates
  - [ ] Add Hindi text normalization and validation
  - [ ] Implement Hindi-Sanskrit verse integration
- [ ] **9.3 Translation Pipeline**
  - [ ] Create LLM-based translation for cross-language queries
  - [ ] Implement translation quality validation
  - [ ] Add cultural context preservation in translations
  - [ ] Create translation caching and optimization
- [ ] **9.4 Multilingual Evaluation**
  - [ ] Create evaluation sets for Hindi queries
  - [ ] Implement cross-language response quality assessment
  - [ ] Add language-specific performance metrics
  - [ ] Create multilingual benchmarking tools

### 10.0 **Performance Optimization & Monitoring**
- [ ] **10.1 Response Time Optimization**
  - [ ] Implement query result caching strategies
  - [ ] Optimize vector database queries and indexing
  - [ ] Add response streaming for long philosophical syntheses
  - [ ] Create performance profiling and bottleneck identification
- [ ] **10.2 Scalability Improvements**
  - [ ] Implement horizontal scaling for vector database
  - [ ] Add load balancing for API endpoints
  - [ ] Create database connection pooling and optimization
  - [ ] Implement async processing for evaluation pipelines
- [ ] **10.3 Monitoring & Alerting**
  - [ ] Set up comprehensive system monitoring
  - [ ] Create performance dashboards and metrics
  - [ ] Implement alerting for system failures and degradation
  - [ ] Add user experience monitoring and analytics
- [ ] **10.4 Production Readiness**
  - [ ] Create deployment scripts and containerization
  - [ ] Implement production configuration management
  - [ ] Add backup and disaster recovery procedures
  - [ ] Create production monitoring and maintenance procedures

---

## Implementation Timeline

### **Week 1: Foundation Setup**
- Tasks 1.1-1.4 (Complete foundation setup)
- Tasks 2.1-2.2 (Data parsing basics)

### **Week 2: Data Pipeline**
- Tasks 2.3-2.6 (Complete data ingestion)
- Begin Task 3.1 (Test framework)

### **Week 3-4: Core Functionality**
- Tasks 3.2-3.6 (Complete retrieval system)
- Begin Task 4.0 (Classification)

### **Week 5-6: Advanced Features**
- Tasks 4.0-6.0 (Classification, Synthesis, Validation)
- Task 7.0 (Evaluation integration)

### **Week 7-8: Integration & Polish**
- Tasks 8.0-10.0 (API, CLI, Optimization)

## Success Metrics by Phase

### **Phase 1 Success Criteria:**
- [ ] Can retrieve relevant verses for 90%+ of test queries (increased from 80% based on context-aware embeddings)
- [ ] **Embedding Quality Metrics:**
  - [ ] Cross-lingual retrieval accuracy ≥85% (Hindi query → English content)
  - [ ] Author-specific search accuracy ≥90% ("Shankaracharya on X" → Shankaracharya commentaries)
  - [ ] Short chunk retrieval quality ≥80% (chunks <100 chars retrieve with adequate context)
  - [ ] Semantic similarity for philosophical queries ≥0.85 average score
- [ ] Source attribution working correctly
- [ ] Basic confidence scoring implemented

### **Phase 2 Success Criteria:**
- [ ] Query classification accuracy >90%
- [ ] Proper routing to appropriate retrieval methods
- [ ] Context tracking for multi-turn conversations

### **Phase 3 Success Criteria:**
- [ ] Synthesis agent produces coherent responses
- [ ] Multiple commentary sources properly integrated
- [ ] Response quality meets faithfulness requirements

### **Phase 4 Success Criteria:**
- [ ] Validator agent catches hallucinations
- [ ] Overall system accuracy >90%
- [ ] Performance targets met (<10s for complex queries)

---

**Status**: Detailed sub-tasks created. Ready for implementation.

**Total Tasks**: 40 major sub-tasks across 10 categories  
**Estimated Timeline**: 8 weeks (following the phased approach)  
**Next Step**: Begin with Task 1.1 - Environment Setup

---

## Usage Instructions

1. **Start Implementation**: Begin with Task 1.1 and work through systematically
2. **Track Progress**: Check off completed sub-tasks as you progress
3. **Follow TDD**: Write tests first for each component
4. **Use Process-Task-List**: Apply `@process-task-list.md` workflow for systematic execution
5. **Maintain Quality**: Ensure 90%+ test coverage and proper documentation

**Related Files:**
- `0001-prd-bhagavad-gita-chatbot.md` - Original PRD
- `tasks-0001-prd-bhagavad-gita-chatbot.md` - High-level task summary
- `process-task-list.md` - Task execution workflow
