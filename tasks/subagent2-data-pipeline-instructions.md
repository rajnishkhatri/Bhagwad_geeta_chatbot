# Subagent 2: Data Pipeline Engineer - Instructions

**Role**: Data Engineer (backend focus, data processing, ML infrastructure)
**Duration**: 5 days (parallel execution)
**Task List**: `tasks-0005-phase2-data-pipeline.md`
**Goal**: Generate embeddings with context-aware templates and index in vector database

---

## Prerequisites

Before starting, ensure:
- ✅ Task List 0003 (Common Schema) is **COMPLETE**
- ✅ `src/bhagavad_gita_chatbot/core/types.py` exists and is **FROZEN**
- ✅ You have acknowledged the schema (cannot modify it during execution)
- ✅ Subagent 1 (Chainlit UI) has also acknowledged schema
- ✅ Tasks 3.1-3.2 (Data Parsing & Preprocessing) completed (2025-10-09)
  - 719 verses parsed
  - 20,813 commentary chunks flattened
  - Data available in `outputs/flattened_commentary_index.json`

---

## Your Role & Responsibilities

### What You Own

**File Ownership** (you create/modify these ONLY):
```
src/bhagavad_gita_chatbot/embeddings/
├── __init__.py
├── model.py
├── templates.py
├── chunker.py
└── generator.py

src/bhagavad_gita_chatbot/vector_db/
├── __init__.py
└── chroma_client.py

tests/
├── test_embeddings.py
├── test_embedding_templates.py
├── test_chunker.py
├── test_embedding_generator.py
├── test_embedding_quality.py
└── test_vector_db.py

data/
├── chroma/              # Vector database storage
└── qa_dataset/          # Q&A test sets
```

**Configuration Files** (you modify specific sections):
- `pyproject.toml` - Add embedding/vector DB dependencies ONLY
- `.env.example` - Add vector DB configuration ONLY (lines for `CHROMA_PERSIST_DIR`, `EMBEDDING_MODEL`)

### What You DON'T Own

**DO NOT modify these** (owned by Subagent 1):
```
src/bhagavad_gita_chatbot/ui/     ❌
.chainlit/                         ❌
tests/test_chainlit_ui.py          ❌
```

**DO NOT modify this** (shared, FROZEN):
```
src/bhagavad_gita_chatbot/core/types.py  ❌ READ ONLY
```

---

## Schema Contract (CRITICAL)

### You MUST Output Data Matching Schema

Your vector database search results MUST return `VerseData`:

```python
from bhagavad_gita_chatbot.core.types import VerseData

# Your search function signature:
def search_verses(query: str, top_k: int = 5) -> list[VerseData]:
    """Search vector DB and return results conforming to VerseData schema."""
    # ... search logic ...

    # Map Chroma results to VerseData
    results: list[VerseData] = []
    for hit in search_results:
        verse_data: VerseData = {
            "chapter": hit.metadata["chapter"],
            "verse": hit.metadata["verse"],
            "sanskrit": hit.metadata.get("sanskrit", ""),
            "transliteration": hit.metadata.get("transliteration", ""),
            "english": hit.metadata.get("english", ""),
            "hindi": hit.metadata.get("hindi", ""),
            "similarity": hit.distance,  # Cosine similarity
            "author": hit.metadata.get("author", "Original Verse"),
            "type": hit.metadata.get("type", "verse"),
            "metadata": hit.metadata
        }
        results.append(verse_data)

    return results
```

### Schema is FROZEN

- ✅ **READ ONLY**: Import and use `VerseData` type
- ❌ **DO NOT MODIFY**: `core/types.py` under any circumstances
- ⚠️ **Schema Change Request**: If output format doesn't fit schema, STOP and escalate

### Type Checker Verification

```bash
mypy src/bhagavad_gita_chatbot/embeddings/
mypy src/bhagavad_gita_chatbot/vector_db/
# Must pass with 0 errors
```

