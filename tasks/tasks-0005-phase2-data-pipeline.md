# Task List: Phase 2 - Data Pipeline (Embeddings & Vector DB)

**Parent PRD**: 0001-prd-bhagavad-gita-chatbot.md (Tasks 3.3-3.7)
**Duration**: 5 days
**Goal**: Generate embeddings with context-aware templates and index in vector database
**Subagent Role**: Data Engineer (backend focus, data processing, ML infrastructure)
**Dependencies**: Task List 0003 (Common Schema) ✅, Tasks 3.1-3.2 (Data Parsing) ✅
**Parallel With**: Task List 0004 (Chainlit UI) 🔵

---

## Relevant Files

### New Files to Create

**Embeddings Module**:
- `src/bhagavad_gita_chatbot/embeddings/__init__.py` - Embeddings package initialization
- `src/bhagavad_gita_chatbot/embeddings/model.py` - Embedding model wrapper (multilingual-e5-large)
- `src/bhagavad_gita_chatbot/embeddings/templates.py` - Context-aware embedding text templates
- `src/bhagavad_gita_chatbot/embeddings/chunker.py` - Chunk size optimization logic
- `src/bhagavad_gita_chatbot/embeddings/generator.py` - Batch embedding generation with checkpointing

**Vector Database Module**:
- `src/bhagavad_gita_chatbot/vector_db/__init__.py` - Vector DB package initialization
- `src/bhagavad_gita_chatbot/vector_db/chroma_client.py` - Chroma database wrapper and search

**Testing**:
- `tests/test_embeddings.py` - Unit tests for embedding model
- `tests/test_embedding_templates.py` - Tests for template functions
- `tests/test_chunker.py` - Tests for chunk optimization
- `tests/test_embedding_generator.py` - Tests for batch generation
- `tests/test_embedding_quality.py` - Validation tests (cross-lingual, author search, etc.)
- `tests/test_vector_db.py` - Vector database tests (indexing, search, metadata filtering)

### Files to Modify

- `pyproject.toml` - Add embedding/vector DB dependencies ONLY (do not modify other dependencies)
- `.env.example` - Add vector DB configuration ONLY (do not modify other settings)

### Notes

- **File Ownership**: This subagent owns `embeddings/` and `vector_db/` directories ONLY
- **Schema Usage**: Output MUST conform to `VerseData` from `core/types.py` (READ ONLY, do not modify schema)
- **TDD MANDATORY**: RED → GREEN → REFACTOR cycle for ALL functions
  - RED: Write failing test first
  - GREEN: Minimal code to pass test
  - REFACTOR: Add defensive coding (type hints, validation, error handling)
- **Type Hints**: Required on all functions
- **Defensive Coding**: Input validation, error handling, logging
- **Test Naming**: `test_should_[result]_when_[condition]()`
- **Test Coverage**: Target ≥90% coverage for `embeddings/` and `vector_db/` modules
- **Run Tests**: `pytest tests/test_embed* tests/test_vector_db.py -v --cov`
- **PR Schedule**: Even days (Days 2, 4) to avoid conflicts with Chainlit agent
- **Daily Sync**: 5-minute check-in with Chainlit agent to coordinate
- **Embedding Time Budget**: ~45 minutes for ~26K embeddings (checkpointed)

---

## Tasks

