# Data Ingestion & Vector Database Setup Workflow

## Overview
This document describes the LangGraph workflow for ingesting Bhagavad Gita data and setting up the vector database for semantic search.

## Data Flow Architecture

```mermaid
graph TB
    Start([Start Data Ingestion]) --> LoadJSON[Load JSON Files]

    subgraph "Data Source Layer"
        LoadJSON --> GitaInfinity[Bhagwat-Gita-Infinity<br/>737 verse JSON files]
        LoadJSON --> GitaQA[Bhagavad-Gita-QA<br/>3,500 Q&A CSV files]
    end

    subgraph "Parsing & Validation Layer"
        GitaInfinity --> ParseVerses[Parse Verse JSON]
        GitaInfinity --> ParseChapters[Parse Chapter Metadata]
        GitaQA --> ParseQA[Parse Q&A CSV]

        ParseVerses --> ValidateVerses{Validate Structure}
        ParseChapters --> ValidateChapters{Validate Metadata}
        ParseQA --> ValidateQA{Validate Q&A Format}

        ValidateVerses -->|Valid| ExtractVerses[Extract Verse Data]
        ValidateVerses -->|Invalid| LogError1[Log Error & Skip]

        ValidateChapters -->|Valid| ExtractChapters[Extract Chapter Data]
        ValidateChapters -->|Invalid| LogError2[Log Error & Skip]

        ValidateQA -->|Valid| ExtractQA[Extract Q&A Pairs]
        ValidateQA -->|Invalid| LogError3[Log Error & Skip]
    end

    subgraph "Preprocessing Layer"
        ExtractVerses --> CleanText[Clean & Normalize Text]
        ExtractChapters --> AddMetadata[Add Metadata]
        ExtractQA --> CleanQA[Clean Q&A Text]

        CleanText --> CreateChunks[Create Document Chunks]
        AddMetadata --> CreateChunks
        CleanQA --> CreateQAChunks[Create Q&A Chunks]

        CreateChunks --> ChunkDecision{Chunk Type?}
        ChunkDecision -->|Verse Text| VerseChunk[Verse + Transliteration]
        ChunkDecision -->|Commentary| CommentaryChunk[Commentary by Author]

        VerseChunk --> ChunkStore[(Chunk Store)]
        CommentaryChunk --> ChunkStore
        CreateQAChunks --> ChunkStore
    end

    subgraph "Embedding Generation Layer"
        ChunkStore --> BatchChunks[Batch Chunks<br/>Size: 100]
        BatchChunks --> EmbedModel{Embedding Model}

        EmbedModel -->|OpenAI| OpenAIEmbed[text-embedding-3-large<br/>Dimensions: 3072]
        EmbedModel -->|Sentence-Transformers| STEmbed[all-MiniLM-L6-v2<br/>Dimensions: 384]

        OpenAIEmbed --> GenerateEmbeddings[Generate Embeddings]
        STEmbed --> GenerateEmbeddings

        GenerateEmbeddings --> EmbeddingStore[(Embedding Store)]
    end

    subgraph "Vector Database Layer"
        EmbeddingStore --> VectorDBChoice{Vector DB Provider}

        VectorDBChoice -->|Development| Chroma[ChromaDB<br/>Local Persistent]
        VectorDBChoice -->|Production| Pinecone[Pinecone<br/>Cloud Hosted]
        VectorDBChoice -->|Alternative| Qdrant[Qdrant<br/>Self-Hosted]

        Chroma --> CreateCollections[Create Collections]
        Pinecone --> CreateCollections
        Qdrant --> CreateCollections

        CreateCollections --> CollectionTypes[Collection Types]

        CollectionTypes --> VerseCollection[verses<br/>Verse text + transliteration]
        CollectionTypes --> CommentaryCollection[commentaries<br/>Scholar commentaries]
        CollectionTypes --> QACollection[qa_pairs<br/>Evaluation dataset]

        VerseCollection --> IndexData[Index with Metadata]
        CommentaryCollection --> IndexData
        QACollection --> IndexData

        IndexData --> AddMetadataFields[Add Metadata Fields]
    end

    subgraph "Metadata Schema"
        AddMetadataFields --> VerseMetadata[Verse Metadata:<br/>chapter, verse, author,<br/>language, type]
        AddMetadataFields --> CommentaryMetadata[Commentary Metadata:<br/>scholar, verse_id,<br/>language, source]
        AddMetadataFields --> QAMetadata[Q&A Metadata:<br/>chapter, verse,<br/>question_type, language]
    end

    subgraph "Quality Assurance Layer"
        VerseMetadata --> RunTests[Run Validation Tests]
        CommentaryMetadata --> RunTests
        QAMetadata --> RunTests

        RunTests --> CheckCoverage{Coverage Check}
        CheckCoverage -->|< 737 verses| ReportMissing[Report Missing Verses]
        CheckCoverage -->|= 737 verses| ValidateEmbeddings[Validate Embeddings]

        ValidateEmbeddings --> SimilarityTest[Similarity Test<br/>Known verse pairs]
        SimilarityTest --> BackupDB[Backup Database]
    end

    BackupDB --> Complete([Ingestion Complete])

    LogError1 --> ErrorReport[Error Report]
    LogError2 --> ErrorReport
    LogError3 --> ErrorReport
    ErrorReport --> ReviewErrors{Review Required?}
    ReviewErrors -->|Yes| ManualReview[Manual Review]
    ReviewErrors -->|No| Complete

    style Start fill:#e1f5e1
    style Complete fill:#e1f5e1
    style ChunkStore fill:#fff4e1
    style EmbeddingStore fill:#fff4e1
    style Chroma fill:#e1f0ff
    style Pinecone fill:#e1f0ff
    style Qdrant fill:#e1f0ff
    style RunTests fill:#ffe1e1
    style BackupDB fill:#f0e1ff
```