---

## Development Standards

### TDD (Test-Driven Development) - MANDATORY

**You MUST follow**: RED → GREEN → REFACTOR

**RED Phase** (Write failing test first):
```python
# tests/test_embedding_quality.py

def test_should_retrieve_english_when_hindi_query():
    """Test cross-lingual retrieval: Hindi query → English content."""
    # Load model and vector DB
    model = load_model()
    vector_db = ChromaClient()

    # Test data: Hindi query
    hindi_query = "कर्म योग क्या है?"  # "What is karma yoga?"

    # Search
    results = vector_db.search(hindi_query, collection="commentaries", top_k=10)

    # Expectation: At least 85% of results should be about "karma yoga"
    relevant_count = sum(1 for r in results if "karma" in r["english"].lower())
    accuracy = relevant_count / len(results)

    assert accuracy >= 0.85, f"Cross-lingual retrieval accuracy {accuracy:.0%} below target 85%"
```

**GREEN Phase** (Minimal code to pass):
```python
# src/bhagavad_gita_chatbot/embeddings/model.py

class EmbeddingModel:
    def __init__(self, model_name: str = "intfloat/multilingual-e5-large"):
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts)
```

**REFACTOR Phase** (Add defensive coding):
```python
class EmbeddingModel:
    def __init__(self, model_name: str = "intfloat/multilingual-e5-large"):
        # Input validation
        if not model_name:
            raise ValueError("Model name cannot be empty")

        self.model_name = model_name
        self.model: Optional[SentenceTransformer] = None

    def load(self) -> None:
        """Load model with error handling."""
        try:
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Model loaded: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise RuntimeError(f"Model loading failed: {e}") from e

    def encode(self, texts: list[str]) -> np.ndarray:
        """Encode texts with validation and error handling."""
        # Input validation
        if not texts:
            raise ValueError("Text list cannot be empty")
        if not all(isinstance(t, str) for t in texts):
            raise TypeError("All items must be strings")
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load() first.")

        # Encode with error handling
        try:
            return self.model.encode(texts, batch_size=32)
        except Exception as e:
            logger.error(f"Encoding failed: {e}")
            raise RuntimeError(f"Embedding generation failed: {e}") from e
```

### Type Hints (Required)

```python
# ✅ Correct
def format_verse_for_embedding(verse: Verse) -> str:
    ...

def search_verses(query: str, top_k: int = 5) -> list[VerseData]:
    ...

# ❌ Wrong
def format_verse_for_embedding(verse):
    ...
```

### Defensive Coding (Required)

Every function must have:

1. **Input validation**:
   ```python
   if not texts or not isinstance(texts, list):
       raise ValueError("texts must be non-empty list")
   ```

2. **Error handling**:
   ```python
   try:
       embeddings = model.encode(texts)
   except Exception as e:
       logger.error(f"Encoding failed: {e}")
       raise RuntimeError(f"Failed to generate embeddings: {e}") from e
   ```

3. **Logging**:
   ```python
   logger.info(f"Generating embeddings for {len(texts)} texts")
   logger.info(f"Embeddings generated in {elapsed:.2f}s")
   ```

### Test Naming Convention

```python
# Pattern: test_should_[result]_when_[condition]()

# ✅ Good
def test_should_load_model_successfully():
    ...

def test_should_retrieve_shankaracharya_when_author_query():
    ...

def test_should_raise_error_when_empty_text_list():
    ...

# ❌ Bad
def test_model():
    ...

def test_1():
    ...
```

---

## Quality Gates

### Before Any Commit

1. **Run tests**: All must pass
   ```bash
   pytest tests/test_embeddings.py tests/test_vector_db.py -v
   ```

2. **Check coverage**: Must be ≥90%
   ```bash
   pytest tests/test_embed* tests/test_vector_db.py --cov=src/bhagavad_gita_chatbot/embeddings --cov=src/bhagavad_gita_chatbot/vector_db --cov-report=term-missing
   ```