- [ ] **1.0 Embedding Model Setup (TDD)** (1 day)
  - [ ] 1.1 **RED Phase**: Write validation tests FIRST
    - [ ] Create `tests/test_embedding_quality.py`
    - [ ] Write `test_should_retrieve_english_when_hindi_query()`:
      - Test data: Hindi query "कर्म योग क्या है?" should retrieve English "karma yoga" commentaries
      - Target: ≥85% cross-lingual retrieval accuracy
      - Expectation: TEST FAILS (no model implementation yet)
    - [ ] Write `test_should_retrieve_shankaracharya_when_author_query()`:
      - Test data: Query "Shankaracharya on karma" should retrieve only Shankaracharya commentaries
      - Target: ≥90% author-specific search accuracy
      - Expectation: TEST FAILS
    - [ ] Write `test_should_enrich_short_chunks_with_context()`:
      - Test data: Short chunk (<100 chars) "Action is superior." should retrieve with verse context
      - Target: ≥80% retrieval quality for short chunks
      - Expectation: TEST FAILS
    - [ ] Write `test_should_achieve_semantic_similarity_threshold()`:
      - Test data: Sample Q&A pairs from dataset (10 pairs)
      - Target: ≥0.85 average semantic similarity score
      - Expectation: TEST FAILS
  - [ ] 1.2 **RED Phase**: Run tests, verify they FAIL
    ```bash
    pytest tests/test_embedding_quality.py -v
    # Expected: 4 tests FAILED (no model implementation)
    ```
  - [ ] 1.3 **GREEN Phase**: Install sentence-transformers
    - [ ] Add to `pyproject.toml` dependencies:
      ```toml
      sentence-transformers = "^2.2.0"
      torch = "^2.0.0"
      numpy = "^1.24.0"
      ```
    - [ ] Run `uv sync` to install packages
    - [ ] Verify installation: `python -c "from sentence_transformers import SentenceTransformer"`
  - [ ] 1.4 **GREEN Phase**: Create embedding model module
    - [ ] Create `src/bhagavad_gita_chatbot/embeddings/__init__.py`
    - [ ] Add module docstring: "Embedding generation with multilingual-e5-large"
    - [ ] Export components: `__all__ = ["EmbeddingModel", "load_model", "encode"]`
  - [ ] 1.5 **GREEN Phase**: Implement model loading
    - [ ] Create `src/bhagavad_gita_chatbot/embeddings/model.py`
    - [ ] Define `EmbeddingModel` class:
      ```python
      from sentence_transformers import SentenceTransformer
      import numpy as np
      from typing import Optional

      class EmbeddingModel:
          """Wrapper for multilingual-e5-large embedding model.

          Model: intfloat/multilingual-e5-large
          Dimension: 1024
          Batch Size: 32
          Use Case: Cross-lingual retrieval (Hindi ↔ English)
          """
          def __init__(self, model_name: str = "intfloat/multilingual-e5-large"):
              self.model_name = model_name
              self.model: Optional[SentenceTransformer] = None
              self.dimension = 1024
              self.batch_size = 32

          def load(self) -> None:
              """Load model into memory with caching."""
              self.model = SentenceTransformer(self.model_name)

          def encode(self, texts: list[str]) -> np.ndarray:
              """Encode texts to embeddings."""
              if self.model is None:
                  raise RuntimeError("Model not loaded. Call load() first.")
              return self.model.encode(texts, batch_size=self.batch_size)
      ```
    - [ ] Implement `load_model()` helper function:
      ```python
      def load_model() -> EmbeddingModel:
          """Load and cache embedding model."""
          model = EmbeddingModel()
          model.load()
          return model
      ```
  - [ ] 1.6 **GREEN Phase**: Run tests, verify they PASS
    ```bash
    pytest tests/test_embedding_quality.py -v
    # Expected: Some tests may still fail if quality thresholds not met
    # Goal: Model loads and generates embeddings
    ```
  - [ ] 1.7 **REFACTOR Phase**: Add type hints
    - [ ] Add type hints to all functions
    - [ ] Verify with mypy: `mypy src/bhagavad_gita_chatbot/embeddings/model.py`
  - [ ] 1.8 **REFACTOR Phase**: Add input validation
    - [ ] Validate `texts` parameter (non-empty list, all strings)
    - [ ] Validate batch size (1-128 range)
    - [ ] Raise `ValueError` for invalid inputs
  - [ ] 1.9 **REFACTOR Phase**: Add error handling
    - [ ] Wrap model loading in try/except (handle download failures)
    - [ ] Wrap encoding in try/except (handle OOM errors)
    - [ ] Add exponential backoff retry for transient errors
    - [ ] Log all errors with context
  - [ ] 1.10 **REFACTOR Phase**: Add logging
    - [ ] Log model loading start/completion
    - [ ] Log encoding operations (batch size, time taken)
    - [ ] Log cache hits/misses
  - [ ] 1.11 Write unit tests
    - [ ] Create `tests/test_embeddings.py`
    - [ ] `test_should_load_model_successfully()`
    - [ ] `test_should_encode_single_text()`
    - [ ] `test_should_encode_batch_of_texts()`
    - [ ] `test_should_return_correct_embedding_dimension()` (1024)
    - [ ] `test_should_raise_error_when_model_not_loaded()`
    - [ ] `test_should_raise_error_for_empty_text_list()`
    - [ ] `test_should_handle_batch_size_correctly()`
  - [ ] 1.12 Verify tests pass after refactoring
    ```bash
    pytest tests/test_embeddings.py -v
    # Expected: All tests PASS
    ```

