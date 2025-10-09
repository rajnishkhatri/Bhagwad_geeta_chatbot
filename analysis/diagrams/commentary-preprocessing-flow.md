# Commentary Preprocessing Data Flow

This diagram shows the data flow for Task 2.2: Commentary Preprocessing

## Overall Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    INPUT: Gita Dataset                          │
│                                                                 │
│  Bhagwat-Gita-Infinity/                                        │
│  ├── slok/ (719 verse JSON files)                             │
│  └── chapter/ (18 chapter JSON files)                         │
└─────────────────────────────────────────────────────────────────┘
                            ▼
                            │
┌─────────────────────────────────────────────────────────────────┐
│                   TASK 2.1: Data Parsing                        │
│                                                                 │
│  GitaDataParser.load_all_verses()                              │
│  ├── Parse 719 JSON files                                      │
│  ├── Extract verse metadata                                    │
│  └── Load 22 scholars' commentaries                            │
│                                                                 │
│  Output: List[VerseData]                                       │
│  └── 719 verses with nested commentaries                       │
└─────────────────────────────────────────────────────────────────┘
                            ▼
                            │
┌─────────────────────────────────────────────────────────────────┐
│                 TASK 2.2: Commentary Preprocessing              │
│                                                                 │
│  Step 1: Text Normalization                                    │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ TextNormalizer                                            │ │
│  │ ├── Unicode normalization (NFC)                          │ │
│  │ ├── Whitespace cleanup                                   │ │
│  │ ├── Language-specific cleaning:                          │ │
│  │ │   ├── Devanagari (Sanskrit/Hindi)                     │ │
│  │ │   ├── IAST transliteration                            │ │
│  │ │   └── English text                                    │ │
│  └───────────────────────────────────────────────────────────┘ │
│                            ▼                                    │
│  Step 2: Chunk Extraction                                      │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ CommentaryPreprocessor.extract_chunks()                   │ │
│  │                                                           │ │
│  │ For each verse:                                          │ │
│  │   For each commentary:                                   │ │
│  │     For each field (et, ec, ht, hc, sc):                │ │
│  │       ├── Map to (language, content_type)               │ │
│  │       ├── Clean and normalize text                      │ │
│  │       └── Create CommentaryChunk                        │ │
│  │           ├── verse_id: "BG2.47"                        │ │
│  │           ├── chapter: 2                                │ │
│  │           ├── verse: 47                                 │ │
│  │           ├── author: "Swami Sivananda"                 │ │
│  │           ├── text: (cleaned content)                   │ │
│  │           ├── language: "en"/"hi"/"sa"                  │ │
│  │           ├── content_type: "translation"/"commentary"  │ │
│  │           ├── verse_text: (Sanskrit slok)               │ │
│  │           └── transliteration: (IAST)                   │ │
│  └───────────────────────────────────────────────────────────┘ │
│                            ▼                                    │
│  Step 3: Build Flattened Index                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ FlattenedIndex.build_from_verses()                        │ │
│  │                                                           │ │
│  │ Aggregate all chunks:                                    │ │
│  │ └── Total: 20,813 commentary chunks                      │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                            ▼
                            │
┌─────────────────────────────────────────────────────────────────┐
│                    OUTPUT: Flattened Index                      │
│                                                                 │
│  FlattenedIndex                                                │
│  ├── Total Chunks: 20,813                                      │
│  ├── Unique Verses: 719                                        │
│  ├── Unique Authors: 22                                        │
│  │                                                             │
│  ├── Languages:                                                │
│  │   ├── English: 7,871 chunks (37.8%)                        │
│  │   ├── Hindi: 3,595 chunks (17.3%)                          │
│  │   └── Sanskrit: 9,347 chunks (44.9%)                       │
│  │                                                             │
│  └── Content Types:                                            │
│      ├── Translations: 8,609 chunks (41.4%)                   │
│      └── Commentaries: 12,204 chunks (58.6%)                  │
│                                                                 │
│  Export Formats:                                               │
│  ├── JSON: flattened_commentary_index.json (45 MB)            │
│  └── Statistics: index_statistics.json                        │
└─────────────────────────────────────────────────────────────────┘
                            ▼
                            │