3. **Run Ruff**: Must have 0 issues
   ```bash
   ruff check src/bhagavad_gita_chatbot/embeddings/ src/bhagavad_gita_chatbot/vector_db/
   ruff format src/bhagavad_gita_chatbot/embeddings/ src/bhagavad_gita_chatbot/vector_db/
   ```

4. **Type check**: Must pass
   ```bash
   mypy src/bhagavad_gita_chatbot/embeddings/
   mypy src/bhagavad_gita_chatbot/vector_db/
   ```

### Success Criteria (Day 5)

- ✅ All embedding quality tests pass:
  - Cross-lingual retrieval ≥85%
  - Author-specific search ≥90%
  - Short chunk context ≥80%
  - Semantic similarity ≥0.85
- ✅ ~26,000 embeddings generated and indexed:
  - 719 verses ✓
  - ~22,000 commentaries ✓
  - 3,500 Q&A pairs ✓
- ✅ Vector search returns `VerseData` schema (verified by type checker)
- ✅ Search latency <100ms (95th percentile)
- ✅ Test coverage ≥90%
- ✅ All tests pass
- ✅ 0 Ruff issues

---

## Coordination Protocol

### Daily Sync (5 minutes)

**Schedule**: End of each day (Days 1-4)

**Agenda**:
1. Progress update (what's complete, what's blocked)
2. Any issues with schema compliance?
3. Any file ownership conflicts?
4. Tomorrow's plan

**Format**: Quick Slack/Discord message or 5-min video call

### PR Schedule

**Your schedule**: Even days (Days 2, 4)
- Subagent 1 uses odd days (Days 1, 3, 5)
- This prevents merge conflicts and context switching

**When to submit PR**:
- Day 2 end: Model + templates complete (Tasks 1.0-2.0)
- Day 4 end: Embeddings generated (Tasks 3.0-4.0)
- Day 5 morning: Vector DB indexed, all tasks complete

### Schema Change Requests

**If schema doesn't match your output format**:
1. ⚠️ **STOP IMMEDIATELY** - do not modify `core/types.py`
2. Document what change you need and why
3. Escalate to project coordinator
4. Wait for coordinator to:
   - Pause both subagents
   - Review change request
   - Update schema if approved
   - Both subagents acknowledge new schema
   - Resume execution

**This is RARE** - `VerseData` schema is designed to cover all verse/commentary data.

---

## Embedding Quality Targets

### Critical Metrics (Must Pass)

These tests define success for your embeddings:

**1. Cross-Lingual Retrieval (≥85%)**:
```python
def test_should_retrieve_english_when_hindi_query():
    """Hindi query "कर्म योग क्या है?" should retrieve English "karma yoga" content."""
    hindi_query = "कर्म योग क्या है?"
    results = search_verses(hindi_query, top_k=10)
    relevant = sum(1 for r in results if "karma" in r["english"].lower())
    assert relevant / len(results) >= 0.85
```

**2. Author-Specific Search (≥90%)**:
```python
def test_should_retrieve_shankaracharya_when_author_query():
    """Query "Shankaracharya on karma" should retrieve only Shankaracharya commentaries."""
    query = "Shankaracharya on karma"
    results = search_verses(query, collection="commentaries", top_k=10)
    shankaracharya_count = sum(1 for r in results if r["author"] == "Shankaracharya")
    assert shankaracharya_count / len(results) >= 0.90
```

**3. Short Chunk Context (≥80%)**:
```python
def test_should_enrich_short_chunks_with_context():
    """Short chunks (<100 chars) should have verse context added."""
    short_chunk = "Action is superior."  # 22 chars
    enriched = enrich_short_chunk(short_chunk, verse)
    assert len(enriched) > 100
    assert "Chapter" in enriched and "Verse" in enriched
```