- [ ] **2.0 Context-Aware Embedding Templates** (1 day)
  - [ ] 2.1 Create templates module
    - [ ] Create `src/bhagavad_gita_chatbot/embeddings/templates.py`
    - [ ] Import types: `from bhagavad_gita_chatbot.data.models import Verse, Commentary`
    - [ ] Add module docstring explaining template benefits (+38% precision, +129% cross-lingual)
  - [ ] 2.2 Implement verse template function
    - [ ] Define `def format_verse_for_embedding(verse: Verse) -> str:`
    - [ ] Template format:
      ```python
      template = (
          f"Chapter {verse.chapter} Verse {verse.verse} | "
          f"Sanskrit: {verse.text.sanskrit} | "
          f"Transliteration: {verse.text.transliteration} | "
          f"English: {verse.text.english} | "
          f"Hindi: {verse.text.hindi}"
      )
      ```
    - [ ] Add defensive coding (validate verse object, handle missing fields)
    - [ ] Add type hints
  - [ ] 2.3 Implement commentary template function
    - [ ] Define `def format_commentary_for_embedding(commentary: dict, verse: Verse) -> str:`
    - [ ] Extract verse_id, author, type from commentary
    - [ ] Template format:
      ```python
      template = (
          f"Chapter {verse.chapter} Verse {verse.verse} ({verse_id}) | "
          f"{author}'s {commentary_type} | "
          f"Verse: {verse.text.english} | "
          f"Commentary: {commentary['text']} | "
          f"Concepts: {', '.join(keywords)}"
      )
      ```
    - [ ] Add author name for author-specific search
    - [ ] Add verse context for short chunk enrichment
    - [ ] Add defensive coding
  - [ ] 2.4 Implement Q&A template function
    - [ ] Define `def format_qa_for_embedding(qa_pair: dict) -> str:`
    - [ ] Template format:
      ```python
      template = (
          f"Question: {qa_pair['question']} | "
          f"Related Verses: {', '.join(qa_pair['related_verses'])} | "
          f"Answer: {qa_pair['answer'][:200]} | "
          f"Topics: {', '.join(qa_pair['keywords'])}"
      )
      ```
    - [ ] Add defensive coding
  - [ ] 2.5 Write template tests
    - [ ] Create `tests/test_embedding_templates.py`
    - [ ] `test_should_format_verse_with_all_languages()`:
      - Test with verse containing sanskrit, transliteration, english, hindi
      - Verify all fields present in output
    - [ ] `test_should_format_commentary_with_author_context()`:
      - Test with all 22 scholars
      - Verify author name appears in template
      - Verify verse context included
    - [ ] `test_should_format_qa_with_related_verses()`:
      - Test with sample Q&A pair
      - Verify question, answer, verses all included
    - [ ] `test_should_handle_missing_fields_gracefully()`:
      - Test with incomplete data
      - Verify no crashes, uses defaults
    - [ ] `test_should_handle_special_characters()`:
      - Test with Sanskrit Unicode, IAST diacritics
      - Verify proper encoding
  - [ ] 2.6 Verify output format consistency
    - [ ] Run tests: `pytest tests/test_embedding_templates.py -v`
    - [ ] Manually inspect sample outputs
  - [ ] 2.7 Verify templates produce `VerseData`-compatible metadata
    - [ ] Check template outputs can be parsed back to `VerseData` schema
    - [ ] Verify chapter, verse, author extractable from template

