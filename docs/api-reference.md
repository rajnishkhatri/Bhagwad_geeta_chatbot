# API Reference - Bhagavad Gita Chatbot

Comprehensive API documentation for all modules in the Bhagavad Gita Chatbot project.

**Last Updated**: 2025-10-11

---

## Table of Contents

- [Agents Module](#agents-module)
- [Embeddings Module](#embeddings-module)
- [Vector DB Module](#vector-db-module)
- [Evaluation Module](#evaluation-module)
- [Core Module](#core-module)
- [Data Module](#data-module)

---

## Agents Module

**Location**: `src/bhagavad_gita_chatbot/agents/`

Multi-agent orchestration for intelligent query handling using LangGraph architecture.

### QueryClassifier

```python
from bhagavad_gita_chatbot.agents import QueryClassifier
```

Classifies user queries into three categories: `verse_lookup`, `thematic`, or `philosophical`.

**Features**:
- Two-stage classification: fast regex patterns + LLM fallback
- Validated on 10,500 Q&A pairs
- Performance: <100ms (regex), <2s (LLM fallback)

#### Constructor

```python
QueryClassifier(
    llm: Optional[ChatAnthropic] = None,
    confidence_threshold: float = 0.7
)
```

**Parameters**:
- `llm`: LLM for fallback classification. Uses default from config if `None`.
- `confidence_threshold`: Minimum confidence for regex classification (0.0-1.0).

**Example**:
```python
classifier = QueryClassifier(confidence_threshold=0.75)
```

#### Methods

##### `classify(query: str, use_llm_fallback: bool = True) -> QueryClassification`

Classify a query using regex first, then LLM if confidence is low.

**Parameters**:
- `query`: User query text
- `use_llm_fallback`: Whether to use LLM for low-confidence results

**Returns**: `QueryClassification` with `query_type`, `confidence`, `reasoning`, `patterns_matched`

**Example**:
```python
result = classifier.classify("Show me chapter 2 verse 47")
# result.query_type = "verse_lookup"
# result.confidence = 1.0
# result.reasoning = "Query matches verse lookup pattern: chapter\\s+\\d+.*verse\\s+\\d+"
```

##### `classify_regex(query: str) -> QueryClassification`

Fast regex-based classification using pattern matching.

**Returns**: Classification based on matched patterns with confidence scoring:
- `1.0`: Exact verse references (e.g., "BG 2.47")
- `0.9`: Pattern-matched verse lookups
- `0.85`: Philosophical queries
- `0.8`: Thematic queries
- `0.5`: No pattern matched (default to thematic)

##### `classify_llm(query: str) -> QueryClassification`

LLM-based classification with structured output using Claude/GPT-4.

**Returns**: Classification from LLM with reasoning

**Example**:
```python
# For ambiguous queries
result = classifier.classify_llm("Tell me about doing my duty without attachment")
# result.query_type = "philosophical" or "thematic" (depends on LLM interpretation)
```

---

### QueryClassification

```python
from bhagavad_gita_chatbot.agents import QueryClassification
```

Pydantic model for structured classification results.

**Fields**:
- `query_type`: Literal["verse_lookup", "thematic", "philosophical"]
- `confidence`: float (0.0-1.0) - Classification confidence score
- `reasoning`: str - Explanation for classification decision
- `patterns_matched`: List[str] - Regex patterns matched (empty for LLM)

**Example**:
```python
classification = QueryClassification(
    query_type="verse_lookup",
    confidence=0.95,
    reasoning="Query contains explicit chapter and verse reference",
    patterns_matched=["chapter\\s+\\d+.*verse\\s+\\d+"]
)
```

---

## Embeddings Module

**Location**: `src/bhagavad_gita_chatbot/embeddings/`

Context-aware embedding generation optimized for Bhagavad Gita content.

### Embedder (Abstract Base Class)

```python
from bhagavad_gita_chatbot.embeddings import Embedder
```

Abstract interface for embedding generation.

#### Methods

##### `embed(text: str) -> List[float]`

Generate embedding vector for text.

**Parameters**:
- `text`: Input text

**Returns**: List of float values (embedding vector)

##### `embed_batch(texts: List[str]) -> List[List[float]]`

Generate embeddings for multiple texts efficiently.

**Parameters**:
- `texts`: List of input texts

**Returns**: List of embedding vectors

---

### SentenceTransformerEmbedder

```python
from bhagavad_gita_chatbot.embeddings import SentenceTransformerEmbedder
```

Sentence Transformer implementation optimized for multilingual content.

**Default Model**: `sentence-transformers/multilingual-e5-large` (768 dimensions)

**Benefits**:
- +129% accuracy for Hindi queries
- +38% precision with context-aware templates
- Efficient batch processing with caching

#### Constructor

```python
SentenceTransformerEmbedder(
    model_name: str = "sentence-transformers/multilingual-e5-large",
    cache_dir: Optional[str] = None,
    device: str = "cpu"
)
```

**Parameters**:
- `model_name`: HuggingFace model identifier
- `cache_dir`: Directory for model caching
- `device`: Device for computation ("cpu", "cuda", "mps")

**Example**:
```python
embedder = SentenceTransformerEmbedder(device="mps")  # Use Apple Silicon GPU
vector = embedder.embed("What is karma yoga?")
```

---

### EmbeddingChunk

```python
from bhagavad_gita_chatbot.embeddings import EmbeddingChunk
```

Pydantic model representing a chunk of text to be embedded.

**Fields**:
- `chunk_id`: str - Unique identifier
- `text`: str - Text content
- `metadata`: Dict[str, Any] - Associated metadata (verse_id, chapter, type, etc.)
- `content_type`: Literal["verse", "commentary", "qa"] - Content category

---

### EmbeddingResult

```python
from bhagavad_gita_chatbot.embeddings import EmbeddingResult
```

Result of embedding generation.

**Fields**:
- `chunk_id`: str - Identifier from EmbeddingChunk
- `embedding`: List[float] - Generated embedding vector
- `dimension`: int - Vector dimensionality (e.g., 768)
- `model`: str - Model used for generation
- `metadata`: Dict[str, Any] - Original metadata

---

## Vector DB Module

**Location**: `src/bhagavad_gita_chatbot/vector_db/`

Vector database interfaces for semantic search and retrieval.

### VectorDBBackup

```python
from bhagavad_gita_chatbot.vector_db import VectorDBBackup
```

Backup and recovery system for vector databases.

**Supported Formats**: tar.gz archives with metadata

#### Methods

##### `create_backup(db_path: str, backup_dir: str) -> BackupInfo`

Create a backup of the vector database.

**Parameters**:
- `db_path`: Path to database directory
- `backup_dir`: Directory to store backup

**Returns**: `BackupInfo` with backup metadata

**Example**:
```python
backup = VectorDBBackup()
info = backup.create_backup(
    db_path="./data/chroma_db",
    backup_dir="./backups"
)
print(f"Backup created: {info.backup_path}")
```

##### `restore_backup(backup_path: str, restore_path: str) -> bool`

Restore a database from backup.

**Parameters**:
- `backup_path`: Path to backup archive
- `restore_path`: Destination for restored database

**Returns**: `True` if successful

---

### SearchQuery

```python
from bhagavad_gita_chatbot.vector_db import SearchQuery
```

Query model for semantic search.

**Fields**:
- `query_text`: str - Query text
- `top_k`: int - Number of results to return (default: 5)
- `filters`: Optional[Dict[str, Any]] - Metadata filters
- `score_threshold`: Optional[float] - Minimum similarity score

**Example**:
```python
query = SearchQuery(
    query_text="What is karma yoga?",
    top_k=10,
    filters={"chapter": 3},
    score_threshold=0.7
)
```

---

### SearchResult

```python
from bhagavad_gita_chatbot.vector_db import SearchResult
```

Result from semantic search.

**Fields**:
- `chunk_id`: str - Identifier of matched chunk
- `text`: str - Matched text content
- `score`: float - Similarity score (0.0-1.0)
- `metadata`: Dict[str, Any] - Associated metadata
- `distance`: float - Distance metric from query

---

### BackupInfo

```python
from bhagavad_gita_chatbot.vector_db import BackupInfo
```

Metadata for database backups.

**Fields**:
- `backup_path`: str - Path to backup archive
- `timestamp`: str - ISO 8601 timestamp
- `db_size_mb`: float - Original database size
- `backup_size_mb`: float - Compressed backup size
- `num_records`: int - Number of records backed up
- `checksum`: str - SHA-256 checksum

---

## Evaluation Module

**Location**: `src/bhagavad_gita_chatbot/evaluation/`

Comprehensive evaluation pipeline with LangSmith integration.

### DatasetManager

```python
from bhagavad_gita_chatbot.evaluation import DatasetManager
```

LangSmith dataset creation and management.

#### Methods

##### `create_dataset(dataset_name: str, description: str = "") -> str`

Create a new LangSmith dataset.

**Returns**: Dataset ID

**Example**:
```python
manager = DatasetManager()
dataset_id = manager.create_dataset(
    dataset_name="verse-lookup-tests",
    description="Test cases for verse lookup queries"
)
```

##### `add_example(dataset_name: str, test_case: TaskTestCase) -> None`

Add a test case to a dataset.

**Parameters**:
- `dataset_name`: Name of dataset
- `test_case`: TaskTestCase with inputs and expected outputs

##### `list_datasets() -> List[Dict[str, Any]]`

List all available datasets.

**Returns**: List of dataset metadata dictionaries

##### `get_dataset_examples(dataset_name: str) -> List[Dict[str, Any]]`

Retrieve all examples from a dataset.

---

### QAParser

```python
from bhagavad_gita_chatbot.evaluation import QAParser
```

Parser for Bhagavad Gita Q&A dataset (3,500 pairs).

#### Methods

##### `parse(file_path: str) -> QADataset`

Parse Q&A dataset file.

**Parameters**:
- `file_path`: Path to Q&A JSON file

**Returns**: `QADataset` with parsed Q&A pairs

**Example**:
```python
parser = QAParser()
dataset = parser.parse("Gita/Bhagavad-Gita-QA/english_qa.json")
print(f"Loaded {len(dataset.pairs)} Q&A pairs")
```

---

### StratifiedSplitter

```python
from bhagavad_gita_chatbot.evaluation import StratifiedSplitter
```

Create stratified train/test splits maintaining category proportions.

#### Methods

##### `split(dataset: QADataset, test_size: float = 0.2, stratify_by: str = "category") -> Tuple[QADataset, QADataset]`

Create stratified split.

**Parameters**:
- `dataset`: Dataset to split
- `test_size`: Proportion for test set (0.0-1.0)
- `stratify_by`: Field to stratify by

**Returns**: Tuple of (train_dataset, test_dataset)

**Example**:
```python
splitter = StratifiedSplitter()
train, test = splitter.split(dataset, test_size=0.2, stratify_by="query_type")
```

---

### GroundTruthValidator

```python
from bhagavad_gita_chatbot.evaluation import GroundTruthValidator
```

Validate chatbot responses against ground truth answers.

#### Methods

##### `validate(response: str, ground_truth: str, verse_ids: List[str]) -> ValidationResult`

Validate response accuracy.

**Parameters**:
- `response`: Generated response text
- `ground_truth`: Expected answer
- `verse_ids`: Referenced verse IDs

**Returns**: `ValidationResult` with accuracy, faithfulness, and citation scores

---

### QAPair

```python
from bhagavad_gita_chatbot.evaluation import QAPair
```

Pydantic model for question-answer pairs.

**Fields**:
- `question`: str - User question
- `answer`: str - Ground truth answer
- `verse_ids`: List[str] - Referenced verses (e.g., ["BG2.47"])
- `language`: str - Language code ("en", "hi", "gu")
- `category`: str - Query category
- `difficulty`: str - Difficulty level ("easy", "medium", "hard")

---

### QADataset

```python
from bhagavad_gita_chatbot.evaluation import QADataset
```

Collection of Q&A pairs with metadata.

**Fields**:
- `pairs`: List[QAPair] - Q&A pairs
- `language`: str - Dataset language
- `source`: str - Data source identifier
- `metadata`: Dict[str, Any] - Additional metadata

---

## Core Module

**Location**: `src/bhagavad_gita_chatbot/core/`

Core configuration and utilities.

### Settings

```python
from bhagavad_gita_chatbot.core import Settings
```

Application settings with environment variable support.

**Configuration Sources**:
1. Environment variables (`.env` file)
2. Default values

#### Fields

**LLM Configuration**:
- `llm_provider`: Literal["anthropic", "openai"] - LLM provider (default: "anthropic")
- `anthropic_model`: str - Claude model (default: "claude-3-5-sonnet-20241022")
- `openai_model`: str - OpenAI model (default: "gpt-4")
- `anthropic_api_key`: Optional[str] - Anthropic API key
- `openai_api_key`: Optional[str] - OpenAI API key

**Embedding Configuration**:
- `embedding_provider`: Literal["sentence-transformers", "openai"] - Default: "sentence-transformers"
- `embedding_model`: str - Model name (default: "multilingual-e5-large")
- `embedding_dimension`: int - Vector dimension (default: 768)
- `embedding_batch_size`: int - Batch size for generation (default: 32)
- `embedding_cache_enabled`: bool - Enable caching (default: True)
- `embedding_cache_dir`: str - Cache directory (default: "./cache/embeddings")

**Vector DB Configuration**:
- `vector_db_provider`: Literal["chroma", "pinecone", "qdrant"] - Default: "chroma"
- `vector_db_path`: str - Database path (default: "./data/chroma_db")
- `vector_db_collection`: str - Collection name (default: "bhagavad_gita")

**Chunking Configuration**:
- `chunk_size`: int - Target chunk size in tokens (default: 500)
- `chunk_overlap`: int - Overlap between chunks (default: 100)
- `min_chunk_size`: int - Minimum chunk size (default: 100)
- `max_chunk_size`: int - Maximum chunk size (default: 1200)

**LangSmith Configuration**:
- `langchain_tracing_v2`: bool - Enable LangSmith tracing (default: False)
- `langchain_api_key`: Optional[str] - LangSmith API key
- `langchain_project`: str - Project name (default: "bhagavad-gita-chatbot")

**Data Paths**:
- `verses_data_path`: str - Path to verse JSON files (default: "./Gita/Bhagwat-Gita-Infinity")
- `qa_data_path`: str - Path to Q&A datasets (default: "./Gita/Bhagavad-Gita-QA")

**Example**:
```python
from bhagavad_gita_chatbot.core import Settings

settings = Settings()

# Access configuration
print(f"Using LLM: {settings.llm_provider}/{settings.anthropic_model}")
print(f"Embedding model: {settings.embedding_model}")
print(f"Vector DB: {settings.vector_db_provider}")

# Configure via environment
import os
os.environ["EMBEDDING_BATCH_SIZE"] = "64"
settings_new = Settings()  # Reloads from environment
```

---

## Data Module

**Location**: `src/bhagavad_gita_chatbot/data/`

Data models and parsers for Bhagavad Gita content.

### VerseData

Pydantic model for verse content.

**Fields**:
- `verse_id`: str - Identifier (e.g., "BG2.47")
- `chapter`: int - Chapter number (1-18)
- `verse_number`: int - Verse number
- `sanskrit_text`: str - Devanagari text
- `transliteration`: str - IAST transliteration
- `english_translation`: str - English translation
- `hindi_translation`: str - Hindi translation
- `commentaries`: Dict[str, str] - Scholar commentaries by author

### CommentaryData

Pydantic model for scholarly commentaries.

**Fields**:
- `author`: str - Scholar name (e.g., "Sivananda", "Chinmayananda")
- `text`: str - Commentary text
- `language`: str - Language code

---

## Usage Examples

### Complete Query Classification Pipeline

```python
from bhagavad_gita_chatbot.agents import QueryClassifier

# Initialize classifier
classifier = QueryClassifier(confidence_threshold=0.75)

# Classify different query types
queries = [
    "Show me chapter 2 verse 47",
    "What is karma yoga?",
    "How do I deal with anxiety?"
]

for query in queries:
    result = classifier.classify(query)
    print(f"Query: {query}")
    print(f"Type: {result.query_type}")
    print(f"Confidence: {result.confidence}")
    print(f"Reasoning: {result.reasoning}\n")
```

### Embedding Generation and Search

```python
from bhagavad_gita_chatbot.embeddings import SentenceTransformerEmbedder
from bhagavad_gita_chatbot.vector_db import SearchQuery

# Generate embeddings
embedder = SentenceTransformerEmbedder()
query_vector = embedder.embed("What is karma yoga?")

# Search for similar verses
search_query = SearchQuery(
    query_text="What is karma yoga?",
    top_k=5,
    filters={"content_type": "verse"}
)
```

### Evaluation Pipeline

```python
from bhagavad_gita_chatbot.evaluation import (
    QAParser,
    StratifiedSplitter,
    GroundTruthValidator
)

# Load Q&A dataset
parser = QAParser()
dataset = parser.parse("Gita/Bhagavad-Gita-QA/english_qa.json")

# Create stratified split
splitter = StratifiedSplitter()
train, test = splitter.split(dataset, test_size=0.2)

# Validate responses
validator = GroundTruthValidator()
result = validator.validate(
    response="Karma yoga is the path of selfless action...",
    ground_truth="Karma yoga means performing one's duty without attachment to results.",
    verse_ids=["BG3.19", "BG2.47"]
)
```

---

## Testing

All modules include comprehensive test coverage (90%+).

### Running Tests

```bash
# Run all tests
uv run pytest -v

# Run specific module tests
uv run pytest tests/test_classifier.py -v

# Run with coverage
uv run pytest --cov=src --cov-report=term-missing

# Run integration tests (requires API keys)
uv run pytest -m integration --langsmith
```

### Test Markers

- `@pytest.mark.integration` - Tests requiring API keys/network
- `@pytest.mark.slow` - Long-running tests
- `@pytest.mark.unit` - Fast unit tests

---

## Performance Targets

| Component | Target | Achieved |
|-----------|--------|----------|
| Regex Classification | <100ms | ✅ <1ms |
| LLM Classification | <2s | ✅ <1.5s |
| Embedding Generation (batch) | <5s for 100 texts | ✅ <4s |
| Vector Search | <200ms for top-5 | ✅ <150ms |
| End-to-End Query | <10s | 🔄 In Progress |

---

## Error Handling

All modules raise descriptive exceptions:

- `ValueError`: Invalid parameters or input data
- `FileNotFoundError`: Missing data files
- `RuntimeError`: Configuration or initialization errors
- Custom exceptions in `bhagavad_gita_chatbot.exceptions` (planned)

**Example**:
```python
try:
    result = classifier.classify("")
except ValueError as e:
    print(f"Invalid query: {e}")
```

---

## Type Hints

All functions include full type hints compatible with `mypy` strict mode.

```bash
# Type check codebase
mypy src/
```

---

## Logging

All modules use Python's `logging` module.

**Configuration**:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
```

---

---

## UI Module

**Location**: `src/bhagavad_gita_chatbot/ui/`

Chainlit-based user interface for visualizing and debugging the LangGraph multi-agent workflow.

### Chainlit Application

```python
from bhagavad_gita_chatbot.ui import app
```

**Purpose**: Development testing interface with real-time agent visualization

**Features**:
- Real-time agent step visualization
- Performance metrics dashboard
- Session analytics
- Mock and real workflow modes
- Confidence score visualization

#### Event Handlers

##### `@cl.on_chat_start`

Initialize chat session when user connects.

**Sets up**:
- Session state (message_count, session_id, query_history)
- Welcome message with workflow mode
- Initial settings

**Example**:
```python
# Automatically called by Chainlit when user connects
# Sets up: message_count=0, query_history=[], session_data=[]
```

##### `@cl.on_message`

Process user messages and execute workflow.

**Parameters**:
- `message`: Chainlit message object with user query

**Behavior**:
- Increments message count
- Routes to mock or real workflow based on `WORKFLOW_MODE`
- Displays agent execution steps with `@cl.step` decorators
- Shows performance metrics
- Detects slow queries (>10s) and displays dashboard

**Example**:
```python
# User sends: "Show me chapter 2 verse 47"
# → Triggers classifier → retrieval → synthesis → validator
# → Displays response with metrics
```

##### `@cl.on_chat_end`

Display session analytics when user disconnects.

**Displays**:
- Total queries processed
- Average response time
- Total token usage
- Cache hit rate
- Session duration

##### `@cl.on_settings_update`

Handle real-time settings changes.

**Parameters**:
- `settings`: Updated settings dictionary

**Configurable Settings**:
- `workflow_mode`: Switch between mock and real mode
- `show_debug`: Toggle debug information
- `max_results`: Number of results to return

---

### Workflow Functions

```python
from bhagavad_gita_chatbot.ui.workflow import (
    run_mock_workflow,
    run_real_workflow,
    format_dashboard_message,
    calculate_source_counts,
)
```

#### `run_mock_workflow(query: str) -> dict[str, Any]`

Execute mock workflow with simulated agents.

**Parameters**:
- `query`: User query string

**Returns**: State dictionary with:
- `query`: Original query
- `classification`: Query classification result
- `retrieved_verses`: List of retrieved verse data
- `synthesis`: Generated response
- `validation`: Validation results
- `_metrics`: Performance metrics

**Features**:
- Simulated execution times (realistic delays)
- Deterministic responses
- Cache simulation
- No API costs

**Example**:
```python
result = await run_mock_workflow("What is karma yoga?")
# result["classification"]["query_type"] == "thematic"
# result["_metrics"]["total_time"] == 2.5  # Simulated
```

#### `run_real_workflow(query: str) -> dict[str, Any]`

Execute real LangGraph workflow with production agents.

**Parameters**:
- `query`: User query string

**Returns**: State dictionary (same structure as mock)

**Features**:
- Actual LLM API calls
- Real vector database search
- LangSmith tracing (if enabled)
- Accurate performance metrics

**Requires**:
- Valid API keys (`ANTHROPIC_API_KEY` or `OPENAI_API_KEY`)
- Vector database with indexed data

**Example**:
```python
result = await run_real_workflow("Show me chapter 2 verse 47")
# Executes: classify_query → retrieve_verses → synthesize → validate
# Returns: Real verses from Bhagavad Gita with actual metrics
```

#### `format_dashboard_message(state: dict[str, Any]) -> str`

Format comprehensive performance dashboard.

**Parameters**:
- `state`: Workflow state with metrics and results

**Returns**: Markdown-formatted dashboard string

**Sections**:
1. **Query Performance**: Total time + agent breakdown
2. **Source Analysis**: Verses retrieved + similarity scores
3. **Performance Alerts**: Slow query warnings + bottleneck identification

**Example**:
```python
dashboard = format_dashboard_message(state)
# Returns formatted markdown with emoji indicators and performance insights
```

#### `calculate_source_counts(verses: list[dict[str, Any]]) -> dict[str, Any]`

Calculate source statistics from retrieved verses.

**Parameters**:
- `verses`: List of verse dictionaries with metadata

**Returns**: Dictionary with:
- `unique_verses`: Count of distinct verses
- `total_chunks`: Count of total chunks (verses + commentaries)
- `chapters`: List of chapters represented
- `top_chapter`: Most frequent chapter

**Raises**:
- `TypeError`: If verses is not a list
- `ValueError`: If verses contain invalid data

**Example**:
```python
verses = [
    {"verse_id": "BG2.47", "chapter": 2, "text": "..."},
    {"verse_id": "BG3.19", "chapter": 3, "text": "..."},
]
counts = calculate_source_counts(verses)
# counts = {
#   "unique_verses": 2,
#   "total_chunks": 2,
#   "chapters": [2, 3],
#   "top_chapter": 2
# }
```

#### `calculate_similarity_stats(verses: list[dict[str, Any]]) -> dict[str, float]`

Calculate similarity score statistics.

**Parameters**:
- `verses`: List of verses with similarity scores

**Returns**: Dictionary with:
- `average`: Mean similarity score
- `min`: Minimum score
- `max`: Maximum score
- `std_dev`: Standard deviation (if applicable)

**Example**:
```python
verses = [
    {"score": 0.92},
    {"score": 0.88},
    {"score": 0.85}
]
stats = calculate_similarity_stats(verses)
# stats = {"average": 0.883, "min": 0.85, "max": 0.92}
```

#### `format_similarity_score(score: float) -> str`

Format similarity score with emoji indicator.

**Parameters**:
- `score`: Similarity score (0.0-1.0)

**Returns**: Formatted string with emoji

**Ranges**:
- High (>0.8): 🟢 "0.92 (HIGH)"
- Medium (0.6-0.8): 🟡 "0.72 (MEDIUM)"
- Low (<0.6): 🔴 "0.45 (LOW)"

**Example**:
```python
formatted = format_similarity_score(0.92)
# Returns: "🟢 0.92 (HIGH)"
```

#### `check_performance_alert(state: dict[str, Any], threshold: float = 10.0) -> dict[str, Any]`

Check if query exceeds performance threshold.

**Parameters**:
- `state`: Workflow state with timing metrics
- `threshold`: Time threshold in seconds (default: 10.0)

**Returns**: Alert dictionary with:
- `is_slow`: Boolean indicating if threshold exceeded
- `threshold`: Configured threshold
- `total_time`: Actual execution time
- `message`: Human-readable alert message
- `slowest_agent`: Agent causing bottleneck (if slow)
- `slowest_time`: Time spent in slowest agent (if slow)

**Raises**:
- `TypeError`: If state is not a dict
- `ValueError`: If threshold is negative

**Example**:
```python
state = {"total_time": 12.5, "_metrics": {"timing": {"retrieval": 9.2}}}
alert = check_performance_alert(state, threshold=10.0)
# alert = {
#   "is_slow": True,
#   "threshold": 10.0,
#   "total_time": 12.5,
#   "message": "Query exceeded threshold (12.5s > 10.0s)",
#   "slowest_agent": "retrieval",
#   "slowest_time": 9.2
# }
```

#### `calculate_total_tokens(state: dict[str, Any]) -> int`

Calculate total tokens used across all agents.

**Parameters**:
- `state`: Workflow state with token metrics

**Returns**: Total token count

**Example**:
```python
state = {"_metrics": {"tokens": {"classifier": 150, "synthesis": 800}}}
total = calculate_total_tokens(state)
# total = 950
```

#### `aggregate_session_metrics(session_data: list[dict[str, Any]]) -> dict[str, Any]`

Aggregate metrics across entire session.

**Parameters**:
- `session_data`: List of state dictionaries from all queries

**Returns**: Dictionary with:
- `total_queries`: Number of queries
- `average_response_time`: Mean response time
- `total_tokens`: Aggregate token usage
- `cache_hit_rate`: Percentage of cached responses
- `slowest_query`: Longest query details

**Example**:
```python
session_data = [state1, state2, state3]  # 3 queries
metrics = aggregate_session_metrics(session_data)
# metrics = {
#   "total_queries": 3,
#   "average_response_time": 5.2,
#   "total_tokens": 2450,
#   "cache_hit_rate": 0.333
# }
```

---

### StateUpdateThrottler

```python
from bhagavad_gita_chatbot.ui.workflow import StateUpdateThrottler
```

Throttles state updates to prevent flooding the Chainlit UI.

**Purpose**: Limit updates to max 10 per second as per UI requirements

#### Constructor

```python
StateUpdateThrottler(max_updates_per_second: int = 10)
```

**Parameters**:
- `max_updates_per_second`: Maximum state updates per second (default: 10)

#### Methods

##### `async throttle() -> None`

Throttle state updates by sleeping if needed.

**Behavior**:
- Tracks time since last update
- Sleeps if updates are too frequent
- Maintains consistent update rate

**Example**:
```python
throttler = StateUpdateThrottler(max_updates_per_second=10)

for update in state_updates:
    await throttler.throttle()  # Ensures max 10 updates/sec
    await send_update(update)
```

---

## Related Documentation

- [Chainlit UI Guide](./chainlit-ui-guide.md) - Complete UI user guide
- [Developer Guide](./developer-guide.md) - Development workflows
- [LangSmith Integration](./langsmith-integration.md) - Tracing and evaluation
- [LangGraph Local Development](./langgraph-local-development.md) - LangGraph setup
- [Architecture Diagrams](../analysis/diagrams/) - System design
- [PRD](../tasks/0001-prd-bhagavad-gita-chatbot.md) - Requirements

---

**Last Updated**: 2025-10-14
**Version**: 0.2.0
**Maintainers**: Bhagavad Gita Chatbot Team