**4. Semantic Similarity (≥0.85)**:
```python
def test_should_achieve_semantic_similarity_threshold():
    """Q&A pairs should have high semantic similarity to ground truth."""
    qa_pairs = load_qa_sample(10)
    similarities = []
    for qa in qa_pairs:
        results = search_verses(qa["question"], top_k=1)
        similarities.append(results[0]["similarity"])

    avg_similarity = sum(similarities) / len(similarities)
    assert avg_similarity >= 0.85
```

### Why These Targets Matter

- **Cross-lingual**: PRD requires Hindi ↔ English query support
- **Author-specific**: Users query by scholar name ("What does Shankaracharya say about...")
- **Short chunks**: ~2,490 chunks are <100 chars, need enrichment for quality retrieval
- **Semantic similarity**: Q&A dataset is our evaluation benchmark

---

## Context-Aware Templates

### Template Benefits (Proven)

From PRD research:
- +38% precision improvement
- +129% cross-lingual accuracy
- vs. naive text-only embeddings

### Verse Template

```python
def format_verse_for_embedding(verse: Verse) -> str:
    """Format verse with multilingual content for cross-lingual retrieval.

    Example output:
        "Chapter 2 Verse 47 | Sanskrit: कर्मण्येवाधिकारस्ते | Transliteration: karmaṇy-evādhikāras-te | English: Your right is to work only | Hindi: तुम्हारा अधिकार केवल कर्म में है"
    """
    return (
        f"Chapter {verse.chapter} Verse {verse.verse} | "
        f"Sanskrit: {verse.text.sanskrit} | "
        f"Transliteration: {verse.text.transliteration} | "
        f"English: {verse.text.english} | "
        f"Hindi: {verse.text.hindi}"
    )
```

### Commentary Template

```python
def format_commentary_for_embedding(commentary: dict, verse: Verse) -> str:
    """Format commentary with author context for author-specific search.

    Example output:
        "Chapter 2 Verse 47 (2.47) | Shankaracharya's commentary | Verse: Your right is to work only | Commentary: The Lord teaches Arjuna... | Concepts: karma, duty, action"
    """
    return (
        f"Chapter {verse.chapter} Verse {verse.verse} ({commentary['verse_id']}) | "
        f"{commentary['author']}'s {commentary['type']} | "
        f"Verse: {verse.text.english} | "
        f"Commentary: {commentary['text']} | "
        f"Concepts: {', '.join(commentary.get('keywords', []))}"
    )
```

**Why author name matters**: Enables queries like "Shankaracharya on karma" to work

### Q&A Template

```python
def format_qa_for_embedding(qa_pair: dict) -> str:
    """Format Q&A with verse context.

    Example output:
        "Question: What is karma yoga? | Related Verses: BG 3.19, BG 5.10 | Answer: Karma yoga is the path of selfless action... | Topics: karma, yoga, action"
    """
    return (
        f"Question: {qa_pair['question']} | "
        f"Related Verses: {', '.join(qa_pair['related_verses'])} | "
        f"Answer: {qa_pair['answer'][:200]} | "
        f"Topics: {', '.join(qa_pair.get('keywords', []))}"
    )
```

---

## Chunk Optimization Strategy

### Why Chunk Size Matters

From Task 3.2 analysis:
- **Short chunks** (~2,490, <100 chars): Need verse context to be retrievable
- **Optimal chunks** (~14,428, 100-1,200 chars): Minimal processing needed
- **Long chunks** (~3,895, >1,200 chars): Need semantic splitting to avoid embedding quality loss

### Implementation