- [ ] **3.0 Chunk Size Optimization** (1 day)
  - [ ] 3.1 Create chunker module
    - [ ] Create `src/bhagavad_gita_chatbot/embeddings/chunker.py`
    - [ ] Import templates from `templates.py`
    - [ ] Add module docstring explaining chunk optimization strategy
  - [ ] 3.2 Write chunk optimization tests
    - [ ] Create `tests/test_chunker.py`
    - [ ] `test_should_enrich_short_chunks_under_100_chars()`:
      - Input: "Action is superior." (22 chars)
      - Expected: Enriched with verse context
      - Verify output >100 chars
    - [ ] `test_should_pass_through_optimal_chunks()`:
      - Input: Commentary chunk 100-1,200 chars
      - Expected: Minimal processing, verse anchor added
      - Verify output close to input length
    - [ ] `test_should_split_long_chunks_over_1200_chars()`:
      - Input: Commentary chunk 2,500 chars
      - Expected: Split into 2-3 chunks with 100-char overlap
      - Verify all chunks <1,200 chars
      - Verify overlap exists between chunks
    - [ ] `test_should_preserve_context_in_split_chunks()`:
      - Input: Long chunk with semantic boundaries
      - Expected: Splits at sentence boundaries
      - Verify no mid-sentence cuts
  - [ ] 3.3 Implement short chunk enrichment
    - [ ] Define `def enrich_short_chunk(text: str, verse: Verse) -> str:`
    - [ ] Strategy: Add verse context from template
    - [ ] Target: ~2,490 chunks
    - [ ] Return enriched text (>100 chars)
    - [ ] Add defensive coding
  - [ ] 3.4 Implement optimal chunk handler
    - [ ] Define `def process_optimal_chunk(text: str, verse_id: str) -> str:`
    - [ ] Strategy: Add verse anchor (minimal processing)
    - [ ] Target: ~14,428 chunks
    - [ ] Return text with anchor
    - [ ] Add defensive coding
  - [ ] 3.5 Implement long chunk splitter
    - [ ] Define `def split_long_chunk(text: str, max_size: int = 1200, overlap: int = 100) -> list[str]:`
    - [ ] Strategy:
      - Split at sentence boundaries (look for ". ", "। ", "? ", "! ")
      - Maintain 100-char overlap between chunks
      - Ensure no chunk >1,200 chars
    - [ ] Target: ~3,895 chunks → ~6,000 after splitting
    - [ ] Return list of split chunks
    - [ ] Add defensive coding
  - [ ] 3.6 Create main optimization function
    - [ ] Define `def optimize_chunk(text: str, verse: Verse) -> list[str]:`
    - [ ] Decision logic:
      ```python
      if len(text) < 100:
          return [enrich_short_chunk(text, verse)]
      elif len(text) <= 1200:
          return [process_optimal_chunk(text, verse.verse_id)]
      else:
          return split_long_chunk(text)
      ```
  - [ ] 3.7 Test on sample from each category
    - [ ] Load sample short chunks from Task 3.2 output
    - [ ] Load sample optimal chunks
    - [ ] Load sample long chunks
    - [ ] Run optimization
    - [ ] Verify output quality
  - [ ] 3.8 Validate context preservation
    - [ ] Manual review of split chunks
    - [ ] Verify overlaps make sense
    - [ ] Verify no semantic breaks mid-sentence

