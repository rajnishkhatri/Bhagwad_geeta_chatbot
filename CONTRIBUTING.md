# Contributing to Bhagavad Gita Chatbot

Thank you for your interest in contributing! This project combines **AI Dev Tasks** workflow with **Compound Engineering** principles for systematic, high-quality development.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Code Standards](#code-standards)
- [Testing Requirements](#testing-requirements)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)
- [Code Review](#code-review)

---

## Getting Started

### Prerequisites

- Python 3.11+
- uv (Python package manager)
- Git
- API keys (Anthropic or OpenAI)
- LangSmith account (optional, for tracing)

### Setup Development Environment

```bash
# Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/bhagavad-gita-chatbot.git
cd bhagavad-gita-chatbot

# Install dependencies
uv sync

# Activate virtual environment
source .venv/bin/activate  # Mac/Linux
# OR
.venv\Scripts\activate  # Windows

# Configure environment
cp env.example .env
# Edit .env with your API keys

# Verify installation
uv run pytest -v
```

---

## Development Workflow

This project uses **Compound Engineering** with Claude Code.

### Step 1: Identify Work

**Option A: Pick an existing issue**
```bash
# Find issues labeled "good first issue" or "help wanted"
# on GitHub Issues page
```

**Option B: Create a new feature**
```bash
# Use Claude Code to create a PRD
# @create-prd.md
# Then generate tasks
# @generate-tasks.md
```

### Step 2: Create a Branch

```bash
git checkout -b feature/your-feature-name
# OR
git checkout -b fix/bug-description
```

**Branch naming conventions**:
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation updates
- `test/` - Test additions/improvements
- `refactor/` - Code refactoring

### Step 3: Follow TDD Workflow

**CRITICAL**: This project uses **strict Test-Driven Development**.

#### RED → GREEN → REFACTOR

1. **RED**: Write ONE failing test
   - Test name: `test_should_[result]_when_[condition]`
   - Run test and confirm it **fails**
   - DO NOT write implementation

2. **GREEN**: Write minimal code to pass
   - ONLY enough code to make test pass
   - Run test and confirm it **passes**
   - DO NOT modify the test

3. **REFACTOR**: Improve with tests green
   - Clean up code
   - Keep ALL tests passing
   - Run tests after each change

**Example**:
```python
# 1. RED: Write failing test
def test_should_route_verse_lookup_to_exact_retrieval_when_classified():
    router = Router()
    classification = QueryClassification(query_type="verse_lookup", confidence=0.95)

    strategy = router.route(classification)

    assert strategy == "exact_retrieval"

# Run: pytest tests/test_router.py -v
# Expected: FAIL (Router doesn't exist)

# 2. GREEN: Minimal implementation
class Router:
    def route(self, classification: QueryClassification) -> str:
        if classification.query_type == "verse_lookup":
            return "exact_retrieval"
        return "semantic_search"

# Run: pytest tests/test_router.py -v
# Expected: PASS

# 3. REFACTOR: Improve code
class Router:
    STRATEGY_MAP = {
        "verse_lookup": "exact_retrieval",
        "thematic": "semantic_search",
        "philosophical": "multi_verse_synthesis"
    }

    def route(self, classification: QueryClassification) -> str:
        return self.STRATEGY_MAP.get(
            classification.query_type,
            "semantic_search"
        )

# Run: pytest tests/test_router.py -v
# Expected: PASS
```

### Step 4: Use Compound Engineering Commands

Available in Claude Code:

- `/explore` - Understand codebase before changes
- `/work` - Execute tasks with TDD
- `/test` - Run comprehensive tests
- `/review` - Quality check before commit
- `/docs` - Update documentation
- `/reflect` - Post-implementation analysis

---

## Code Standards

### Python Style

**Tools**: Ruff (formatting + linting)

```bash
# Auto-format
uv run ruff format .

# Lint and auto-fix
uv run ruff check . --fix

# Type check
mypy src/
```

**Line length**: 120 characters

### Type Hints

**Required** for all functions:

```python
# ✅ Good
def classify(query: str) -> QueryClassification:
    pass

# ❌ Bad
def classify(query):
    pass
```

### Docstrings

Use Google-style docstrings:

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

---

## Testing Requirements

### Coverage Target

- **Overall**: ≥90% code coverage
- **New features**: 100% coverage **required**
- **Critical paths**: 100% coverage (classification, retrieval, synthesis)

### Test Types

#### Unit Tests (90%+ of tests)

- Fast (<5 seconds total)
- No API calls (use mocks)
- No file I/O (use mocks)
- Test single functions/methods

```python
def test_should_classify_as_verse_lookup_when_chapter_and_verse_mentioned():
    classifier = QueryClassifier()
    result = classifier.classify_regex("Show me chapter 2 verse 47")
    assert result.query_type == "verse_lookup"
    assert result.confidence >= 0.9
```

#### Integration Tests (5-10% of tests)

- Require API keys
- Network calls allowed
- Marked with `@pytest.mark.integration`

```python
@pytest.mark.integration
def test_llm_classification_with_real_api():
    classifier = QueryClassifier()
    result = classifier.classify_llm("Tell me about selfless action")
    assert result.query_type in ["thematic", "philosophical"]
    assert result.confidence > 0.7
```

### Running Tests

```bash
# Run all tests
uv run pytest -v

# Run with coverage
uv run pytest --cov=src --cov-report=term-missing

# Skip integration tests (faster)
uv run pytest -m "not integration"

# Run only integration tests
uv run pytest -m integration --langsmith

# Run specific test file
uv run pytest tests/test_classifier.py -v

# Run specific test
uv run pytest tests/test_classifier.py::test_should_classify_as_verse_lookup_when_chapter_and_verse_mentioned -v
```

### Test Markers

```python
@pytest.mark.integration  # Requires API keys
@pytest.mark.slow         # Long-running (>1 second)
@pytest.mark.unit         # Fast unit test
@pytest.mark.evaluation   # LangSmith evaluation
```

---

## Commit Guidelines

### Commit Message Format

Follow **Conventional Commits**:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `test`: Adding or updating tests
- `refactor`: Code refactoring
- `perf`: Performance improvement
- `chore`: Maintenance tasks

**Examples**:

```
feat(agents): add Router agent with confidence-based routing

- Implement Router class with route() method
- Add routing strategies for all query types
- Include tests with 100% coverage

Follows TDD RED-GREEN-REFACTOR workflow

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude <noreply@anthropic.com>
```

```
fix(embeddings): correct batch size calculation for edge cases

- Handle batch_size=1 correctly
- Fix off-by-one error in chunk splitting
- Add regression test

Fixes #42
```

```
docs(api): update QueryClassifier usage examples

- Add multilingual query examples
- Document confidence threshold tuning
- Include performance benchmarks
```

### Commit Frequency

- Commit **after each GREEN phase** in TDD cycle
- Small, focused commits are better than large ones
- Each commit should have tests passing

---

## Pull Request Process

### Before Submitting

**Checklist**:
- [ ] All tests pass (`uv run pytest -v`)
- [ ] Code formatted (`uv run ruff format .`)
- [ ] Linting passes (`uv run ruff check .`)
- [ ] Type checking passes (`mypy src/`)
- [ ] Coverage ≥90% (`uv run pytest --cov`)
- [ ] Documentation updated
- [ ] Changelog updated (if applicable)

### PR Title

Use same format as commit messages:

```
feat(agents): Add Router agent with confidence-based routing
```

### PR Description

Include:

1. **What changed**: Brief summary
2. **Why it changed**: Motivation and context
3. **How to test**: Steps to verify changes
4. **Screenshots**: If UI changes
5. **Related issues**: `Fixes #42` or `Closes #123`

**Template**:

```markdown
## What Changed
- Implemented Router agent for query routing
- Added 15 tests with 100% coverage
- Updated documentation

## Why
- Needed to route different query types to appropriate retrieval strategies
- Part of Phase 2 implementation (see PRD #1)

## How to Test
1. Run tests: `pytest tests/test_router.py -v`
2. Try example: `python docs/examples/routing-example.py`

## Related Issues
Closes #15

## Checklist
- [x] Tests added and passing
- [x] Documentation updated
- [x] Code formatted and linted
```

### PR Size

**Prefer small PRs**:
- ✅ Good: <300 lines, single feature
- ⚠️ Acceptable: 300-500 lines, related changes
- ❌ Too large: >500 lines, multiple features

If your PR is large, consider splitting it.

---

## Code Review

### Review Process

1. **Automated checks**: GitHub Actions runs tests, linting
2. **Human review**: Maintainer reviews code
3. **Address feedback**: Make requested changes
4. **Re-review**: Maintainer approves
5. **Merge**: PR merged to main branch

### Review Criteria

Reviewers check for:

- ✅ Tests pass and coverage is sufficient
- ✅ Code follows style guidelines
- ✅ Logic is correct and efficient
- ✅ Documentation is clear and complete
- ✅ No security vulnerabilities
- ✅ Follows TDD principles

### Responding to Feedback

- Be respectful and professional
- Ask for clarification if needed
- Make requested changes promptly
- Explain your reasoning if you disagree
- Learn from feedback

---

## Community Guidelines

### Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Assume good intentions
- Report inappropriate behavior

### Getting Help

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: Questions and ideas
- **Documentation**: [Developer Guide](docs/developer-guide.md)

### Recognition

Contributors are recognized in:
- Commit co-authorship
- Release notes
- Contributors list

---

## Project Structure

```
bhagavad-gita-chatbot/
├── .claude/commands/          # Custom Claude Code commands
├── src/bhagavad_gita_chatbot/ # Source code
│   ├── agents/                # Multi-agent orchestration
│   ├── embeddings/            # Embedding generation
│   ├── vector_db/             # Vector database
│   ├── evaluation/            # Evaluation pipeline
│   └── core/                  # Configuration
├── tests/                     # Test suite
│   ├── integration/           # Integration tests
│   └── test_*.py             # Unit tests
├── docs/                      # Documentation
│   ├── api-reference.md       # API documentation
│   ├── developer-guide.md     # Development guide
│   └── examples/              # Usage examples
├── analysis/                  # Design docs
├── tasks/                     # PRDs and task lists
└── README.md                  # Project overview
```

---

## Key Technologies

| Technology | Purpose | Docs |
|------------|---------|------|
| Python 3.11+ | Language | [python.org](https://python.org) |
| uv | Package manager | [astral.sh/uv](https://github.com/astral-sh/uv) |
| LangGraph | Multi-agent orchestration | [langchain-ai.github.io](https://langchain-ai.github.io/langgraph/) |
| LangSmith | Tracing and evaluation | [docs.smith.langchain.com](https://docs.smith.langchain.com/) |
| Ruff | Formatting and linting | [docs.astral.sh/ruff](https://docs.astral.sh/ruff/) |
| pytest | Testing framework | [pytest.org](https://pytest.org) |

---

## Resources

### Documentation

- [README](README.md) - Project overview
- [Developer Guide](docs/developer-guide.md) - Development workflows
- [API Reference](docs/api-reference.md) - API documentation
- [Architecture](analysis/diagrams/agent-architecture.md) - System design

### External Resources

- [Compound Engineering Article](https://every.to/source-code/how-i-use-claude-code-to-ship-like-a-team-of-five)
- [AI Dev Tasks Repository](https://github.com/snarktank/ai-dev-tasks)
- [LangGraph Tutorial](https://langchain-ai.github.io/langgraph/tutorials/)

---

## Questions?

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Email**: your.email@example.com (for sensitive matters)

---

Thank you for contributing to the Bhagavad Gita Chatbot project! 🙏

**Last Updated**: 2025-10-11