```python
def optimize_chunk(text: str, verse: Verse) -> list[str]:
    """Optimize chunk based on size.

    Args:
        text: Commentary chunk text
        verse: Associated verse for context

    Returns:
        List of optimized chunks (1 for short/optimal, 2+ for long)
    """
    if len(text) < 100:
        # Short: Add verse context
        enriched = f"{format_verse_for_embedding(verse)} | {text}"
        return [enriched]

    elif len(text) <= 1200:
        # Optimal: Add minimal verse anchor
        return [f"Verse {verse.verse_id}: {text}"]

    else:
        # Long: Split with 100-char overlap
        return split_long_chunk(text, max_size=1200, overlap=100)
```

---

## Batch Processing & Checkpointing

### Why Checkpointing

- ~26,000 embeddings take ~45 minutes
- If process crashes, don't want to restart from zero
- Save progress every 1,000 embeddings

### Implementation

```python
class EmbeddingGenerator:
    def __init__(self, model: EmbeddingModel):
        self.model = model
        self.checkpoint_interval = 1000

    async def generate_all_embeddings(self):
        """Generate all embeddings with checkpointing."""
        # Load or initialize checkpoint
        checkpoint = self.load_checkpoint()
        start_index = checkpoint.get("last_index", 0)

        # Generate verses (719 total)
        for i in range(start_index, 719):
            verse = load_verse(i)
            text = format_verse_for_embedding(verse)
            embedding = self.model.encode([text])[0]

            # Save embedding
            save_embedding(embedding, metadata={...})

            # Checkpoint every 1000
            if i % 1000 == 0:
                self.save_checkpoint({"last_index": i})

        # Generate commentaries (~22,000 total)
        # ... similar pattern ...
```

### Progress Tracking

```python
from tqdm import tqdm

embeddings = []
for text in tqdm(texts, desc="Generating embeddings"):
    embedding = model.encode([text])[0]
    embeddings.append(embedding)

# Output: Generating embeddings: 100%|████████| 26000/26000 [00:42<00:00, 612.45it/s]
```

---

## Vector Database Setup

### Chroma Collections

```python
client = chromadb.PersistentClient(path="./data/chroma")

# Collection 1: Verses (719)
verses_collection = client.create_collection(
    name="verses",
    metadata={"description": "719 Bhagavad Gita verses with multilingual content"}
)

# Collection 2: Commentaries (~22,000)
commentaries_collection = client.create_collection(
    name="commentaries",
    metadata={"description": "Commentary chunks from 22 scholars"}
)

# Collection 3: Q&A pairs (3,500)
qa_collection = client.create_collection(
    name="qa_pairs",
    metadata={"description": "Q&A pairs for evaluation"}
)
```

### Metadata Schema

Store metadata for filtering:

```python
metadata = {
    "chapter": 2,
    "verse": 47,
    "verse_id": "2.47",
    "author": "Shankaracharya",
    "type": "commentary",
    "language": "en",
    "source": "Bhagwat-Gita-Infinity",
    "keywords": ["karma", "duty", "action"],
    # ... verse content for display ...
    "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
    "english": "Your right is to work only, but never to its fruits.",
    "hindi": "तुम्हारा अधिकार केवल कर्म में है, फल में नहीं।",
    "transliteration": "karmaṇy-evādhikāras-te mā phaleṣu kadācana"
}
```

### Search Implementation

```python
def search_verses(
    query: str,
    collection: str = "commentaries",
    top_k: int = 5,
    filters: dict[str, Any] | None = None
) -> list[VerseData]:
    """Search vector DB and return VerseData schema.

    Args:
        query: Search query
        collection: Collection name (verses, commentaries, qa_pairs)
        top_k: Number of results
        filters: Metadata filters (e.g., {"chapter": 2, "author": "Shankaracharya"})

    Returns:
        List of VerseData conforming to schema
    """
    # Generate query embedding
    query_embedding = model.encode([query])[0]

    # Search
    results = chroma_collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=filters  # Metadata filtering
    )

    # Map to VerseData schema
    verse_data_list: list[VerseData] = []
    for i, (doc, metadata, distance) in enumerate(zip(results["documents"][0], results["metadatas"][0], results["distances"][0])):
        verse_data: VerseData = {
            "chapter": metadata["chapter"],
            "verse": metadata["verse"],
            "sanskrit": metadata.get("sanskrit", ""),
            "transliteration": metadata.get("transliteration", ""),
            "english": metadata.get("english", ""),
            "hindi": metadata.get("hindi", ""),
            "similarity": 1 - distance,  # Convert distance to similarity
            "author": metadata.get("author", "Original Verse"),
            "type": metadata.get("type", "verse"),
            "metadata": metadata
        }
        verse_data_list.append(verse_data)

    return verse_data_list
```