- [ ] **4.0 Batch Embedding Generation** (1.5 days)
  - [ ] 4.1 Create generator module
    - [ ] Create `src/bhagavad_gita_chatbot/embeddings/generator.py`
    - [ ] Import model, templates, chunker
    - [ ] Import tqdm for progress tracking
    - [ ] Add module docstring
  - [ ] 4.2 Implement batch processing infrastructure
    - [ ] Define `class EmbeddingGenerator`:
      ```python
      class EmbeddingGenerator:
          def __init__(self, model: EmbeddingModel, batch_size: int = 32):
              self.model = model
              self.batch_size = batch_size
              self.cache: dict[str, np.ndarray] = {}
              self.checkpoint_interval = 1000

          def generate_batch(self, texts: list[str]) -> list[np.ndarray]:
              """Generate embeddings for batch with progress tracking."""
              embeddings = []
              for i in tqdm(range(0, len(texts), self.batch_size)):
                  batch = texts[i:i + self.batch_size]
                  batch_embeddings = self.model.encode(batch)
                  embeddings.extend(batch_embeddings)
              return embeddings
      ```
    - [ ] Add progress tracking with tqdm
    - [ ] Add defensive coding
  - [ ] 4.3 Implement checkpointing system
    - [ ] Define `def save_checkpoint(embeddings: list, metadata: list, checkpoint_path: str) -> None:`
    - [ ] Save every 1,000 embeddings to disk
    - [ ] Store as: `checkpoint_embeddings_{timestamp}.pkl`
    - [ ] Include metadata (chapter, verse, author, etc.)
  - [ ] 4.4 Implement resume from checkpoint
    - [ ] Define `def load_checkpoint(checkpoint_path: str) -> tuple[list, list]:`
    - [ ] Load last checkpoint if exists
    - [ ] Resume from last saved index
    - [ ] Skip already-generated embeddings
  - [ ] 4.5 Implement error handling with retry
    - [ ] Wrap embedding generation in try/except
    - [ ] Retry with exponential backoff: 1s, 2s, 4s
    - [ ] Log failures for manual review
    - [ ] Save partial results before crash
  - [ ] 4.6 Implement embedding cache
    - [ ] Define `def get_cached_embedding(text: str) -> Optional[np.ndarray]:`
    - [ ] Hash text → lookup in cache
    - [ ] Return cached embedding if exists
    - [ ] Store new embeddings in cache
    - [ ] Cache size limit: 10K embeddings (LRU eviction)
  - [ ] 4.7 Generate verse embeddings
    - [ ] Load 719 verses from Task 3.1 output
    - [ ] Apply verse template: `format_verse_for_embedding(verse)`
    - [ ] Generate embeddings
    - [ ] Save with metadata:
      ```python
      metadata = {
          "type": "verse",
          "chapter": verse.chapter,
          "verse": verse.verse,
          "verse_id": verse.verse_id,
          "language": "multilingual",
          "source": "Bhagwat-Gita-Infinity"
      }
      ```
    - [ ] Checkpoint every 200 verses
  - [ ] 4.8 Generate commentary embeddings
    - [ ] Load 20,813 chunks from Task 3.2 flattened index
    - [ ] Apply chunk optimization: `optimize_chunk(text, verse)`
    - [ ] Apply commentary template for each chunk
    - [ ] Generate embeddings (~22,000 after chunking)
    - [ ] Save with metadata:
      ```python
      metadata = {
          "type": "commentary",
          "chapter": commentary["chapter"],
          "verse": commentary["verse"],
          "verse_id": commentary["verse_id"],
          "author": commentary["author"],
          "commentary_type": commentary["type"],
          "source": "Bhagwat-Gita-Infinity"
      }
      ```
    - [ ] Checkpoint every 1,000 commentaries
  - [ ] 4.9 Generate Q&A embeddings
    - [ ] Load 3,500 Q&A pairs from Bhagavad-Gita-QA dataset
    - [ ] Apply Q&A template: `format_qa_for_embedding(qa_pair)`
    - [ ] Generate embeddings
    - [ ] Save with metadata:
      ```python
      metadata = {
          "type": "qa",
          "question": qa_pair["question"],
          "language": qa_pair["language"],  # en, hi, gu
          "related_verses": qa_pair["related_verses"],
          "source": "Bhagavad-Gita-QA"
      }
      ```
    - [ ] Checkpoint every 1,000 Q&A pairs
  - [ ] 4.10 Monitor generation time
    - [ ] Track start time
    - [ ] Log progress every 1,000 embeddings
    - [ ] Estimate remaining time
    - [ ] Target: <45 minutes total for ~26K embeddings
  - [ ] 4.11 Run full validation test suite
    - [ ] Cross-lingual retrieval ≥85%: `test_should_retrieve_english_when_hindi_query()`
    - [ ] Author-specific search ≥90%: `test_should_retrieve_shankaracharya_when_author_query()`
    - [ ] Short chunk context ≥80%: `test_should_enrich_short_chunks_with_context()`
    - [ ] Semantic similarity ≥0.85: `test_should_achieve_semantic_similarity_threshold()`
    - [ ] Run: `pytest tests/test_embedding_quality.py -v`
  - [ ] 4.12 Write generator tests
    - [ ] Create `tests/test_embedding_generator.py`
    - [ ] `test_should_generate_embeddings_in_batches()`
    - [ ] `test_should_save_checkpoint_every_1000_embeddings()`
    - [ ] `test_should_resume_from_checkpoint()`
    - [ ] `test_should_cache_embeddings()`
    - [ ] `test_should_retry_on_error()`
    - [ ] `test_should_generate_verse_embeddings_with_metadata()`
    - [ ] `test_should_generate_commentary_embeddings_with_metadata()`

