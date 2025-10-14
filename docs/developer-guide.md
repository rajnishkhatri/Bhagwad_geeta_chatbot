# Developer Guide - Bhagavad Gita Chatbot

Complete guide for developers contributing to the Bhagavad Gita Chatbot project.

**Last Updated**: 2025-10-11

---

## Table of Contents

- [Getting Started](#getting-started)
- [Project Architecture](#project-architecture)
- [Development Workflow](#development-workflow)
- [TDD Workflow](#tdd-workflow)
- [Adding New Features](#adding-new-features)
- [Testing Strategy](#testing-strategy)
- [Code Style](#code-style)
- [Debugging](#debugging)
- [Deployment](#deployment)

---

## Getting Started

### Prerequisites

- **Python 3.11+** (recommended for best performance)
- **uv** - Fast Python package manager ([Installation](https://github.com/astral-sh/uv))
- **Git** - Version control
- **API Keys**:
  - Anthropic or OpenAI (for LLM features)
  - LangSmith (optional, for tracing)

### Initial Setup

```bash
# Clone repository
git clone <your-repo-url> bhagavad-gita-chatbot
cd bhagavad-gita-chatbot

# Install dependencies with uv
uv sync

# Activate virtual environment
source .venv/bin/activate  # Linux/Mac
# OR
.venv\Scripts\activate  # Windows

# Copy environment configuration
cp env.example .env

# Edit .env with your API keys
# Required:
#   ANTHROPIC_API_KEY=your_key_here
# Optional:
#   LANGCHAIN_API_KEY=your_langsmith_key
#   LANGCHAIN_TRACING_V2=true
```

### Verify Installation

```bash
# Run tests
uv run pytest -v

# Check imports
python -c "from bhagavad_gita_chatbot.agents import QueryClassifier; print('✅ OK')"

# Format code
uv run ruff format .

# Lint code
uv run ruff check .
```

---

## Project Architecture

### Directory Structure

```
bhagavad-gita-chatbot/
├── .claude/commands/          # Custom Claude Code slash commands
├── src/bhagavad_gita_chatbot/ # Main source code
│   ├── agents/                # Multi-agent orchestration (QueryClassifier, Router, etc.)
│   ├── core/                  # Configuration and utilities
│   ├── data/                  # Data models and parsers
│   ├── embeddings/            # Context-aware embedding generation
│   ├── evaluation/            # Evaluation pipeline and LangSmith integration
│   └── vector_db/             # Vector database interfaces and backup
├── tests/                     # Comprehensive test suite
│   ├── integration/           # Integration tests (require API keys)
│   ├── test_classifier.py     # QueryClassifier tests
│   ├── test_embeddings.py     # Embedding generation tests
│   └── ...
├── Gita/                      # Bhagavad Gita datasets (not in repo)
│   ├── Bhagwat-Gita-Infinity/ # 737 verse JSON files
│   └── Bhagavad-Gita-QA/      # 3,500 Q&A pairs
├── docs/                      # Documentation
├── analysis/                  # Design documents and diagrams
├── tasks/                     # PRDs and task lists (AI Dev Tasks workflow)
├── examples/                  # Usage examples
├── scripts/                   # Utility scripts
├── data/                      # Runtime data (vector DB, embeddings)
├── logs/                      # Application logs
├── outputs/                   # Generated outputs
├── pyproject.toml             # Project configuration
├── CLAUDE.md                  # Project-specific instructions for Claude Code
└── README.md                  # Project overview
```

### Module Organization

| Module | Purpose | Key Classes |
|--------|---------|-------------|
| `agents/` | LangGraph agent orchestration | `QueryClassifier`, `Router`, `Retrieval`, `Synthesis`, `Validator` |
| `core/` | Configuration and settings | `Settings` |
| `data/` | Data models and parsers | `VerseData`, `CommentaryData` |
| `embeddings/` | Embedding generation | `Embedder`, `SentenceTransformerEmbedder` |
| `evaluation/` | Testing and validation | `QAParser`, `StratifiedSplitter`, `DatasetManager` |
| `vector_db/` | Vector storage and search | `ChromaStore`, `VectorDBBackup` |

### Design Principles

1. **Modularity**: Each module has a single, well-defined responsibility
2. **Type Safety**: Full type hints with Pydantic models
3. **Testability**: All components designed for easy testing
4. **Configuration**: Environment-based configuration (12-factor app)
5. **Observability**: LangSmith tracing for production debugging

---

## Development Workflow

This project uses **Compound Engineering** principles with Claude Code.

### AI Dev Tasks Workflow

1. **Create PRD**: Define feature requirements
   ```
   Use @create-prd.md
   ```

2. **Generate Tasks**: Break down into actionable tasks
   ```
   Use @generate-tasks.md
   ```

3. **Execute Tasks**: Implement with checkpoints
   ```
   Use @process-task-list.md
   ```

### Compound Engineering Commands

Available slash commands in Claude Code:

- `/explore` - Analyze and understand codebase
- `/issue` - Create GitHub issues with templates
- `/work` - Execute tasks from project board
- `/review` - Code review and quality checks
- `/test` - Run comprehensive test suites
- `/docs` - Generate and update documentation
- `/reflect` - Post-implementation analysis

**Example Workflow**:
```
1. /explore agents/ - Understand agent architecture
2. /issue "Implement Router Agent" - Create issue
3. /work - Start implementation with TDD
4. /test - Run tests
5. /review - Quality check
6. /docs - Update documentation
7. /reflect - Post-mortem analysis
```

---

## TDD Workflow

**CRITICAL**: This project follows **strict Test-Driven Development**.

### TDD Rules (from CLAUDE.md)

**RED → GREEN → REFACTOR**

#### 1. RED: Write ONE Failing Test

- Create test for single behavior
- Naming: `test_should_[result]_when_[condition]`
- Run test and confirm it **fails**
- ❌ NEVER write implementation code

**Example**:
```python
def test_should_classify_as_verse_lookup_when_chapter_and_verse_mentioned():
    """Test that queries with chapter/verse numbers are classified as verse_lookup."""
    classifier = QueryClassifier()

    result = classifier.classify("Show me chapter 2 verse 47")

    assert result.query_type == "verse_lookup"
    assert result.confidence >= 0.9
```

#### 2. GREEN: Write Minimal Code to Pass

- Write **ONLY** enough code to make test pass
- No extra features or anticipation
- Run test and confirm it **passes**
- ❌ NEVER modify the test

**Example**:
```python
class QueryClassifier:
    def classify(self, query: str) -> QueryClassification:
        # Minimal implementation
        if "chapter" in query and "verse" in query:
            return QueryClassification(
                query_type="verse_lookup",
                confidence=0.9,
                reasoning="Contains chapter and verse"
            )
        return QueryClassification(
            query_type="thematic",
            confidence=0.5,
            reasoning="Default"
        )
```

#### 3. REFACTOR: Improve with Tests Green

- Clean up code (DRY, readability, performance)
- Keep all tests passing
- Run tests after each change

**Example**:
```python
# Extract regex patterns
VERSE_PATTERNS = [
    r"chapter\s+\d+.*verse\s+\d+",
    r"bg\s+\d+\.\d+"
]

def classify(self, query: str) -> QueryClassification:
    query_lower = query.lower()
    for pattern in self.VERSE_PATTERNS:
        if re.search(pattern, query_lower):
            return QueryClassification(...)
    return QueryClassification(...)
```

### TDD Constraints

- ❌ NEVER write code before test exists
- ❌ NEVER write multiple tests at once
- ❌ NEVER add code not required by current test
- ❌ NEVER modify test and code together
- ✅ ASK for clarification if unclear
- ✅ SHOW test output at each step

### Running Tests

```bash
# Run all tests
uv run pytest -v

# Run specific test file
uv run pytest tests/test_classifier.py -v

# Run specific test
uv run pytest tests/test_classifier.py::test_should_classify_as_verse_lookup_when_chapter_and_verse_mentioned -v

# Run with coverage
uv run pytest --cov=src --cov-report=term-missing

# Run only unit tests (fast)
uv run pytest -m unit

# Skip integration tests (no API calls)
uv run pytest -m "not integration"

# Run integration tests (requires API keys)
uv run pytest -m integration --langsmith
```

---

## Adding New Features

### Step-by-Step Guide

#### 1. Planning

1. Create a PRD using `@create-prd.md`
2. Break down into tasks using `@generate-tasks.md`
3. Review architecture diagrams in `analysis/diagrams/`

#### 2. Implementation

**Example: Adding a Router Agent**

##### Step 1: Create Test File

```bash
touch tests/test_router.py
```

##### Step 2: Write First Test (RED)

```python
# tests/test_router.py
import pytest
from bhagavad_gita_chatbot.agents import Router, QueryClassification

def test_should_route_verse_lookup_to_exact_retrieval_when_classified():
    """Test routing of verse lookup queries to exact retrieval."""
    router = Router()
    classification = QueryClassification(
        query_type="verse_lookup",
        confidence=0.95,
        reasoning="Exact verse reference"
    )

    strategy = router.route(classification)

    assert strategy == "exact_retrieval"
```

##### Step 3: Run Test (Confirm RED)

```bash
uv run pytest tests/test_router.py -v
# Should FAIL (Router doesn't exist yet)
```

##### Step 4: Write Minimal Implementation (GREEN)

```python
# src/bhagavad_gita_chatbot/agents/router.py
from bhagavad_gita_chatbot.agents.models import QueryClassification

class Router:
    def route(self, classification: QueryClassification) -> str:
        if classification.query_type == "verse_lookup":
            return "exact_retrieval"
        return "semantic_search"
```

##### Step 5: Run Test (Confirm GREEN)

```bash
uv run pytest tests/test_router.py -v
# Should PASS
```

##### Step 6: Repeat for Next Test

Continue with next behavior:
- Test routing for thematic queries
- Test routing for philosophical queries
- Test confidence-based routing
- etc.

#### 3. Code Quality

```bash
# Format code
uv run ruff format .

# Check linting
uv run ruff check . --fix

# Type checking
mypy src/
```

#### 4. Documentation

Update documentation:
- Add docstrings to new classes/functions
- Update `docs/api-reference.md`
- Create usage examples
- Update architecture diagrams if needed

#### 5. Git Workflow

```bash
# Create feature branch
git checkout -b feature/router-agent

# Commit frequently (after each GREEN phase)
git add src/bhagavad_gita_chatbot/agents/router.py tests/test_router.py
git commit -m "feat(agents): add Router agent with verse lookup routing

- Implement Router class with route() method
- Add test for verse_lookup → exact_retrieval routing
- Follows TDD RED-GREEN-REFACTOR workflow

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude <noreply@anthropic.com>"

# Push to remote
git push -u origin feature/router-agent
```

---

## Testing Strategy

### Test Pyramid

```
         /\
        /  \  Integration Tests (5-10%)
       /____\
      /      \  Unit Tests (90-95%)
     /________\
```

### Test Categories

#### 1. Unit Tests (Fast, No External Dependencies)

**Location**: `tests/test_*.py`

**Characteristics**:
- No API calls
- No file I/O (use mocks)
- Run in <5 seconds total
- 90%+ of test suite

**Example**:
```python
def test_should_return_verse_lookup_confidence_1_0_when_exact_bg_reference():
    classifier = QueryClassifier()
    result = classifier.classify_regex("BG 2.47")
    assert result.query_type == "verse_lookup"
    assert result.confidence == 1.0
```

#### 2. Integration Tests (Require API Keys)

**Location**: `tests/integration/test_*.py`

**Characteristics**:
- Require API keys (LLM, LangSmith)
- Network calls allowed
- Marked with `@pytest.mark.integration`
- Run on-demand or in CI/CD

**Example**:
```python
@pytest.mark.integration
def test_llm_classification_with_real_api():
    classifier = QueryClassifier()
    result = classifier.classify_llm("Tell me about selfless action")
    assert result.query_type in ["thematic", "philosophical"]
    assert result.confidence > 0.7
```

#### 3. Performance Tests

```python
@pytest.mark.slow
def test_regex_classification_should_complete_under_100ms():
    import time
    classifier = QueryClassifier()

    start = time.time()
    for _ in range(100):
        classifier.classify_regex("Show me chapter 2 verse 47")
    elapsed = time.time() - start

    assert elapsed < 0.1  # <100ms for 100 classifications
```

### Test Markers

```python
# Fast unit test (default)
def test_something():
    pass

# Integration test (requires API keys)
@pytest.mark.integration
def test_llm_feature():
    pass

# Slow test (>1 second)
@pytest.mark.slow
def test_performance():
    pass

# Evaluation test (for LangSmith)
@pytest.mark.evaluation
def test_with_langsmith():
    pass
```

### Running Specific Tests

```bash
# Only unit tests
pytest -m unit

# Skip integration tests
pytest -m "not integration"

# Only integration tests
pytest -m integration --langsmith

# Only slow tests
pytest -m slow

# Exclude slow tests
pytest -m "not slow"
```

### Coverage Goals

- **Overall**: ≥90% code coverage
- **New features**: 100% coverage required
- **Critical paths**: 100% coverage (classification, retrieval)

```bash
# Check coverage
uv run pytest --cov=src --cov-report=html
open htmlcov/index.html  # View detailed coverage report
```

---

## Code Style

### Python Style Guide

**Tool**: Ruff (replaces Black, isort, flake8)

**Configuration**: `pyproject.toml`

```toml
[tool.ruff]
line-length = 120
target-version = "py39"
```

### Formatting

```bash
# Auto-format all files
uv run ruff format .

# Check formatting without changes
uv run ruff format --check .
```

### Linting

```bash
# Run linter and auto-fix
uv run ruff check . --fix

# Check without fixing
uv run ruff check .
```

### Type Hints

**Required**: All functions must have type hints.

```python
# ✅ Good
def classify(query: str) -> QueryClassification:
    pass

# ❌ Bad
def classify(query):
    pass
```

**Type checking**:
```bash
mypy src/
```

### Docstrings

**Format**: Google-style docstrings

```python
def classify(query: str, use_llm_fallback: bool = True) -> QueryClassification:
    """Classify query using regex first, then LLM fallback if needed.

    Args:
        query: User query text
        use_llm_fallback: Whether to use LLM for low-confidence results

    Returns:
        QueryClassification with highest confidence

    Raises:
        ValueError: If query is empty

    Example:
        >>> classifier = QueryClassifier()
        >>> result = classifier.classify("Show me chapter 2 verse 47")
        >>> result.query_type
        'verse_lookup'
    """
```

### Naming Conventions

| Type | Convention | Example |
|------|------------|---------|
| Module | `snake_case` | `query_classifier.py` |
| Class | `PascalCase` | `QueryClassifier` |
| Function | `snake_case` | `classify_regex()` |
| Variable | `snake_case` | `query_type` |
| Constant | `UPPER_SNAKE_CASE` | `VERSE_PATTERNS` |
| Private | `_leading_underscore` | `_internal_helper()` |

### Import Organization

```python
# Standard library
import logging
import re
from typing import Optional

# Third-party
from langchain_anthropic import ChatAnthropic
from pydantic import BaseModel

# Local
from bhagavad_gita_chatbot.agents.models import QueryClassification
from bhagavad_gita_chatbot.core.config import Settings
```

---

## Debugging

### Logging

**Configuration**:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)
```

**Usage in code**:
```python
logger.debug("Detailed debugging information")
logger.info("High-level info about program flow")
logger.warning("Warning about potential issues")
logger.error("Error occurred but program continues")
logger.exception("Error with full traceback")
```

**Environment variable control**:
```bash
# Set log level via environment
export LOG_LEVEL=DEBUG
python your_script.py
```

### LangSmith Tracing

**Enable tracing**:
```bash
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY=your_key
export LANGCHAIN_PROJECT=bhagavad-gita-chatbot
```

**View traces**: https://smith.langchain.com

**Example**:
```python
from bhagavad_gita_chatbot.agents import QueryClassifier

# All LLM calls automatically traced
classifier = QueryClassifier()
result = classifier.classify("What is karma yoga?")
# Check LangSmith UI for detailed trace
```

### Interactive Debugging

**Using pdb**:
```python
import pdb

def classify(query: str):
    pdb.set_trace()  # Breakpoint here
    result = self.classify_regex(query)
    return result
```

**Using VS Code debugger**:
1. Set breakpoint in editor
2. Run "Python: Debug Tests" or "Python: Debug Python File"

---

## Deployment

### Environment Configuration

**Production checklist**:
- [ ] Set all required API keys in `.env`
- [ ] Enable LangSmith tracing for monitoring
- [ ] Configure appropriate log level (`INFO` or `WARNING`)
- [ ] Set vector DB path to persistent storage
- [ ] Configure embedding cache directory
- [ ] Enable backup schedule for vector DB

**Example production `.env`**:
```bash
# LLM
ANTHROPIC_API_KEY=your_production_key
LLM_PROVIDER=anthropic

# LangSmith (for monitoring)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_PROJECT=bhagavad-gita-chatbot-prod

# Vector DB
VECTOR_DB_PATH=/data/chroma_db
VECTOR_DB_PROVIDER=chroma

# Embeddings
EMBEDDING_CACHE_DIR=/cache/embeddings
EMBEDDING_CACHE_ENABLED=true

# Logging
LOG_LEVEL=INFO
```

### Docker Deployment (Future)

```dockerfile
# Dockerfile (planned)
FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install uv && uv sync

COPY src/ src/
COPY Gita/ Gita/

CMD ["uvicorn", "bhagavad_gita_chatbot.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Best Practices

### 1. Always Use TDD

- Write test FIRST, code SECOND
- One test at a time
- Confirm RED → GREEN → REFACTOR

### 2. Keep Functions Small

- Single responsibility
- <50 lines per function
- Extract complex logic into helper functions

### 3. Use Pydantic Models

- Validate inputs
- Type-safe data structures
- Clear schema for outputs

### 4. Handle Errors Gracefully

```python
try:
    result = classifier.classify(query)
except ValueError as e:
    logger.error(f"Invalid query: {e}")
    return default_response
```

### 5. Cache Expensive Operations

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_verse_embedding(verse_id: str) -> List[float]:
    # Expensive embedding generation cached
    return embedder.embed(verse_text)
```

### 6. Use Type Hints Everywhere

- Helps catch bugs early
- Improves IDE autocomplete
- Documents expected types

### 7. Write Clear Commit Messages

Follow Conventional Commits:
```
feat(agents): add Router agent with confidence-based routing
fix(embeddings): correct batch size calculation
docs(api): update QueryClassifier examples
test(classifier): add edge case for empty queries
refactor(vector_db): simplify search query builder
```

---

## Troubleshooting

### Common Issues

#### 1. API Key Errors

**Error**: `AuthenticationError: Invalid API key`

**Solution**:
```bash
# Check .env file
cat .env | grep API_KEY

# Verify key is loaded
python -c "from bhagavad_gita_chatbot.core import Settings; s = Settings(); print(s.anthropic_api_key[:10])"
```

#### 2. Import Errors

**Error**: `ModuleNotFoundError: No module named 'bhagavad_gita_chatbot'`

**Solution**:
```bash
# Activate virtual environment
source .venv/bin/activate

# Reinstall in editable mode
uv sync
```

#### 3. Test Failures

**Error**: Tests fail in CI but pass locally

**Solution**:
- Check for environment-specific dependencies
- Ensure `.env` not committed to repo
- Use mocks for external services
- Mark integration tests with `@pytest.mark.integration`

---

## Resources

### Documentation

- [API Reference](./api-reference.md)
- [LangSmith Integration](./langsmith-integration.md)
- [Architecture Diagrams](../analysis/diagrams/)
- [PRD](../tasks/0001-prd-bhagavad-gita-chatbot.md)

### External Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Anthropic Claude API](https://docs.anthropic.com/claude/reference)
- [LangSmith Docs](https://docs.smith.langchain.com/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [uv Documentation](https://github.com/astral-sh/uv)

### Community

- GitHub Issues: Report bugs and request features
- GitHub Discussions: Ask questions and share ideas

---

## Contributing Checklist

Before submitting a PR:

- [ ] All tests pass (`uv run pytest -v`)
- [ ] Code formatted (`uv run ruff format .`)
- [ ] Linting passes (`uv run ruff check .`)
- [ ] Type checking passes (`mypy src/`)
- [ ] Coverage ≥90% (`uv run pytest --cov`)
- [ ] Documentation updated
- [ ] Commit messages follow Conventional Commits
- [ ] PR description includes:
  - What changed
  - Why it changed
  - How to test it

---

**Last Updated**: 2025-10-11
**Version**: 0.1.0
**Maintainers**: Bhagavad Gita Chatbot Team