**CRITICAL**: Return type must be `list[VerseData]` - verify with mypy!

---

## Testing Guidelines

### Unit Tests (Required)

```python
# tests/test_embeddings.py

def test_should_load_model_successfully():
    """Test model loads without errors."""
    model = load_model()
    assert model.model is not None
    assert model.dimension == 1024

def test_should_encode_single_text():
    """Test encoding single text."""
    model = load_model()
    embedding = model.encode(["test text"])[0]
    assert embedding.shape == (1024,)

def test_should_raise_error_when_model_not_loaded():
    """Test error handling when encoding before loading."""
    model = EmbeddingModel()
    with pytest.raises(RuntimeError, match="Model not loaded"):
        model.encode(["test"])
```

### Template Tests (Required)

```python
# tests/test_embedding_templates.py

def test_should_format_verse_with_all_languages():
    """Test verse template includes all language fields."""
    verse = create_test_verse()
    formatted = format_verse_for_embedding(verse)

    assert "Chapter" in formatted
    assert "Verse" in formatted
    assert verse.text.sanskrit in formatted
    assert verse.text.english in formatted
    assert verse.text.hindi in formatted
    assert verse.text.transliteration in formatted

def test_should_format_commentary_with_author_context():
    """Test commentary template includes author name."""
    commentary = {"author": "Shankaracharya", "text": "...", "type": "commentary"}
    verse = create_test_verse()
    formatted = format_commentary_for_embedding(commentary, verse)

    assert "Shankaracharya" in formatted
    assert commentary["text"] in formatted
```

### Quality Tests (Required)

```python
# tests/test_embedding_quality.py

def test_should_retrieve_english_when_hindi_query():
    """Test cross-lingual retrieval ≥85%."""
    # Generate embeddings
    generate_all_embeddings()

    # Test Hindi query
    results = search_verses("कर्म योग क्या है?", top_k=10)

    # Verify English results about karma yoga
    relevant = sum(1 for r in results if "karma" in r["english"].lower())
    accuracy = relevant / len(results)

    assert accuracy >= 0.85, f"Cross-lingual accuracy {accuracy:.0%} below 85%"
```

### Running Tests

```bash
# Run all data pipeline tests
pytest tests/test_embed* tests/test_vector_db.py -v

# Run quality tests only
pytest tests/test_embedding_quality.py -v

# Run with coverage
pytest tests/test_embed* tests/test_vector_db.py --cov=src/bhagavad_gita_chatbot/embeddings --cov=src/bhagavad_gita_chatbot/vector_db --cov-report=html

# Run specific test
pytest tests/test_embedding_quality.py::test_should_retrieve_english_when_hindi_query -v
```

---

## Day-by-Day Execution Plan

### Day 0 (Before You Start)
- ✅ Verify Task List 0003 (Common Schema) is complete
- ✅ Read and acknowledge `core/types.py` schema
- ✅ Verify Tasks 3.1-3.2 data available
- ✅ Confirm file ownership boundaries
- ✅ Set up daily sync schedule with Subagent 1