- [ ] **5.0 Vector Database Indexing** (0.5 days)
  - [ ] 5.1 Create vector DB module
    - [ ] Create `src/bhagavad_gita_chatbot/vector_db/__init__.py`
    - [ ] Add module docstring
    - [ ] Export components: `__all__ = ["ChromaClient", "search_verses"]`
  - [ ] 5.2 Implement Chroma client wrapper
    - [ ] Create `src/bhagavad_gita_chatbot/vector_db/chroma_client.py`
    - [ ] Import Chroma: `import chromadb`
    - [ ] Import types: `from bhagavad_gita_chatbot.core.types import VerseData`
    - [ ] Define `class ChromaClient`:
      ```python
      class ChromaClient:
          """Wrapper for Chroma vector database.

          Collections:
          - verses: 719 verse embeddings
          - commentaries: ~22,000 commentary embeddings
          - qa_pairs: 3,500 Q&A embeddings
          """
          def __init__(self, persist_directory: str = "./data/chroma"):
              self.client = chromadb.PersistentClient(path=persist_directory)
              self.collections = {}

          def create_collection(self, name: str) -> None:
              """Create or get collection."""
              self.collections[name] = self.client.get_or_create_collection(name)
      ```
  - [ ] 5.3 Create collection: verses
    - [ ] Define collection schema
    - [ ] Create collection: `client.create_collection("verses")`
    - [ ] Index 719 verse embeddings
    - [ ] Add metadata (chapter, verse, verse_id, language)
  - [ ] 5.4 Create collection: commentaries
    - [ ] Define collection schema
    - [ ] Create collection: `client.create_collection("commentaries")`
    - [ ] Index ~22,000 commentary embeddings
    - [ ] Add metadata (chapter, verse, author, type, verse_id)
  - [ ] 5.5 Create collection: qa_pairs
    - [ ] Define collection schema
    - [ ] Create collection: `client.create_collection("qa_pairs")`
    - [ ] Index 3,500 Q&A embeddings
    - [ ] Add metadata (question, language, related_verses)
  - [ ] 5.6 Implement metadata filtering
    - [ ] Define `def search_with_filter(collection: str, query: str, filters: dict, top_k: int = 5) -> list[VerseData]:`
    - [ ] Filter by chapter (1-18)
    - [ ] Filter by verse number
    - [ ] Filter by author (22 scholars)
    - [ ] Filter by language (en, hi, sa)
    - [ ] Combine filters with AND logic
  - [ ] 5.7 Index all ~26,000 embeddings
    - [ ] Load generated embeddings from Task 4.0
    - [ ] Index verses collection
    - [ ] Index commentaries collection
    - [ ] Index qa_pairs collection
    - [ ] Verify counts: 719 + ~22,000 + 3,500 = ~26,219 total
  - [ ] 5.8 Implement search functionality
    - [ ] Define `def search(query: str, collection: str, top_k: int = 5) -> list[VerseData]:`
    - [ ] Generate query embedding
    - [ ] Search collection
    - [ ] Return results as `list[VerseData]` (conforming to schema from `core/types.py`)
    - [ ] Map Chroma results to `VerseData`:
      ```python
      verse_data: VerseData = {
          "chapter": metadata["chapter"],
          "verse": metadata["verse"],
          "sanskrit": metadata.get("sanskrit", ""),
          "transliteration": metadata.get("transliteration", ""),
          "english": metadata.get("english", ""),
          "hindi": metadata.get("hindi", ""),
          "similarity": distance,  # Cosine similarity
          "author": metadata.get("author", "Original Verse"),
          "type": metadata.get("type", "verse"),
          "metadata": metadata
      }
      ```
  - [ ] 5.9 Write vector DB tests
    - [ ] Create `tests/test_vector_db.py`
    - [ ] `test_should_create_collections_successfully()`
    - [ ] `test_should_index_verse_embeddings()`
    - [ ] `test_should_search_and_return_verse_data_schema()`:
      - Search for "karma yoga"
      - Verify results conform to `VerseData` schema
      - Verify all required fields present
    - [ ] `test_should_filter_by_chapter()`:
      - Search with filter: `{"chapter": 2}`
      - Verify all results from chapter 2
    - [ ] `test_should_filter_by_author()`:
      - Search with filter: `{"author": "Shankaracharya"}`
      - Verify all results from Shankaracharya
    - [ ] `test_should_respect_top_k_parameter()`:
      - Search with `top_k=3`
      - Verify exactly 3 results returned
  - [ ] 5.10 Test search performance
    - [ ] Run benchmark: 100 random queries
    - [ ] Measure P95 latency
    - [ ] Target: <100ms for 95th percentile
    - [ ] Log results
  - [ ] 5.11 Create database backup script
    - [ ] Define `scripts/backup_vector_db.sh`
    - [ ] Backup Chroma directory
    - [ ] Compress backup: `tar -czf chroma_backup_{date}.tar.gz data/chroma/`
    - [ ] Test restore procedure

