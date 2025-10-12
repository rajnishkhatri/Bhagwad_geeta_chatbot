# Evaluation Module

**Comprehensive evaluation infrastructure for the Bhagavad Gita Chatbot**

---

## Overview

This module provides a complete evaluation pipeline including:
- Q&A dataset parsing and management
- Stratified test set generation
- Ground truth validation
- LangSmith integration for continuous monitoring
- Traceable evaluators with automatic logging

## Table of Contents

1. [Q&A Dataset System](#qa-dataset-system)
2. [LangSmith Integration](#langsmith-integration)
3. [Quick Start](#quick-start)
4. [API Reference](#api-reference)
5. [Testing](#testing)
6. [Troubleshooting](#troubleshooting)

---

## Q&A Dataset System

### Components

#### 1. Q&A Parser (`qa_parser.py`, `models.py`)

Parse and validate Q&A datasets with automatic classification.

```python
from bhagavad_gita_chatbot.evaluation import QAParser

parser = QAParser()
dataset = parser.parse(
    csv_path="Gita/Bhagavad-Gita-QA/English/english.csv",
    language="en"
)

print(f"Loaded {dataset.total_pairs} Q&A pairs")
print(f"Chapters: {dataset.total_chapters}")
print(f"Query types: {dataset.statistics['query_types']}")
```

**Features**:
- Parse 3,500 Q&A pairs per language (en/hi/gu)
- Automatic query type classification (verse_lookup, thematic, philosophical)
- UTF-8 BOM handling for international characters
- Pydantic validation for data integrity
- Chapter-level grouping and statistics

**Models**:
- `QAPair`: Individual question-answer pair with metadata
- `QADataset`: Collection of pairs with computed statistics

#### 2. Stratified Splitter (`stratified_splitter.py`)

Create balanced evaluation datasets covering all chapters.

```python
from bhagavad_gita_chatbot.evaluation import StratifiedSplitter

splitter = StratifiedSplitter()
splits = splitter.split_dataset(
    dataset,
    validation_size=500,
    test_size=1000,
    langsmith_size=2000,
    min_validation_per_chapter=10,
    min_test_per_chapter=20,
    min_langsmith_per_chapter=40,
    random_state=42
)

validation = splits["validation"]  # 500 pairs, all 18 chapters
test = splits["test"]              # 1000 pairs, all 18 chapters
langsmith = splits["langsmith"]    # 2000 pairs, all 18 chapters
```

**Features**:
- Multi-dimensional stratification (chapter + query type)
- Minimum guarantees per chapter
- Proportional distribution with tolerance
- No overlap between splits
- Reproducible with random_state

#### 3. Ground Truth Validator (`ground_truth_validator.py`)

Validate Q&A pairs against source verses.

```python
from bhagavad_gita_chatbot.evaluation import GroundTruthValidator
from bhagavad_gita_chatbot.data.parser import GitaDataParser

verse_parser = GitaDataParser(data_path="Gita/Bhagwat-Gita-Infinity")
validator = GroundTruthValidator(verse_parser)

# Validate single pair
result = validator.validate_qa_pair(qa_pair)
print(f"Valid: {result.is_valid}")
print(f"Grounding score: {result.grounding_score:.2f}")
print(f"Confidence: {result.confidence:.2f}")

# Validate entire dataset
report = validator.validate_dataset(dataset)
print(f"Validation rate: {report.validation_rate:.1%}")
print(f"Flagged pairs: {len(report.flagged_pairs)}")
```

**Validation Checks**:
- ✅ Verse existence in Bhagwat-Gita-Infinity dataset
- ✅ Answer grounding (keyword overlap with verse content)
- ✅ Language consistency (question/answer same language)
- ✅ Completeness (minimum length requirements)

**Output**:
- `ValidationResult`: Per-pair validation details
- `ValidationReport`: Comprehensive dataset statistics

#### 4. Dataset Manager (`dataset_manager.py`)

Manage and access evaluation datasets.

```python
from bhagavad_gita_chatbot.evaluation import DatasetManager
from pathlib import Path

manager = DatasetManager(Path("outputs/qa_datasets"))

# Load dataset
dataset = manager.load_dataset(language="en", split="validation")

# Sample for pilot testing
sample = manager.sample(dataset, n=50, random_state=42)

# Filter by chapter or query type
chapter_2 = manager.filter_by_chapter(dataset, chapter=2)
thematic = manager.filter_by_query_type(dataset, query_type="thematic")

# Export to LangSmith format
langsmith_data = manager.export_to_langsmith(sample)

# Get metadata
metadata = manager.get_metadata()
version = manager.get_version()  # "1.0"
```

**Features**:
- Load datasets by language (en/hi/gu) and split (validation/test/langsmith)
- Sample with reproducibility
- Filter by chapter or query type
- Export to LangSmith format
- Dataset versioning and metadata

**Available Datasets**:
```
outputs/qa_datasets/
├── en_validation_500.json      (500 pairs, 269 KB)
├── en_test_1000.json           (1000 pairs, 534 KB)
├── en_langsmith_2000.json      (2000 pairs, 1.0 MB)
├── hi_validation_500.json      (500 pairs, 433 KB)
├── hi_test_1000.json           (1000 pairs, 847 KB)
├── hi_langsmith_2000.json      (2000 pairs, 1.7 MB)
├── gu_validation_500.json      (500 pairs, 463 KB)
├── gu_test_1000.json           (1000 pairs, 924 KB)
└── gu_langsmith_2000.json      (2000 pairs, 1.8 MB)
```

---

## LangSmith Integration

### Components

#### 1. Dataset Management (`langsmith_datasets.py`)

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

#### 2. Test Cases (`test_cases.py`)

Pre-defined test cases for evaluation.

**Coverage**:
- Task 2.1: Data parsing (50 cases)
- Task 2.2: Commentary preprocessing (50 cases)
- Task 2.3: Embedding generation (50 cases)
- Task 2.4: Vector database (50 cases)

#### 3. Traceable Evaluators (`evaluators.py`)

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

#### 4. Pytest Plugin (`pytest_plugin.py`)

Automatic test tracing for pytest.

```bash
# Enable tracing
pytest --langsmith

# All tests automatically log to LangSmith!
```

---

## Quick Start

### 1. Load and Validate Q&A Dataset

```python
from pathlib import Path
from bhagavad_gita_chatbot.evaluation import QAParser, GroundTruthValidator
from bhagavad_gita_chatbot.data.parser import GitaDataParser

# Parse Q&A dataset
parser = QAParser()
dataset = parser.parse(
    csv_path=Path("Gita/Bhagavad-Gita-QA/English/english.csv"),
    language="en"
)

# Validate against source verses
verse_parser = GitaDataParser(data_path=Path("Gita/Bhagwat-Gita-Infinity"))
validator = GroundTruthValidator(verse_parser)
report = validator.validate_dataset(dataset)

print(f"Validation rate: {report.validation_rate:.1%}")
print(f"Average grounding: {report.statistics['average_grounding_score']:.3f}")
```

### 2. Create Stratified Test Sets

```python
from bhagavad_gita_chatbot.evaluation import StratifiedSplitter

splitter = StratifiedSplitter()
splits = splitter.split_dataset(
    dataset,
    validation_size=500,
    test_size=1000,
    langsmith_size=2000,
    random_state=42
)

# Access splits
print(f"Validation: {splits['validation'].total_pairs} pairs")
print(f"Test: {splits['test'].total_pairs} pairs")
print(f"LangSmith: {splits['langsmith'].total_pairs} pairs")
```

### 3. Manage Datasets

```python
from pathlib import Path
from bhagavad_gita_chatbot.evaluation import DatasetManager

manager = DatasetManager(Path("outputs/qa_datasets"))

# List available datasets
datasets = manager.list_available_datasets()
for ds in datasets:
    print(f"{ds['language']} {ds['split']}: {ds['pairs']} pairs")

# Load and sample
dataset = manager.load_dataset(language="en", split="validation")
sample = manager.sample(dataset, n=50, random_state=42)

# Export to LangSmith
langsmith_data = manager.export_to_langsmith(sample)
```

### 4. LangSmith Integration

```bash
# Setup environment
export LANGCHAIN_API_KEY="your_key"
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_PROJECT="bhagavad-gita-chatbot"

# Run tests with tracing
pytest --langsmith
```

---

## API Reference

### Models

#### QAPair

```python
from bhagavad_gita_chatbot.evaluation import QAPair

pair = QAPair(
    chapter=2,
    verse=47,
    question="What is karma yoga?",
    answer="Yoga of action without attachment to results.",
    language="en"
)

# Computed properties
print(pair.verse_id)    # "BG_2.47"
print(pair.query_type)  # "thematic"
```

**Fields**:
- `chapter`: int (1-18)
- `verse`: int (≥1)
- `question`: str
- `answer`: str
- `language`: Literal["en", "hi", "gu"]
- `verse_id`: str (computed)
- `query_type`: Literal["verse_lookup", "thematic", "philosophical"] (computed)

#### QADataset

```python
from bhagavad_gita_chatbot.evaluation import QADataset

dataset = QADataset(
    pairs=[pair1, pair2, ...],
    language="en",
    source="Bhagavad-Gita-QA"
)

# Computed properties
print(dataset.total_pairs)      # Total number of pairs
print(dataset.total_chapters)   # Number of chapters covered
print(dataset.pairs_by_chapter) # Dict[int, List[QAPair]]
print(dataset.statistics)       # Dict with query type counts
```

### Parsers

#### QAParser

```python
from bhagavad_gita_chatbot.evaluation import QAParser

parser = QAParser()

# Parse CSV file
dataset = parser.parse(csv_path, language)

# Check for errors
if parser.errors:
    for error in parser.errors:
        print(f"Row {error['row']}: {error['error']}")
```

### Splitters

#### StratifiedSplitter

```python
from bhagavad_gita_chatbot.evaluation import StratifiedSplitter

splitter = StratifiedSplitter()

splits = splitter.split_dataset(
    dataset,
    validation_size=500,
    test_size=1000,
    langsmith_size=2000,
    min_validation_per_chapter=10,
    min_test_per_chapter=20,
    min_langsmith_per_chapter=40,
    random_state=42
)

# Get metadata
metadata = splitter.get_split_metadata()
```

**Returns**: `Dict[str, QADataset]` with keys "validation", "test", "langsmith"

### Validators

#### GroundTruthValidator

```python
from bhagavad_gita_chatbot.evaluation import GroundTruthValidator

validator = GroundTruthValidator(verse_parser)

# Validate single pair
result = validator.validate_qa_pair(pair)
# Returns: ValidationResult

# Validate dataset
report = validator.validate_dataset(dataset)
# Returns: ValidationReport
```

**ValidationResult**:
- `is_valid`: bool
- `verse_exists`: bool
- `grounding_score`: float (0-1)
- `confidence`: float (0-1)
- `issues`: List[str]
- `verse_id`: str

**ValidationReport**:
- `total_pairs`: int
- `valid_pairs`: int
- `invalid_pairs`: int
- `validation_rate`: float
- `flagged_pairs`: List[Dict]
- `statistics`: Dict[str, float]
- `issues_by_type`: Dict[str, int]

### Managers

#### DatasetManager

```python
from bhagavad_gita_chatbot.evaluation import DatasetManager

manager = DatasetManager(dataset_dir)

# Load
dataset = manager.load_dataset(language, split)

# Sample
sample = manager.sample(dataset, n, random_state)

# Filter
filtered = manager.filter_by_chapter(dataset, chapter)
filtered = manager.filter_by_query_type(dataset, query_type)

# Export
langsmith_data = manager.export_to_langsmith(dataset)

# Metadata
metadata = manager.get_metadata()
version = manager.get_version()
datasets = manager.list_available_datasets()
```

---

## Testing

### Run All Evaluation Tests

```bash
pytest tests/test_qa_parser.py \
       tests/test_stratification.py \
       tests/test_ground_truth.py \
       tests/test_dataset_manager.py \
       tests/test_evaluators.py \
       tests/test_langsmith_datasets.py \
       tests/test_pytest_plugin.py -v
```

### Test Coverage by Component

| Component              | Tests | File                           |
|------------------------|-------|--------------------------------|
| Q&A Parser             | 17    | test_qa_parser.py              |
| Stratified Splitter    | 9     | test_stratification.py         |
| Ground Truth Validator | 12    | test_ground_truth.py           |
| Dataset Manager        | 14    | test_dataset_manager.py        |
| LangSmith Datasets     | 15    | test_langsmith_datasets.py     |
| Evaluators             | 21    | test_evaluators.py             |
| Pytest Plugin          | 10    | test_pytest_plugin.py          |
| **Total**              | **98**| **All passing** ✅             |

### Run with Coverage

```bash
pytest tests/test_qa_parser.py \
       tests/test_stratification.py \
       tests/test_ground_truth.py \
       tests/test_dataset_manager.py \
       --cov=bhagavad_gita_chatbot.evaluation \
       --cov-report=term-missing
```

---

## Utility Scripts

### Generate Dataset Splits

```bash
python scripts/generate_dataset_splits.py
```

**Generates**:
- 9 JSON files (3 languages × 3 splits)
- Stratification report
- Dataset metadata

### Validate Datasets

```bash
python scripts/validate_datasets.py
```

**Validates**:
- Verse existence (100% pass)
- Answer grounding
- Language consistency
- Generates validation report

---

## Architecture

```
evaluation/
├── __init__.py                  # Package exports
├── models.py                    # Pydantic models (QAPair, QADataset)
├── qa_parser.py                 # Q&A CSV parser
├── stratified_splitter.py       # Dataset stratification
├── ground_truth_validator.py    # Validation against verses
├── dataset_manager.py           # Dataset access and export
├── langsmith_datasets.py        # LangSmith dataset CRUD
├── test_cases.py                # 200 curated test cases
├── evaluators.py                # @traceable evaluators
├── pytest_plugin.py             # Pytest hooks
└── README.md                    # This file

Data Flow:
┌─────────────────────────────────────────────┐
│  Raw CSV Files (10,500 Q&A pairs)          │
└──────────────┬──────────────────────────────┘
               │ QAParser
               ↓
┌─────────────────────────────────────────────┐
│  QADataset (structured, validated)          │
└──────────────┬──────────────────────────────┘
               │ StratifiedSplitter
               ↓
┌─────────────────────────────────────────────┐
│  Stratified Splits (val/test/langsmith)     │
│  - All 18 chapters represented              │
│  - Minimum guarantees per chapter           │
│  - No overlap between splits                │
└──────────────┬──────────────────────────────┘
               │ DatasetManager
               ↓
┌─────────────────────────────────────────────┐
│  Evaluation Pipeline                        │
│  - Ground truth validation                  │
│  - LangSmith export                         │
│  - Continuous monitoring                    │
└─────────────────────────────────────────────┘
```

---

## Configuration

### Environment Variables

```bash
# LangSmith (required for tracing)
export LANGCHAIN_API_KEY=your_api_key_here
export LANGCHAIN_TRACING_V2=true

# Optional
export LANGCHAIN_PROJECT=bhagavad-gita-chatbot
export LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
```

### Programmatic Configuration

```python
from bhagavad_gita_chatbot.core.config import Settings

settings = Settings()
print(f"Project: {settings.langchain_project}")
print(f"Tracing: {settings.langchain_tracing_v2}")
```

---

## Troubleshooting

### Common Issues

**Problem**: Tests run but no traces in LangSmith

**Solution**:
```bash
# Verify API key
echo $LANGCHAIN_API_KEY

# Check tracing enabled
echo $LANGCHAIN_TRACING_V2

# Use --langsmith flag
pytest --langsmith
```

**Problem**: Import errors

**Solution**:
```bash
uv sync  # Install dependencies
python -c "from bhagavad_gita_chatbot.evaluation import DatasetManager"
```

**Problem**: Low grounding scores for Hindi/Gujarati datasets

**Expected Behavior**: Current grounding uses keyword overlap, which works well for English (~27% valid) but poorly for Hindi (~4%) and Gujarati (<1%) due to different word choices in translations.

**Future Enhancement**: Upgrade to embedding-based semantic similarity (Task 3.2).

### Debug Mode

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("bhagavad_gita_chatbot.evaluation")
logger.setLevel(logging.DEBUG)
```

---

## Documentation

- **Task 2.5 Completion Summary**: [`analysis/task-2.5-completion-summary.md`](../../../analysis/task-2.5-completion-summary.md)
- **LangSmith Integration Guide**: [`docs/langsmith-integration.md`](../../../docs/langsmith-integration.md)
- **LangSmith Quick Reference**: [`docs/langsmith-quick-reference.md`](../../../docs/langsmith-quick-reference.md)
- **Stratification Report**: [`outputs/qa_datasets/stratification_report.md`](../../../outputs/qa_datasets/stratification_report.md)

---

## Support

**Questions**: Check documentation or GitHub Issues

**Bugs**: Report at [GitHub Issues](https://github.com/anthropics/claude-code/issues)

---

**Status**: Production Ready ✅
**Tests**: 98/98 passing (100%)
**Last Updated**: 2025-10-11