## LangGraph State Machine

```mermaid
stateDiagram-v2
    [*] --> InitializeIngestion

    InitializeIngestion --> LoadDataSources
    LoadDataSources --> ParseData

    state ParseData {
        [*] --> ParseJSON
        ParseJSON --> ValidateSchema
        ValidateSchema --> ExtractFields
        ExtractFields --> [*]
    }

    ParseData --> PreprocessData

    state PreprocessData {
        [*] --> CleanText
        CleanText --> CreateChunks
        CreateChunks --> ApplyMetadata
        ApplyMetadata --> [*]
    }

    PreprocessData --> GenerateEmbeddings

    state GenerateEmbeddings {
        [*] --> BatchDocuments
        BatchDocuments --> CallEmbeddingAPI
        CallEmbeddingAPI --> ProcessBatch
        ProcessBatch --> [*]
    }

    GenerateEmbeddings --> IndexVectorDB

    state IndexVectorDB {
        [*] --> SelectProvider
        SelectProvider --> CreateCollection
        CreateCollection --> InsertVectors
        InsertVectors --> AddMetadata
        AddMetadata --> [*]
    }

    IndexVectorDB --> ValidateIngestion

    state ValidateIngestion {
        [*] --> CountDocuments
        CountDocuments --> TestSimilarity
        TestSimilarity --> VerifyCoverage
        VerifyCoverage --> [*]
    }

    ValidateIngestion --> CheckSuccess
    CheckSuccess --> BackupData: Success
    CheckSuccess --> HandleErrors: Failure

    HandleErrors --> ReviewErrors
    ReviewErrors --> RetryIngestion
    RetryIngestion --> LoadDataSources

    BackupData --> [*]
```

## LangGraph Agent Workflow

```mermaid
graph LR
    subgraph "Ingestion Agent"
        A[Agent: DataIngestionOrchestrator] --> B[State: IngestionState]
        B --> C{Decision Node}

        C -->|Parse| D[Tool: JSONParser]
        C -->|Validate| E[Tool: SchemaValidator]
        C -->|Chunk| F[Tool: DocumentChunker]
        C -->|Embed| G[Tool: EmbeddingGenerator]
        C -->|Index| H[Tool: VectorDBIndexer]

        D --> I[Update State]
        E --> I
        F --> I
        G --> I
        H --> I

        I --> J{Complete?}
        J -->|No| C
        J -->|Yes| K[Final State]
    end

    style A fill:#e1f5e1
    style K fill:#e1f5e1
    style B fill:#fff4e1
    style C fill:#ffe1e1
```

## Data Flow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Orchestrator
    participant Parser
    participant Chunker
    participant Embedder
    participant VectorDB
    participant Validator

    User->>Orchestrator: Start Ingestion
    Orchestrator->>Parser: Load JSON Files (737 verses)
    Parser->>Parser: Parse & Validate
    Parser-->>Orchestrator: Parsed Documents (verses + commentaries)

    Orchestrator->>Chunker: Create Chunks
    Chunker->>Chunker: Split by type (verse/commentary)
    Chunker->>Chunker: Add metadata (chapter, verse, author)
    Chunker-->>Orchestrator: Document Chunks (~2500)

    Orchestrator->>Embedder: Generate Embeddings
    Embedder->>Embedder: Batch process (100 chunks)
    Embedder->>Embedder: Call embedding API
    Embedder-->>Orchestrator: Embedding Vectors

    Orchestrator->>VectorDB: Index Vectors
    VectorDB->>VectorDB: Create collections
    VectorDB->>VectorDB: Insert vectors with metadata
    VectorDB-->>Orchestrator: Indexing Complete

    Orchestrator->>Validator: Validate Ingestion
    Validator->>VectorDB: Query sample verses
    VectorDB-->>Validator: Results
    Validator->>Validator: Check coverage (737/737)
    Validator-->>Orchestrator: Validation Report

    Orchestrator-->>User: Ingestion Complete ✓
```

## Implementation Notes

### State Schema
```python
from typing import TypedDict, List, Dict, Literal

class IngestionState(TypedDict):
    """State for data ingestion workflow."""
    status: Literal["loading", "parsing", "chunking", "embedding", "indexing", "validating", "complete"]
    total_verses: int
    processed_verses: int
    total_chunks: int
    processed_chunks: int
    errors: List[Dict]
    metadata: Dict
    current_batch: List[Dict]
```

### LangGraph Nodes
1. **LoadNode**: Load JSON files from disk
2. **ParseNode**: Parse and validate JSON structure
3. **ChunkNode**: Create document chunks
4. **EmbedNode**: Generate embeddings
5. **IndexNode**: Insert into vector DB
6. **ValidateNode**: Quality checks

### Error Handling
- **Retry Logic**: 3 attempts with exponential backoff
- **Partial Success**: Continue processing valid data, log errors
- **Rollback**: On critical failure, restore from backup

### Performance Targets
- **Parsing**: <5 seconds for 737 verses
- **Embedding**: ~30 seconds (with batching)
- **Indexing**: ~10 seconds (ChromaDB local)
- **Total Time**: <2 minutes for full ingestion

---

**Document Version**: 1.0
**Created**: 2025-10-06
**Related**: Task 2.0 in `0001-subtasks-bhagavad-gita-chatbot.md`