- [ ] **6.0 Q&A Dataset Preparation** (Parallel with 4.0-5.0, 0.5 days)
  - [ ] 6.1 Parse Bhagavad-Gita-QA CSV files
    - [ ] Load English CSV (1,500 pairs)
    - [ ] Load Hindi CSV (1,000 pairs)
    - [ ] Load Gujarati CSV (1,000 pairs)
    - [ ] Total: 3,500 Q&A pairs
    - [ ] Validate CSV structure (question, answer, related_verses columns)
  - [ ] 6.2 Create stratified test sets by chapter
    - [ ] Extract chapter references from `related_verses` field
    - [ ] Group by chapter (1-18)
    - [ ] Verify all chapters represented
    - [ ] Create balanced test split (80/20 train/test)
  - [ ] 6.3 Validate ground truth verse references
    - [ ] Parse verse references (e.g., "BG 2.47", "Chapter 3, Verse 19")
    - [ ] Verify verses exist in dataset
    - [ ] Flag missing verses for manual review
  - [ ] 6.4 Save in `data/qa_dataset/` with metadata
    - [ ] Structure:
      ```
      data/qa_dataset/
      ├── train/
      │   ├── english.json
      │   ├── hindi.json
      │   └── gujarati.json
      ├── test/
      │   ├── english.json
      │   ├── hindi.json
      │   └── gujarati.json
      └── metadata.json (chapter distribution, language counts, etc.)
      ```
    - [ ] Save as JSON for easy loading
    - [ ] Include metadata (language, chapter, verse_count, etc.)

---

## Success Criteria

- ✅ All embedding quality tests pass:
  - Cross-lingual retrieval ≥85%
  - Author-specific search ≥90%
  - Short chunk context ≥80%
  - Semantic similarity ≥0.85
- ✅ ~26,000 embeddings generated and indexed in Chroma
  - 719 verses ✓
  - ~22,000 commentaries ✓
  - 3,500 Q&A pairs ✓
