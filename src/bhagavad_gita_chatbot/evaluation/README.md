# Evaluation Module

**LangSmith integration for comprehensive evaluation and monitoring**

---

## Overview

This module provides evaluation infrastructure with automatic tracing to LangSmith. All evaluation tests and functions log inputs, outputs, and metrics to LangSmith for full observability.

## Components

### 1. Dataset Management (`langsmith_datasets.py`)

Manage evaluation datasets in LangSmith.

```python
from bhagavad_gita_chatbot.evaluation import create_evaluation_datasets

# Create datasets for all tasks
datasets = create_evaluation_datasets(["2.1", "2.2", "2.3", "2.4"])
```

**Features**:
- Create and manage datasets
- Add test cases (single or batch)
- Query and list datasets
- 200 curated test cases included

### 2. Test Cases (`test_cases.py`)

Pre-defined test cases for evaluation.

**Coverage**:
- Task 2.1: Data parsing (50 cases)
- Task 2.2: Commentary preprocessing (50 cases)
- Task 2.3: Embedding generation (50 cases)
- Task 2.4: Vector database (50 cases)

### 3. Traceable Evaluators (`evaluators.py`)

Evaluation functions with automatic tracing.

```python
from bhagavad_gita_chatbot.evaluation.evaluators import (
    evaluate_verse_parsing,
    evaluate_embedding_generation
)

# Automatically traces to LangSmith
result = evaluate_verse_parsing("BG2.47")
```

**Available Evaluators**:
- `evaluate_verse_parsing()` - Task 2.1
- `evaluate_commentary_preprocessing()` - Task 2.2
- `evaluate_embedding_generation()` - Task 2.3
- `evaluate_vector_search()` - Task 2.4
- `evaluate_backup_operation()` - Task 2.4.4

### 4. Pytest Plugin (`pytest_plugin.py`)

Automatic test tracing for pytest.

```bash
# Enable tracing
pytest --langsmith

# All tests automatically log to LangSmith!
```

---

## Quick Start

### 1. Setup

```bash
export LANGCHAIN_API_KEY="your_key"
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_PROJECT="bhagavad-gita-chatbot"
```

### 2. Run Tests with Tracing

```bash
pytest --langsmith
```

### 3. Create Datasets

```python
from bhagavad_gita_chatbot.evaluation import create_evaluation_datasets
datasets = create_evaluation_datasets(["2.1", "2.3"])
```

### 4. Use Evaluators

```python
from bhagavad_gita_chatbot.evaluation.evaluators import *

# All automatically trace to LangSmith
verse = evaluate_verse_parsing("BG2.47")
embedding = evaluate_embedding_generation(text="karma", language="en")
search = evaluate_vector_search(query="dharma", top_k=5)
```

---

## Testing

Run module tests:

```bash
# All evaluation tests
pytest tests/test_langsmith_datasets.py tests/test_evaluators.py tests/test_pytest_plugin.py -v

# Specific component
pytest tests/test_evaluators.py -v

# With coverage
pytest tests/test_langsmith_datasets.py --cov=bhagavad_gita_chatbot.evaluation --cov-report=term-missing
```

**Test Coverage**:
- Dataset management: 15 tests
- Evaluators: 21 tests
- Pytest plugin: 10 tests
- **Total**: 46 tests (all passing)

---

## Architecture

```
evaluation/
├── __init__.py              # Package exports
├── langsmith_datasets.py    # Dataset CRUD operations
├── test_cases.py            # 200 curated test cases
├── evaluators.py            # @traceable evaluators
├── pytest_plugin.py         # Pytest hooks
└── README.md                # This file

Key Features:
┌─────────────────────────────────────┐
│  Automatic Tracing                  │
│  - Zero manual instrumentation      │
│  - Full input/output capture        │
│  - Error tracking with stack traces │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  Dataset Management                 │
│  - Create evaluation datasets       │
│  - 200 pre-defined test cases       │
│  - Batch operations                 │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  Pytest Integration                 │
│  - Automatic test tracing           │
│  - Metadata capture (markers, etc)  │
│  - Duration and outcome logging     │
└─────────────────────────────────────┘
```

---

## API Examples

### Dataset Management

