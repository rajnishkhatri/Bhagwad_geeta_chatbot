# Vector Database Module

Vector database interfaces for semantic search and retrieval.

## Overview

This module provides interfaces and implementations for storing and retrieving
embeddings using various vector database backends:

- **ChromaDB** (default, local)
- **Pinecone** (cloud, production)
- **Qdrant** (self-hosted, scalable)

## Components

### VectorDBBackup

Backup and recovery system for vector databases.

**Features**:
- Compressed tar.gz archives
- Metadata and checksums
- Incremental backups
- Restore verification

**Usage**:
```python
from bhagavad_gita_chatbot.vector_db import VectorDBBackup

backup = VectorDBBackup()

# Create backup
info = backup.create_backup(
    db_path="./data/chroma_db",
    backup_dir="./backups"
)

# Restore from backup
success = backup.restore_backup(
    backup_path=info.backup_path,
    restore_path="./data/chroma_db_restored"
)
```

### ChromaStore (Planned)

ChromaDB implementation for local vector storage.

**Features**:
- Fast local storage
- ACID transactions
- No external dependencies
- Perfect for development

### Models

#### SearchQuery

Query model for semantic search.

**Fields**:
- `query_text`: str - Query text
- `top_k`: int - Number of results (default: 5)
- `filters`: Optional[Dict[str, Any]] - Metadata filters
- `score_threshold`: Optional[float] - Minimum similarity

**Example**:
```python
query = SearchQuery(
    query_text="What is karma yoga?",
    top_k=10,
    filters={"chapter": 3},
    score_threshold=0.7
)
```

#### SearchResult

Result from semantic search.

**Fields**:
- `chunk_id`: str - Identifier of matched chunk
- `text`: str - Matched text content
- `score`: float - Similarity score (0.0-1.0)
- `metadata`: Dict[str, Any] - Associated metadata
- `distance`: float - Distance metric

#### BackupInfo

Metadata for database backups.

**Fields**:
- `backup_path`: str
- `timestamp`: str (ISO 8601)
- `db_size_mb`: float
- `backup_size_mb`: float
- `num_records`: int
- `checksum`: str (SHA-256)

## Configuration

```python
from bhagavad_gita_chatbot.core import Settings

settings = Settings()

# Vector DB configuration
settings.vector_db_provider = "chroma"  # or "pinecone", "qdrant"
settings.vector_db_path = "./data/chroma_db"
settings.vector_db_collection = "bhagavad_gita"
```

## Search Strategies

### Basic Semantic Search

```python
query = SearchQuery(
    query_text="What is karma yoga?",
    top_k=5
)
# Returns top 5 most similar verses
```

### Filtered Search

```python
# Search only in Chapter 2
query = SearchQuery(
    query_text="What is karma yoga?",
    top_k=5,
    filters={"chapter": 2}
)

# Search only commentaries by Sivananda
query = SearchQuery(
    query_text="Explain karma yoga",
    top_k=5,
    filters={"content_type": "commentary", "author": "Sivananda"}
)
```

### Score Threshold

```python
# Only return high-quality matches
query = SearchQuery(
    query_text="What is dharma?",
    top_k=10,
    score_threshold=0.75  # Only scores >= 0.75
)
```

### Hybrid Search

Combine exact matching with semantic search:

1. Extract exact verse references (e.g., "BG 2.47")
2. Perform semantic search for concepts
3. Merge and rank results

## Metadata Filters

Support for complex filtering:

```python
filters = {
    "chapter": [2, 3, 4],  # Chapters 2, 3, or 4
    "author": "Sivananda",  # Specific commentator
    "content_type": "commentary",  # Only commentaries
    "language": "en"  # English content only
}
```

## Backup & Recovery

### Create Backup

```python
backup = VectorDBBackup()

info = backup.create_backup(
    db_path="./data/chroma_db",
    backup_dir="./backups"
)

print(f"Backup created: {info.backup_path}")
print(f"Size: {info.backup_size_mb:.2f} MB")
print(f"Records: {info.num_records}")
```

### Restore Backup

```python
success = backup.restore_backup(
    backup_path="./backups/chroma_db_20251011_120000.tar.gz",
    restore_path="./data/chroma_db_restored"
)

if success:
    print("✓ Restore successful!")
```

### Backup Schedule

Recommended backup schedule:
- **Development**: Manual backups before major changes
- **Staging**: Daily backups
- **Production**: Hourly backups + weekly archives

## Performance

### Search Performance

| Operation | Target | Typical |
|-----------|--------|---------|
| Vector search (top-5) | <200ms | ~150ms |
| Vector search (top-50) | <500ms | ~300ms |
| Filtered search | <300ms | ~200ms |
| Hybrid search | <400ms | ~350ms |

### Optimization Tips

1. **Use appropriate top_k**: Smaller = faster
2. **Apply metadata filters**: Reduce search space
3. **Use score thresholds**: Skip low-quality results
4. **Batch queries**: Process multiple queries together

## Testing

```bash
# Run vector DB tests
pytest tests/test_vector_db.py -v

# Run backup tests
pytest tests/test_backup.py -v

# Run with coverage
pytest tests/test_vector_db.py tests/test_backup.py --cov=src/bhagavad_gita_chatbot/vector_db
```

## Supported Backends

### ChromaDB (Default)

**Pros**:
- Fast local storage
- No external dependencies
- Simple setup
- ACID transactions

**Cons**:
- Single machine only
- Limited scalability

**Use for**: Development, small deployments

### Pinecone (Planned)

**Pros**:
- Fully managed cloud service
- Scales automatically
- High availability

**Cons**:
- Requires API key
- Costs money at scale

**Use for**: Production, large scale

### Qdrant (Planned)

**Pros**:
- Self-hosted
- Highly scalable
- Rich filtering

**Cons**:
- Requires setup
- Operational overhead

**Use for**: Production, self-hosted

## Related Documentation

- [API Reference](../../../docs/api-reference.md#vector-db-module)
- [Usage Examples](../../../docs/examples/vector-search-example.py)
- [Developer Guide](../../../docs/developer-guide.md)

---

**Last Updated**: 2025-10-11