### Day 1: Model + Templates (TDD)
- [ ] **RED**: Write quality tests first (Task 1.1-1.2)
- [ ] **GREEN**: Install model, implement loading (Task 1.3-1.7)
- [ ] **REFACTOR**: Add defensive coding (Task 1.8-1.12)
- [ ] Task 2.0: Implement templates
- **Deliverable**: Model loads, templates generate correct format
- **Daily Sync**: 5-min check-in with Subagent 1

### Day 2: Chunking
- [ ] Task 3.0: Chunk optimization (short/optimal/long)
- [ ] Test chunk quality
- **Deliverable**: All chunk sizes handled correctly
- **PR**: Submit at end of day

### Day 3: Embedding Generation
- [ ] Task 4.1-4.6: Batch processing infrastructure
- [ ] Task 4.7-4.9: Generate all embeddings (~26K)
- **Deliverable**: All embeddings generated, checkpointed
- **Daily Sync**: Confirm on track for Day 5 integration

### Day 4: Vector DB Indexing
- [ ] Task 5.0: Index embeddings in Chroma
- [ ] Task 5.8: Implement search returning `VerseData`
- [ ] Task 4.11: Run quality validation tests
- **Deliverable**: Search working, quality tests passing
- **PR**: Submit at end of day

### Day 5: Q&A + Integration
- **Morning**: Task 6.0 (Q&A dataset), final testing
- **Afternoon**: Integration test with Subagent 1
  - Provide search function for Chainlit to test
  - Verify schema compatibility
  - Verify search returns correct `VerseData` format
- **Evening**: Merge to main
- **PR**: Final submission

---

## Integration Test Plan (Day 5 Afternoon)

### Your Responsibilities

Provide search function for Subagent 1 to test:

```python
# Export this function for integration test
def search_verses_for_integration_test(
    query: str,
    top_k: int = 5
) -> list[VerseData]:
    """Public API for integration testing with Chainlit UI."""
    return search_verses(query, collection="commentaries", top_k=top_k)
```

### Integration Success Criteria

- ✅ Search function returns `list[VerseData]` (type checker verified)
- ✅ Subagent 1's Chainlit UI can display your results without type errors
- ✅ All `VerseData` fields populated correctly (no missing required fields)
- ✅ Multilingual fields (sanskrit, english, hindi, transliteration) all present
- ✅ No schema mismatches discovered

---

## Performance Benchmarks

### Target Metrics

**Embedding Generation**:
- Total time: <45 minutes for ~26K embeddings
- Checkpoint interval: Every 1,000 embeddings (for crash recovery)

**Search Latency**:
- P95 latency: <100ms
- Benchmark with 100 random queries
- Measure and log results

### How to Benchmark

```python
import time
import random

def benchmark_search():
    """Benchmark search performance."""
    queries = [
        "What is karma yoga?",
        "Shankaracharya on dharma",
        "BG 2.47",
        # ... 97 more random queries
    ]

    latencies = []
    for query in queries:
        start = time.time()
        results = search_verses(query, top_k=5)
        latency = (time.time() - start) * 1000  # Convert to ms
        latencies.append(latency)

    latencies.sort()
    p95_latency = latencies[int(len(latencies) * 0.95)]

    print(f"P95 latency: {p95_latency:.2f}ms")
    assert p95_latency < 100, f"P95 latency {p95_latency:.2f}ms exceeds 100ms target"
```

---

## Troubleshooting

### Issue: Model download fails

**Solution**: Check internet connection, use mirror
```python
# Use Hugging Face mirror
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
model = SentenceTransformer("intfloat/multilingual-e5-large")
```

### Issue: Out of memory during embedding generation

**Solution**: Reduce batch size
```python
# Default: 32
model.encode(texts, batch_size=16)  # Reduce to 16 or 8
```

### Issue: Type errors with VerseData

**Solution**: Verify all required fields present
```python
# Check with mypy
mypy src/bhagavad_gita_chatbot/vector_db/chroma_client.py

# Verify at runtime
def validate_verse_data(data: dict) -> bool:
    required_keys = {"chapter", "verse", "sanskrit", "transliteration", "english", "hindi", "similarity", "author", "type", "metadata"}
    return all(key in data for key in required_keys)
```