```python
from bhagavad_gita_chatbot.evaluation import DatasetManager, TaskTestCase

manager = DatasetManager()

# Create dataset
dataset_id = manager.create_dataset(
    dataset_name="custom-eval",
    description="Custom evaluation cases"
)

# Add test case
test_case = TaskTestCase(
    task_id="2.1",
    test_name="test_parse_verse",
    inputs={"verse_id": "BG2.47"},
    expected_output={"chapter": 2, "verse": 47}
)
manager.add_example("custom-eval", test_case)

# List datasets
datasets = manager.list_datasets()
```

### Traceable Evaluators

```python
from bhagavad_gita_chatbot.evaluation.evaluators import *

# Verse parsing
verse = evaluate_verse_parsing("BG3.35")
print(f"Chapter {verse['chapter']}, Verse {verse['verse']}")

# Embedding generation
embed = evaluate_embedding_generation(
    text="selfless action",
    language="en"
)
print(f"Dimension: {embed['dimension']}")

# Vector search
results = evaluate_vector_search(
    query="What is karma yoga?",
    top_k=5,
    filters={"chapter": 2}
)
print(f"Found {results['result_count']} results")

# All automatically traced to LangSmith
```

### Pytest Integration

```python
# tests/test_custom.py
import pytest

@pytest.mark.evaluation
def test_verse_parsing():
    """Test verse parsing (automatically traced)."""
    from bhagavad_gita_chatbot.data.parser import GitaDataParser

    parser = GitaDataParser()
    verse = parser.load_verse("BG2.47")

    assert verse.chapter == 2
    assert verse.verse == 47

# Run with: pytest tests/test_custom.py --langsmith -m evaluation
```

---

## Configuration

### Environment Variables

```bash
# Required
LANGCHAIN_API_KEY=your_api_key_here
LANGCHAIN_TRACING_V2=true

# Optional
LANGCHAIN_PROJECT=bhagavad-gita-chatbot
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
```

### Programmatic Configuration

```python
from bhagavad_gita_chatbot.core.config import Settings

settings = Settings()
print(f"Project: {settings.langchain_project}")
print(f"Tracing: {settings.langchain_tracing_v2}")
```

---

## Viewing Results

1. Visit https://smith.langchain.com
2. Navigate to project: `bhagavad-gita-chatbot`
3. View:
   - **Datasets** tab: Evaluation test cases
   - **Runs** tab: Test executions and traces
   - Click individual runs for detailed logs

---

## Development

### Adding New Evaluators

```python
from langsmith import traceable

@traceable(name="evaluate_new_feature", run_type="chain")
def evaluate_new_feature(input_data: dict) -> dict:
    """New evaluator with automatic tracing."""
    try:
        # Your evaluation logic
        result = process_feature(input_data)
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

# Use it - automatically traces to LangSmith
result = evaluate_new_feature({"param": "value"})
```

### Adding Test Cases

```python
from bhagavad_gita_chatbot.evaluation.langsmith_datasets import TaskTestCase

# Create test case
new_case = TaskTestCase(
    task_id="custom",
    test_name="test_new_feature",
    inputs={"param": "value"},
    expected_output={"result": "expected"},
    metadata={"category": "custom", "priority": "high"}
)

# Add to dataset
manager.add_example("custom-eval", new_case)
```

---

## Troubleshooting

### Common Issues

**Tests run but no traces in LangSmith**:
- Verify API key: `echo $LANGCHAIN_API_KEY`
- Check tracing enabled: `echo $LANGCHAIN_TRACING_V2`
- Use `--langsmith` flag: `pytest --langsmith`

**Import errors**:
```bash
uv sync  # Install dependencies
python -c "from bhagavad_gita_chatbot.evaluation import DatasetManager"
```

**Plugin not loading**:
```bash
pytest --trace-config | grep langsmith
```

### Debug Mode

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("bhagavad_gita_chatbot.evaluation")
logger.setLevel(logging.DEBUG)
```

---

## Documentation

- **Full Guide**: [`docs/langsmith-integration.md`](../../../docs/langsmith-integration.md)
- **Quick Reference**: [`docs/langsmith-quick-reference.md`](../../../docs/langsmith-quick-reference.md)
- **Integration Summary**: [`analysis/langsmith-integration-summary.md`](../../../analysis/langsmith-integration-summary.md)

---

## Support

**Questions**: Check documentation or GitHub Issues

**Bugs**: Report at [GitHub Issues](https://github.com/anthropics/claude-code/issues)

---

**Status**: Production Ready ✅
**Tests**: 46/46 passing (100%)
**Last Updated**: 2025-10-11