- ✅ Vector search returns results conforming to `VerseData` schema from `core/types.py`
- ✅ Search latency <100ms for 95th percentile queries
- ✅ Test coverage ≥90%:
  ```bash
  pytest --cov=src/bhagavad_gita_chatbot/embeddings --cov=src/bhagavad_gita_chatbot/vector_db --cov-report=html
  ```
- ✅ All tests pass:
  ```bash
  pytest tests/test_embeddings.py tests/test_embedding_templates.py tests/test_chunker.py tests/test_embedding_generator.py tests/test_embedding_quality.py tests/test_vector_db.py -v
  ```
- ✅ 0 Ruff issues:
  ```bash
  ruff check src/bhagavad_gita_chatbot/embeddings/ src/bhagavad_gita_chatbot/vector_db/
  ```

---

## Dependencies

**Blocked By**:
- Task List 0003 (Common Schema) - must complete first ✅
- Tasks 3.1-3.2 (Data Parsing & Preprocessing) - completed 2025-10-09 ✅

**Blocks**:
- Task 4.0 (Retrieval Agent) - needs vector DB
- Task 5.0 (Classification Agent) - needs vector DB for routing
- All subsequent agent tasks

**Parallel With**:
- Task List 0004 (Chainlit UI) 🔵 - runs simultaneously

---

## Coordination Protocol

**Daily Sync** (5 minutes):
- Progress check with Chainlit agent
- Blocker identification
- Schema change requests (escalate if needed)

**PR Schedule**:
- Chainlit: Odd days (Days 1, 3, 5)
- Data: Even days (Days 2, 4)
- Reduces context switching for reviewer

**Integration Test** (Day 5 afternoon):
- Create `tests/integration/test_chainlit_with_real_data.py`
- Test Chainlit UI with real vector DB results
- Verify schema compatibility

---

## Integration Test Plan (Day 5)

- [ ] **Day 5 Morning**: Complete Task 6.0 independently
  - All tests passing
  - 0 Ruff issues
  - Coverage ≥90%
  - All ~26K embeddings indexed

- [ ] **Day 5 Afternoon**: Integration test with Chainlit UI
  - [ ] Create `tests/integration/test_chainlit_with_real_data.py`
  - [ ] Import Chainlit UI from Task List 0004
  - [ ] Import vector DB client from this task list
  - [ ] Test: Chainlit can display real `VerseData` from vector DB search
    ```python
    def test_should_display_real_verse_data_in_chainlit():
        # Search vector DB
        results = search_verses("karma yoga", top_k=3)

        # Verify results conform to VerseData schema
        for result in results:
            assert "chapter" in result
            assert "verse" in result
            assert "sanskrit" in result
            # ... verify all VerseData fields

        # Pass to Chainlit UI (verify no type errors)
        # This will be tested when Chainlit agent integrates
    ```
  - [ ] Test: Schema compatibility (mock `WorkflowState` ↔ real `VerseData`)
    ```python
    def test_should_match_schema_between_mock_and_real():
        # Get mock VerseData from Chainlit
        mock_verse = get_mock_verse_from_chainlit()

        # Get real VerseData from vector DB
        real_verse = search_verses("BG 2.47", top_k=1)[0]

        # Verify same schema (all keys match)
        assert set(mock_verse.keys()) == set(real_verse.keys())
    ```
  - [ ] Test: UI displays multilingual fields correctly
    ```python
    def test_should_display_multilingual_fields():
        results = search_verses("karma", top_k=1)
        verse = results[0]

        # Verify multilingual fields present
        assert verse["sanskrit"] != ""
        assert verse["english"] != ""
        assert verse["hindi"] != ""
        assert verse["transliteration"] != ""
    ```

- [ ] **Day 5 Evening**: Merge to main
  - Both task lists marked complete
  - Phase 3 (Agent Development) ready to start Day 6

---

**Estimated Time**: 5 days
**Subagent Role**: Data Engineer
**Status**: Ready to execute after Task List 0003 complete