### Issue: Search returns wrong results

**Solution**: Debug embedding quality
```python
# Test embedding similarity manually
query_emb = model.encode(["karma yoga"])[0]
doc_emb = model.encode(["कर्म योग"])[0]  # Hindi

# Calculate cosine similarity
from numpy import dot
from numpy.linalg import norm

similarity = dot(query_emb, doc_emb) / (norm(query_emb) * norm(doc_emb))
print(f"Similarity: {similarity:.2f}")  # Should be >0.85 for good cross-lingual model
```

### Issue: Checkpointing not working

**Solution**: Check file permissions and path
```bash
# Ensure directory exists
mkdir -p data/checkpoints

# Check permissions
ls -la data/checkpoints
```

---

## Communication Protocol

### When to Contact Coordinator

- ⚠️ **URGENT**: Schema doesn't fit output format (need `VerseData` change)
- ⚠️ **URGENT**: File ownership conflict with Subagent 1
- ⚠️ **URGENT**: Quality tests failing (can't achieve ≥85% cross-lingual)
- ℹ️ **INFO**: Completed embedding generation (Day 3)
- ℹ️ **INFO**: Vector DB indexed (Day 4)
- ℹ️ **INFO**: All quality tests passing (Day 5)

### When to Contact Subagent 1

- Daily sync (5 minutes)
- Schema usage questions
- Integration test coordination (Day 5)

### Response Time Expectations

- **Daily sync**: Within 24 hours
- **Urgent blockers**: Within 4 hours
- **Schema change requests**: Immediate (both subagents pause)

---

## Success Checklist

Before marking your work complete, verify:

- [ ] All tasks in `tasks-0005-phase2-data-pipeline.md` marked `[x]`
- [ ] All embedding quality tests pass:
  - [ ] Cross-lingual retrieval ≥85%
  - [ ] Author-specific search ≥90%
  - [ ] Short chunk context ≥80%
  - [ ] Semantic similarity ≥0.85
- [ ] ~26,000 embeddings generated and indexed:
  - [ ] 719 verses ✓
  - [ ] ~22,000 commentaries ✓
  - [ ] 3,500 Q&A pairs ✓
- [ ] Vector search returns `list[VerseData]` (verified by mypy)
- [ ] Search latency <100ms (P95)
- [ ] Test coverage ≥90%
- [ ] All tests pass: `pytest tests/test_embed* tests/test_vector_db.py -v`
- [ ] 0 Ruff issues: `ruff check src/bhagavad_gita_chatbot/embeddings/ src/bhagavad_gita_chatbot/vector_db/`
- [ ] Type checker passes: `mypy src/bhagavad_gita_chatbot/embeddings/ src/bhagavad_gita_chatbot/vector_db/`
- [ ] Integration test passing (Subagent 1 confirms schema compatibility)
- [ ] PR submitted and merged
- [ ] Subagent 1 confirms can display your search results

---

## Resources

**Task List**: `tasks/tasks-0005-phase2-data-pipeline.md`
**Common Schema**: `src/bhagavad_gita_chatbot/core/types.py`
**Data Source**: `outputs/flattened_commentary_index.json` (Task 3.2 output)
**Sentence Transformers Docs**: https://www.sbert.net/
**Chroma Docs**: https://docs.trychroma.com/
**Project Guidelines**: `CLAUDE.md`
**TDD Guide**: `CLAUDE.md` (TDD Mode section)

---

**Estimated Time**: 5 days
**Role**: Data Engineer (Subagent 2)
**Parallel With**: Subagent 1 (Chainlit UI)
**Start Condition**: Task List 0003 complete ✅, Tasks 3.1-3.2 complete ✅
**End Condition**: All success criteria met, integration test passing

Good luck! 🚀