┌─────────────────────────────────────────────────────────────────┐
│              NEXT: Task 2.3 - Embedding Generation              │
│                                                                 │
│  Use flattened chunks for:                                     │
│  ├── Generate embeddings for each chunk                        │
│  ├── Store in vector database                                  │
│  └── Enable semantic search                                    │
└─────────────────────────────────────────────────────────────────┘
```

## Data Transformation Example

### Input: Nested Commentary (from VerseData)

```json
{
  "_id": "BG2.47",
  "chapter": 2,
  "verse": 47,
  "slok": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
  "transliteration": "karmaṇy-evādhikāras te mā phaleṣu kadācana",
  "siva": {
    "author": "Swami Sivananda",
    "et": "You have a right to perform your duty only",
    "ec": "This verse emphasizes the importance of action..."
  },
  "chin": {
    "author": "Swami Chinmayananda",
    "et": "Thy right is to work only",
    "ht": "तुम्हारा अधिकार केवल कर्म में है"
  }
}
```

### Output: Flattened Chunks (4 chunks from this verse)

```json
[
  {
    "verse_id": "BG2.47",
    "chapter": 2,
    "verse": 47,
    "author": "Swami Sivananda",
    "text": "You have a right to perform your duty only",
    "language": "en",
    "content_type": "translation",
    "verse_text": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
    "transliteration": "karmaṇy-evādhikāras te mā phaleṣu kadācana"
  },
  {
    "verse_id": "BG2.47",
    "chapter": 2,
    "verse": 47,
    "author": "Swami Sivananda",
    "text": "This verse emphasizes the importance of action...",
    "language": "en",
    "content_type": "commentary",
    "verse_text": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
    "transliteration": "karmaṇy-evādhikāras te mā phaleṣu kadācana"
  },
  {
    "verse_id": "BG2.47",
    "chapter": 2,
    "verse": 47,
    "author": "Swami Chinmayananda",
    "text": "Thy right is to work only",
    "language": "en",
    "content_type": "translation",
    "verse_text": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
    "transliteration": "karmaṇy-evādhikāras te mā phaleṣu kadācana"
  },
  {
    "verse_id": "BG2.47",
    "chapter": 2,
    "verse": 47,
    "author": "Swami Chinmayananda",
    "text": "तुम्हारा अधिकार केवल कर्म में है",
    "language": "hi",
    "content_type": "translation",
    "verse_text": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
    "transliteration": "karmaṇy-evādhikāras te mā phaleṣu kadācana"
  }
]
```

## Index Filtering and Querying

The FlattenedIndex provides powerful filtering capabilities:

```python
# Filter by language
english_chunks = index.filter_by_language("en")
# → 7,871 chunks

# Filter by author
siva_chunks = index.filter_by_author("Sivananda")
# → 1,438 chunks (all Swami Sivananda's commentaries)

# Filter by chapter
chapter2_chunks = index.filter_by_chapter(2)
# → All chunks from Chapter 2 (73 verses)

# Filter by content type
translations = index.filter_by_content_type("translation")
# → 8,609 translation chunks

# Get all chunks for a specific verse
verse_chunks = index.get_chunks_by_verse("BG2.47")
# → All commentary chunks for verse 2.47
```

## Benefits of Flattened Structure

1. **Vector Database Optimization**: Each chunk is independent and can be indexed separately
2. **Semantic Search**: Enable similarity search across all commentaries
3. **Multilingual Retrieval**: Filter by language for targeted queries
4. **Scholar-Specific**: Retrieve commentaries from specific scholars
5. **Content Type Filtering**: Distinguish between translations and commentaries
6. **Full Context**: Each chunk includes verse context for standalone understanding

## Statistics Summary

| Metric | Value |
|--------|-------|
| Input Verses | 719 |
| Output Chunks | 20,813 |
| Expansion Factor | ~29x |
| Scholars | 22 |
| Languages | 3 (en, hi, sa) |
| File Size | 45 MB (JSON) |
| Test Coverage | 92% |

---

**Created**: 2025-10-09
**Task**: 2.2 Commentary Preprocessing
**Status**: ✅ COMPLETED
