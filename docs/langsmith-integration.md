# LangSmith Integration Guide

**Version**: 1.0.0
**Status**: Production Ready
**Last Updated**: 2025-10-11

---

## Table of Contents

1. [Overview](#overview)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Core Components](#core-components)
5. [Usage Examples](#usage-examples)
6. [API Reference](#api-reference)
7. [Configuration](#configuration)
8. [Troubleshooting](#troubleshooting)
9. [Advanced Topics](#advanced-topics)

---

## Overview

The LangSmith integration provides comprehensive evaluation and monitoring capabilities for the Bhagavad Gita Chatbot. It enables:

- **Automated Test Tracing**: All pytest tests automatically log to LangSmith
- **Dataset Management**: Create and manage evaluation datasets
- **Traceable Evaluators**: Evaluation functions with automatic input/output logging
- **Full Observability**: Complete visibility into test runs and evaluations

### Key Features

✅ **Zero-Configuration Tracing** - Just add `--langsmith` flag to pytest
✅ **200 Curated Test Cases** - Pre-defined examples for Tasks 2.1-2.4
✅ **5 Traceable Evaluators** - Cover all data processing and ML tasks
✅ **Comprehensive Metadata** - Capture test duration, markers, outcomes
✅ **Production Ready** - 46 passing tests, full type safety, clean code

### Architecture

```
┌─────────────────────────────────────────┐
│         LangSmith Cloud                 │
│  ┌──────────┐  ┌──────────┐  ┌────────┐│
│  │ Datasets │  │   Runs   │  │ Traces ││
│  └──────────┘  └──────────┘  └────────┘│
└─────────────────────────────────────────┘
                  ↑
                  │ API
                  │
┌─────────────────┴─────────────────────┐
│    Local Project                      │
│  ┌────────────────────────────────┐   │
│  │  Evaluation Infrastructure     │   │
│  │                                │   │
│  │  ┌──────────────────────────┐ │   │
│  │  │ Dataset Manager          │ │   │
│  │  │  - Create datasets       │ │   │
│  │  │  - Add test cases        │ │   │
│  │  │  - Query examples        │ │   │
│  │  └──────────────────────────┘ │   │
│  │                                │   │
│  │  ┌──────────────────────────┐ │   │
│  │  │ Traceable Evaluators     │ │   │
│  │  │  - @traceable decorators │ │   │
│  │  │  - Auto input/output log │ │   │
│  │  │  - Error tracking        │ │   │
│  │  └──────────────────────────┘ │   │
│  │                                │   │
│  │  ┌──────────────────────────┐ │   │
│  │  │ Pytest Plugin            │ │   │
│  │  │  - Automatic test trace  │ │   │
│  │  │  - Metadata capture      │ │   │
│  │  │  - Result logging        │ │   │
│  │  └──────────────────────────┘ │   │
│  └────────────────────────────────┘   │
└───────────────────────────────────────┘
```

---

## Installation

### Prerequisites

- Python 3.9+
- LangSmith account (https://smith.langchain.com)
- API key from LangSmith

### Install Dependencies

The required dependencies are already in `pyproject.toml`:

```toml
dependencies = [
    "langsmith>=0.1.0",
    "langchain>=0.1.0",
    # ... other dependencies
]
```

Install with uv:

```bash
uv sync
```

### Set Up Environment Variables

Create a `.env` file or export environment variables:

```bash
# LangSmith Configuration
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY="your_api_key_here"
export LANGCHAIN_PROJECT="bhagavad-gita-chatbot"
export LANGCHAIN_ENDPOINT="https://api.smith.langchain.com"
```

**Get Your API Key**:
1. Visit https://smith.langchain.com
2. Navigate to Settings → API Keys
3. Create a new API key
4. Copy and save it securely

---

## Quick Start

### 1. Run Tests with LangSmith Tracing

Enable automatic tracing for all tests:

```bash
# Trace all tests
pytest --langsmith

# Trace specific test file
pytest tests/test_embeddings.py --langsmith -v

# Use custom project name
pytest --langsmith --langsmith-project=my-project
```

### 2. Create Evaluation Datasets

Create datasets for your evaluation tasks:

```python
from bhagavad_gita_chatbot.evaluation import create_evaluation_datasets

# Create all datasets (200 examples total)
datasets = create_evaluation_datasets(["2.1", "2.2", "2.3", "2.4"])

print(f"Created {len(datasets)} datasets:")
for task_id, info in datasets.items():
    print(f"  Task {task_id}: {info['example_count']} examples")

# Output:
# Created 4 datasets:
#   Task 2.1: 50 examples
#   Task 2.2: 50 examples
#   Task 2.3: 50 examples
#   Task 2.4: 50 examples
```

### 3. Use Traceable Evaluators

Evaluate your system with automatic tracing:

```python
from bhagavad_gita_chatbot.evaluation.evaluators import (
    evaluate_verse_parsing,
    evaluate_embedding_generation,
    evaluate_vector_search
)

# Evaluate verse parsing (automatically traces to LangSmith)
result = evaluate_verse_parsing("BG2.47")
print(result)
# {'verse_id': 'BG2.47', 'chapter': 2, 'verse': 47, ...}

# Evaluate embedding generation
embed_result = evaluate_embedding_generation(
    text="karma yoga",
    language="en"
)
print(f"Generated {embed_result['dimension']}-dimensional embedding")

# Evaluate vector search
search_result = evaluate_vector_search(
    query="What is karma yoga?",
    top_k=5
)
print(f"Found {search_result['result_count']} results")
```

### 4. View Results in LangSmith

1. Visit https://smith.langchain.com
2. Navigate to your project: `bhagavad-gita-chatbot`
3. Click **Datasets** to see evaluation datasets
4. Click **Runs** to see test executions
5. Click individual runs for detailed traces

---

## Core Components

### 1. Dataset Manager

Manages evaluation datasets in LangSmith.

**Location**: `src/bhagavad_gita_chatbot/evaluation/langsmith_datasets.py`

**Key Classes**:
- `TaskTestCase`: Pydantic model for test case representation
- `DatasetManager`: CRUD operations for datasets

**Usage**:

```python
from bhagavad_gita_chatbot.evaluation.langsmith_datasets import (
    DatasetManager,
    TaskTestCase
)

# Initialize manager
manager = DatasetManager(project_name="my-project")

# Create dataset
dataset_id = manager.create_dataset(
    dataset_name="custom-evaluation",
    description="Custom evaluation dataset"
)

# Add test case
test_case = TaskTestCase(
    task_id="2.1",
    test_name="test_verse_parsing",
    inputs={"verse_id": "BG2.47"},
    expected_output={"chapter": 2, "verse": 47},
    metadata={"category": "parsing"}
)
manager.add_example("custom-evaluation", test_case)

# List all datasets
datasets = manager.list_datasets()
for ds in datasets:
    print(f"{ds['name']}: {ds['description']}")
```

### 2. Traceable Evaluators

Evaluation functions with automatic tracing.

**Location**: `src/bhagavad_gita_chatbot/evaluation/evaluators.py`

**Available Evaluators**:

| Function | Purpose | Task |
|----------|---------|------|
| `evaluate_verse_parsing()` | Parse verses and commentaries | 2.1 |
| `evaluate_commentary_preprocessing()` | Text normalization and chunking | 2.2 |
| `evaluate_embedding_generation()` | Generate and validate embeddings | 2.3 |
| `evaluate_vector_search()` | Semantic search and retrieval | 2.4 |
| `evaluate_backup_operation()` | Backup/restore operations | 2.4.4 |

**Usage**:

```python
from bhagavad_gita_chatbot.evaluation.evaluators import *

# Task 2.1: Verse Parsing
result = evaluate_verse_parsing("BG3.35")
# Traces: Input verse_id, output verse data, duration

# Task 2.2: Commentary Preprocessing
result = evaluate_commentary_preprocessing(
    text="  karma yoga  ",
    operation="normalize",
    language="en"
)
# Traces: Input text, normalized output, language

# Task 2.3: Embedding Generation
result = evaluate_embedding_generation(
    text="selfless action",
    language="en"
)
# Traces: Input text, embedding vector, model info

# Task 2.4: Vector Search
result = evaluate_vector_search(
    query="What is dharma?",
    top_k=5,
    filters={"chapter": 2}
)
# Traces: Query, results, similarity scores, filters

# Task 2.4.4: Backup Operations
result = evaluate_backup_operation(
    operation="create",
    db_path="./data/chroma",
    backup_dir="./data/backups"
)
# Traces: Operation type, paths, success status
```

### 3. Pytest Plugin

Automatic test tracing for pytest.

**Location**: `src/bhagavad_gita_chatbot/evaluation/pytest_plugin.py`

**Command-Line Options**:

```bash
# Enable tracing
pytest --langsmith

# Disable tracing
pytest --no-langsmith

# Custom project name
pytest --langsmith --langsmith-project=custom-project
```

**What Gets Traced**:
- Test name and node ID
- Module and class name
- Pytest markers (e.g., `@pytest.mark.evaluation`)
- Test duration
- Test outcome (passed/failed/error)
- Error messages and stack traces (for failures)

**Automatic Features**:
- ✅ No code changes required in test files
- ✅ Works with parametrized tests
- ✅ Captures all pytest hooks
- ✅ Groups tests by module

---

## Usage Examples

### Example 1: Create and Populate Dataset

```python
from bhagavad_gita_chatbot.evaluation import (
    DatasetManager,
    TaskTestCase
)

# Create manager
manager = DatasetManager()

# Create dataset
dataset_id = manager.create_dataset(
    dataset_name="verse-parsing-eval",
    description="Evaluation cases for verse parsing"
)
print(f"Created dataset: {dataset_id}")

# Create test cases
test_cases = [
    TaskTestCase(
        task_id="2.1",
        test_name=f"test_parse_verse_BG{chapter}.{verse}",
        inputs={"verse_id": f"BG{chapter}.{verse}"},
        expected_output={
            "verse_id": f"BG{chapter}.{verse}",
            "chapter": chapter,
            "verse": verse
        }
    )
    for chapter in range(1, 4)
    for verse in range(1, 11)
]

# Add test cases in batch
example_ids = manager.add_examples_batch(
    dataset_name="verse-parsing-eval",
    test_cases=test_cases
)
print(f"Added {len(example_ids)} examples")

# Query examples
examples = manager.get_dataset_examples("verse-parsing-eval")
print(f"Dataset contains {len(examples)} examples")
```

### Example 2: Run Evaluation Loop

```python
from bhagavad_gita_chatbot.evaluation.evaluators import (
    evaluate_verse_parsing
)

# Test cases
verse_ids = ["BG2.47", "BG3.35", "BG6.5", "BG18.78"]

# Evaluate each verse (automatically traces to LangSmith)
results = []
for verse_id in verse_ids:
    result = evaluate_verse_parsing(verse_id)
    results.append(result)
    print(f"Parsed {verse_id}: Chapter {result.get('chapter')}")

# View traces in LangSmith UI
# All 4 evaluations are logged with inputs/outputs/duration
```

### Example 3: Cross-Lingual Evaluation

```python
from bhagavad_gita_chatbot.evaluation.evaluators import (
    evaluate_vector_search
)

# Test cross-lingual retrieval
queries = [
    ("karma yoga", "en", "Hindi query finds English content"),
    ("कर्म योग", "hi", "English query finds Hindi content"),
    ("dharma", "en", "Philosophical term search"),
]

for query, lang, description in queries:
    result = evaluate_vector_search(
        query=query,
        target_language=lang,
        cross_lingual=True,
        top_k=3
    )

    print(f"{description}:")
    print(f"  Query: {query}")
    print(f"  Results: {result['result_count']}")
    print(f"  Top score: {result.get('top_score', 'N/A')}")
    print()

# All evaluations traced to LangSmith with metadata
```

### Example 4: Pytest with Markers

```python
# tests/test_custom_evaluation.py
import pytest
from bhagavad_gita_chatbot.data.parser import GitaDataParser

@pytest.mark.evaluation
@pytest.mark.slow
def test_parse_all_chapters():
    """Test parsing all 18 chapters (marked for evaluation)."""
    parser = GitaDataParser()

    for chapter in range(1, 19):
        chapter_data = parser.load_chapter(chapter)
        assert chapter_data.chapter == chapter
        assert chapter_data.verse_count > 0

# Run with LangSmith tracing
# pytest tests/test_custom_evaluation.py --langsmith -m evaluation
#
# LangSmith will capture:
# - Test name: test_parse_all_chapters
# - Markers: ["evaluation", "slow"]
# - Duration: ~5 seconds
# - Outcome: passed
```

---

## API Reference

### DatasetManager

**`__init__(project_name: str | None = None)`**

Initialize dataset manager.

- **Parameters**:
  - `project_name`: LangSmith project name (defaults to config)
- **Returns**: DatasetManager instance

**`create_dataset(dataset_name: str, description: str = "") -> str`**

Create a new dataset.

- **Parameters**:
  - `dataset_name`: Unique name for dataset
  - `description`: Human-readable description
- **Returns**: Dataset ID (str)
- **Raises**: Exception if dataset creation fails

**`add_example(dataset_name: str, test_case: TaskTestCase) -> str`**

Add single example to dataset.

- **Parameters**:
  - `dataset_name`: Target dataset name
  - `test_case`: TaskTestCase object
- **Returns**: Example ID (str)

**`add_examples_batch(dataset_name: str, test_cases: list[TaskTestCase]) -> list[str]`**

Add multiple examples in batch.

- **Parameters**:
  - `dataset_name`: Target dataset name
  - `test_cases`: List of TaskTestCase objects
- **Returns**: List of example IDs

**`list_datasets() -> list[dict]`**

List all datasets in project.

- **Returns**: List of dataset dicts with id, name, description

**`get_dataset_examples(dataset_name: str) -> list[dict]`**

Get all examples from dataset.

- **Parameters**:
  - `dataset_name`: Dataset name
- **Returns**: List of example dicts with id, inputs, outputs, metadata

**`delete_dataset(dataset_name: str) -> bool`**

Delete a dataset.

- **Parameters**:
  - `dataset_name`: Dataset to delete
- **Returns**: True if successful

### Traceable Evaluators

**`evaluate_verse_parsing(verse_id: str) -> dict`**

Evaluate verse parsing (Task 2.1).

- **Parameters**:
  - `verse_id`: Verse identifier (e.g., "BG2.47")
- **Returns**: Dict with verse data or error
- **Traces**: Input verse_id, output verse data, duration

**`evaluate_commentary_preprocessing(...) -> dict`**

Evaluate commentary preprocessing (Task 2.2).

- **Parameters**:
  - `text`: Text to process (optional)
  - `operation`: "normalize" | "extract_chunks" | "create_index"
  - `language`: "en" | "hi" | "sa"
  - `verse`: VerseData object (optional)
  - `verses`: List of VerseData (optional)
- **Returns**: Dict with operation results
- **Traces**: Operation type, inputs, outputs, errors

**`evaluate_embedding_generation(...) -> dict`**

Evaluate embedding generation (Task 2.3).

- **Parameters**:
  - `text`: Text to embed (optional)
  - `language`: Language code
  - `verse`: VerseData object (optional)
  - `operation`: "generate_text_embedding" | "generate_verse_embedding"
  - `template`: "basic" | "context_aware"
- **Returns**: Dict with embedding and metadata
- **Traces**: Input text, embedding vector, model info, dimension

**`evaluate_vector_search(...) -> dict`**

Evaluate vector search (Task 2.4).

- **Parameters**:
  - `query`: Search query (required)
  - `top_k`: Number of results (default: 5)
  - `filters`: Metadata filters (optional)
  - `target_language`: Target language for cross-lingual (optional)
  - `cross_lingual`: Enable cross-lingual search (default: False)
- **Returns**: Dict with search results and metrics
- **Traces**: Query, results, scores, filters, languages

**`evaluate_backup_operation(...) -> dict`**

Evaluate backup/restore operations (Task 2.4.4).

- **Parameters**:
  - `operation`: "create" | "restore" | "validate" | "list"
  - `db_path`: Database path (for create)
  - `backup_dir`: Backup directory (for create/list)
  - `backup_path`: Backup file path (for restore/validate)
  - `restore_dir`: Restore directory (for restore)
- **Returns**: Dict with operation results
- **Traces**: Operation type, paths, success status, metadata

### Pytest Plugin

**Command-Line Options**:

```bash
--langsmith              # Enable LangSmith tracing
--no-langsmith           # Disable LangSmith tracing
--langsmith-project=NAME # Override project name
```

**Pytest Hooks**:

- `pytest_addoption(parser)`: Adds CLI options
- `pytest_configure(config)`: Initializes LangSmith client
- `pytest_runtest_protocol(item, nextitem)`: Captures test metadata
- `pytest_runtest_makereport(item, call)`: Logs test results

---

## Configuration

### Environment Variables

```bash
# Required
LANGCHAIN_TRACING_V2=true                          # Enable tracing
LANGCHAIN_API_KEY=your_api_key_here                # Your API key

# Optional
LANGCHAIN_PROJECT=bhagavad-gita-chatbot            # Project name
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com # API endpoint
```

### Config File

Configuration is managed via `src/bhagavad_gita_chatbot/core/config.py`:

```python
class Settings(BaseSettings):
    # LangSmith Configuration
    langchain_tracing_v2: bool = Field(default=True)
    langchain_endpoint: str = Field(
        default="https://api.smith.langchain.com"
    )
    langchain_api_key: str = Field(default="")
    langchain_project: str = Field(
        default="bhagavad-gita-chatbot"
    )

    class Config:
        env_file = ".env"
```

### Programmatic Configuration

```python
from bhagavad_gita_chatbot.core.config import Settings

# Load settings
settings = Settings()

# Access configuration
print(f"Project: {settings.langchain_project}")
print(f"Tracing enabled: {settings.langchain_tracing_v2}")

# Override settings
settings = Settings(
    langchain_project="custom-project",
    langchain_tracing_v2=True
)
```

---

## Troubleshooting

### Common Issues

**Issue**: Tests run but nothing appears in LangSmith

**Solution**:
1. Verify API key is set: `echo $LANGCHAIN_API_KEY`
2. Check tracing is enabled: `echo $LANGCHAIN_TRACING_V2`
3. Ensure you're using `--langsmith` flag: `pytest --langsmith`
4. Check network connectivity to LangSmith API

**Issue**: `ModuleNotFoundError: No module named 'langsmith'`

**Solution**:
```bash
# Install dependencies
uv sync

# Verify langsmith is installed
uv pip list | grep langsmith
```

**Issue**: Dataset creation fails with 401 Unauthorized

**Solution**:
1. Verify API key is correct
2. Check API key has not expired
3. Ensure you have access to the LangSmith project
4. Try regenerating API key in LangSmith UI

**Issue**: Pytest plugin not loading

**Solution**:
1. Ensure plugin file exists: `src/bhagavad_gita_chatbot/evaluation/pytest_plugin.py`
2. Check plugin is importable:
   ```python
   import bhagavad_gita_chatbot.evaluation.pytest_plugin
   ```
3. Verify pytest discovers the plugin:
   ```bash
   pytest --trace-config
   ```

### Debug Mode

Enable debug logging:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("bhagavad_gita_chatbot.evaluation")
logger.setLevel(logging.DEBUG)

# Now run your evaluation code
from bhagavad_gita_chatbot.evaluation.evaluators import evaluate_verse_parsing
result = evaluate_verse_parsing("BG2.47")
```

### Verify Installation

Run verification script:

```python
#!/usr/bin/env python3
"""Verify LangSmith integration is working."""

import sys
from bhagavad_gita_chatbot.core.config import Settings

def verify_installation():
    """Verify LangSmith integration setup."""

    print("Checking LangSmith integration...")

    # Check settings
    settings = Settings()

    checks = [
        ("Tracing enabled", settings.langchain_tracing_v2),
        ("API key set", bool(settings.langchain_api_key)),
        ("Project name set", bool(settings.langchain_project)),
    ]

    all_passed = True
    for check_name, check_result in checks:
        status = "✅" if check_result else "❌"
        print(f"{status} {check_name}")
        if not check_result:
            all_passed = False

    # Try importing modules
    try:
        from bhagavad_gita_chatbot.evaluation import (
            DatasetManager,
            create_evaluation_datasets
        )
        print("✅ Dataset manager importable")
    except ImportError as e:
        print(f"❌ Dataset manager import failed: {e}")
        all_passed = False

    try:
        from bhagavad_gita_chatbot.evaluation.evaluators import (
            evaluate_verse_parsing
        )
        print("✅ Evaluators importable")
    except ImportError as e:
        print(f"❌ Evaluators import failed: {e}")
        all_passed = False

    if all_passed:
        print("\n✅ All checks passed!")
        return 0
    else:
        print("\n❌ Some checks failed. See above.")
        return 1

if __name__ == "__main__":
    sys.exit(verify_installation())
```

Run with:
```bash
python verify_langsmith.py
```

---

## Advanced Topics

### Custom Test Cases

Create custom test cases for your specific needs:

```python
from bhagavad_gita_chatbot.evaluation.langsmith_datasets import (
    TaskTestCase,
    DatasetManager
)

# Custom test case
custom_case = TaskTestCase(
    task_id="custom",
    test_name="test_multilingual_search",
    inputs={
        "query": "कर्म योग",
        "target_language": "en",
        "expected_concepts": ["karma", "yoga", "action"]
    },
    expected_output={
        "top_results_contain_concepts": True,
        "cross_lingual_accuracy": ">=0.85"
    },
    metadata={
        "category": "cross_lingual",
        "priority": "high",
        "test_type": "integration"
    }
)

# Add to dataset
manager = DatasetManager()
manager.add_example("custom-evaluation", custom_case)
```

### Batch Evaluation

Run evaluations in batch for performance:

```python
from bhagavad_gita_chatbot.evaluation.evaluators import (
    evaluate_verse_parsing
)
from concurrent.futures import ThreadPoolExecutor

# Verse IDs to evaluate
verse_ids = [f"BG{ch}.{v}" for ch in range(1, 19) for v in range(1, 11)]

# Batch evaluation with threading
def evaluate_batch(verse_ids, max_workers=5):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(evaluate_verse_parsing, verse_ids))
    return results

# Run evaluation
results = evaluate_batch(verse_ids)
print(f"Evaluated {len(results)} verses")

# All evaluations are traced to LangSmith
```

### Custom Evaluators

Create your own traceable evaluators:

```python
from langsmith import traceable

@traceable(name="evaluate_custom_feature", run_type="chain")
def evaluate_custom_feature(input_data: dict) -> dict:
    """Custom evaluator with automatic tracing.

    Args:
        input_data: Input parameters for evaluation

    Returns:
        Dict with evaluation results

    Traces:
        - Input parameters
        - Processing steps
        - Output results
        - Duration
    """
    try:
        # Your evaluation logic here
        result = process_custom_feature(input_data)

        return {
            "success": True,
            "result": result,
            "input": input_data
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "input": input_data
        }

# Use it
result = evaluate_custom_feature({"param": "value"})
# Automatically traced to LangSmith!
```

### Integration with CI/CD

Run evaluations in CI/CD pipeline:

```yaml
# .github/workflows/evaluation.yml
name: LangSmith Evaluation

on:
  push:
    branches: [main]
  pull_request:

jobs:
  evaluate:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        pip install uv
        uv sync

    - name: Run evaluations
      env:
        LANGCHAIN_API_KEY: ${{ secrets.LANGCHAIN_API_KEY }}
        LANGCHAIN_TRACING_V2: true
        LANGCHAIN_PROJECT: bhagavad-gita-chatbot-ci
      run: |
        pytest --langsmith -v

    - name: Check evaluation results
      run: |
        echo "Check LangSmith for results"
        echo "Project: bhagavad-gita-chatbot-ci"
```

### Performance Optimization

Optimize LangSmith integration for large test suites:

```python
from bhagavad_gita_chatbot.evaluation.langsmith_datasets import (
    DatasetManager
)

# Batch operations are more efficient
manager = DatasetManager()

# Instead of:
# for test_case in test_cases:
#     manager.add_example(dataset_name, test_case)  # Slow

# Do:
manager.add_examples_batch(dataset_name, test_cases)  # Fast

# Cache dataset listings
datasets = manager.list_datasets()
dataset_lookup = {ds['name']: ds for ds in datasets}

# Use cached lookups instead of repeated API calls
if 'my-dataset' in dataset_lookup:
    dataset_id = dataset_lookup['my-dataset']['id']
```

---

## Further Reading

### Official Documentation
- [LangSmith Docs](https://docs.smith.langchain.com)
- [LangChain Evaluation Guide](https://python.langchain.com/docs/guides/evaluation)
- [Traceable Decorator Reference](https://docs.smith.langchain.com/tracing)

### Related Project Documentation
- [Task 2.1 Completion Summary](../analysis/task-2.1-completion-summary.md)
- [Task 2.2 Completion Summary](../analysis/task-2.2-completion-summary.md)
- [Task 2.3 Completion Summary](../analysis/task-2.3-completion-summary.md)
- [Task 2.4 Completion Summary](../analysis/task-2.4-completion-summary.md)
- [LangSmith Integration Summary](../analysis/langsmith-integration-summary.md)

### Code Examples
- [Test Files](../tests/test_langsmith_datasets.py)
- [Evaluation Examples](../src/bhagavad_gita_chatbot/evaluation/)
- [Curated Test Cases](../src/bhagavad_gita_chatbot/evaluation/test_cases.py)

---

## Support

### Getting Help

**Issues**: Report bugs or request features at:
- GitHub Issues: [anthropics/claude-code/issues](https://github.com/anthropics/claude-code/issues)

**Questions**: Ask questions in:
- Project Slack channel (if available)
- GitHub Discussions

**Documentation**: Additional docs at:
- Project README: `../README.md`
- Analysis documents: `../analysis/`

---

**Last Updated**: 2025-10-11
**Version**: 1.0.0
**Status**: Production Ready
**Maintainer**: Development Team
