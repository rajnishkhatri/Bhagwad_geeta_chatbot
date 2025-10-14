# LangSmith Quick Reference

**Quick lookup guide for common LangSmith operations**

---

## Setup

```bash
# Set environment variables
export LANGCHAIN_API_KEY="your_key"
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_PROJECT="bhagavad-gita-chatbot"
```

---

## Common Commands

### Run Tests with Tracing

```bash
# Enable tracing
pytest --langsmith

# Specific file
pytest tests/test_embeddings.py --langsmith -v

# Custom project
pytest --langsmith --langsmith-project=my-project

# Disable tracing
pytest --no-langsmith
```

---

## Python API

### Create Datasets

```python
from bhagavad_gita_chatbot.evaluation import create_evaluation_datasets

# Create all task datasets
datasets = create_evaluation_datasets(["2.1", "2.2", "2.3", "2.4"])

# Single task
datasets = create_evaluation_datasets(["2.3"])
```

### Use Evaluators

```python
from bhagavad_gita_chatbot.evaluation.evaluators import (
    evaluate_verse_parsing,
    evaluate_embedding_generation,
    evaluate_vector_search
)

# Verse parsing
result = evaluate_verse_parsing("BG2.47")

# Embedding generation
result = evaluate_embedding_generation(text="karma yoga", language="en")

# Vector search
result = evaluate_vector_search(query="What is dharma?", top_k=5)
```

### Dataset Management

```python
from bhagavad_gita_chatbot.evaluation import DatasetManager, TaskTestCase

manager = DatasetManager()

# Create dataset
dataset_id = manager.create_dataset(
    dataset_name="my-dataset",
    description="Custom evaluation dataset"
)

# Add example
test_case = TaskTestCase(
    task_id="2.1",
    test_name="test_example",
    inputs={"param": "value"},
    expected_output={"result": "expected"}
)
manager.add_example("my-dataset", test_case)

# List datasets
datasets = manager.list_datasets()

# Get examples
examples = manager.get_dataset_examples("my-dataset")
```

---

## Evaluation Functions

| Function | Task | Purpose |
|----------|------|---------|
| `evaluate_verse_parsing(verse_id)` | 2.1 | Parse verses |
| `evaluate_commentary_preprocessing(...)` | 2.2 | Process text |
| `evaluate_embedding_generation(...)` | 2.3 | Generate embeddings |
| `evaluate_vector_search(...)` | 2.4 | Search vectors |
| `evaluate_backup_operation(...)` | 2.4.4 | Backup/restore |

---

## Pytest Markers

```python
import pytest

@pytest.mark.evaluation
def test_example():
    """This test is marked for evaluation."""
    pass

# Run only evaluation tests
# pytest -m evaluation --langsmith
```

---

## Viewing Results

1. Visit https://smith.langchain.com
2. Navigate to project: `bhagavad-gita-chatbot`
3. View:
   - **Datasets**: Evaluation test cases
   - **Runs**: Test executions
   - **Traces**: Detailed logs

---

## Troubleshooting

```python
# Verify setup
from bhagavad_gita_chatbot.core.config import Settings

settings = Settings()
print(f"Tracing: {settings.langchain_tracing_v2}")
print(f"API Key: {'Set' if settings.langchain_api_key else 'Missing'}")
print(f"Project: {settings.langchain_project}")
```

---

## Status Check

```bash
# Check tests pass
pytest tests/test_langsmith_datasets.py -v

# Check import works
python -c "from bhagavad_gita_chatbot.evaluation import DatasetManager; print('✅ OK')"

# Check pytest plugin
pytest --help | grep langsmith
```

---

## File Locations

```
src/bhagavad_gita_chatbot/evaluation/
├── __init__.py                 # Package exports
├── langsmith_datasets.py       # Dataset management
├── test_cases.py               # 200 curated test cases
├── evaluators.py               # Traceable evaluators
└── pytest_plugin.py            # Pytest integration

tests/
├── test_langsmith_datasets.py  # 15 tests
├── test_evaluators.py          # 21 tests
└── test_pytest_plugin.py       # 10 tests

docs/
├── langsmith-integration.md    # Full documentation
└── langsmith-quick-reference.md  # This file
```

---

## Cheat Sheet

```python
# === Setup ===
export LANGCHAIN_API_KEY="your_key"
export LANGCHAIN_TRACING_V2=true

# === Create Datasets ===
from bhagavad_gita_chatbot.evaluation import create_evaluation_datasets
create_evaluation_datasets(["2.1", "2.2", "2.3", "2.4"])

# === Run Tests ===
pytest --langsmith

# === Use Evaluators ===
from bhagavad_gita_chatbot.evaluation.evaluators import *
evaluate_verse_parsing("BG2.47")
evaluate_embedding_generation(text="karma", language="en")
evaluate_vector_search(query="dharma", top_k=5)

# === View Results ===
https://smith.langchain.com → bhagavad-gita-chatbot
```

---

**Quick Links**:
- [Full Documentation](./langsmith-integration.md)
- [LangSmith UI](https://smith.langchain.com)
- [API Reference](./langsmith-integration.md#api-reference)

**Last Updated**: 2025-10-11
