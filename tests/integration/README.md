# Integration Tests

This directory contains integration tests that require external dependencies such as API keys, network access, or external services.

## Overview

Integration tests verify that components work correctly when integrated with real external services (LLMs, vector databases, LangSmith, etc.). Unlike unit tests, these tests:

- Require API keys and credentials
- Make actual network calls
- May take longer to execute (seconds vs milliseconds)
- Can be affected by rate limits or service availability

## Running Integration Tests

### Prerequisites

1. **API Keys Required**:
   ```bash
   export ANTHROPIC_API_KEY="your_key_here"
   # OR for OpenAI
   export OPENAI_API_KEY="your_key_here"
   ```

2. **LangSmith** (optional but recommended):
   ```bash
   export LANGCHAIN_TRACING_V2=true
   export LANGCHAIN_API_KEY="your_langsmith_key"
   export LANGCHAIN_PROJECT="bhagavad-gita-chatbot-test"
   ```

### Running Tests

**Run all tests (will skip integration if no API key)**:
```bash
pytest
```

**Run only integration tests**:
```bash
pytest -m integration
```

**Run integration tests with LangSmith tracing**:
```bash
pytest -m integration --langsmith
```

**Run specific integration test file**:
```bash
pytest tests/integration/test_langsmith_full_integration.py -v
```

**Skip integration tests explicitly**:
```bash
pytest -m "not integration"
```

## Test Organization

### Unit Tests (Fast, No API Keys)
- **Location**: `tests/test_*.py`
- **Markers**: None or `@pytest.mark.unit`
- **Speed**: <5 seconds total
- **Dependencies**: None

### Integration Tests (Require API Keys)
- **Location**: `tests/` and `tests/integration/`
- **Markers**: `@pytest.mark.integration`
- **Speed**: Variable (5-60 seconds)
- **Dependencies**: API keys, network access

### Test Markers

```python
@pytest.mark.integration  # Requires external services
@pytest.mark.slow         # Long-running (>1 second)
@pytest.mark.unit         # Fast unit test (default)
@pytest.mark.evaluation   # LangSmith evaluation test
```

## Integration Test Categories

### 1. LLM Classification Tests (`tests/test_classifier.py`)

Tests QueryClassifier with real LLM API calls.

**Requires**: `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`

**Tests**:
- `test_should_classify_ambiguous_query_when_using_llm`
- `test_should_classify_verse_lookup_when_using_llm`
- `test_should_provide_reasoning_when_using_llm`
- `test_should_achieve_high_accuracy_on_test_set`
- `test_should_classify_llm_within_timeout`

**Example**:
```bash
export ANTHROPIC_API_KEY="your_key"
pytest tests/test_classifier.py -m integration -v
```

### 2. LangSmith Integration Tests (`tests/integration/test_langsmith_full_integration.py`)

Tests LangSmith dataset creation, tracing, and evaluation.

**Requires**:
- `LANGCHAIN_API_KEY`
- `LANGCHAIN_TRACING_V2=true`

**Tests**:
- Connection verification
- Dataset creation and management
- Traced run execution
- Example retrieval

**Example**:
```bash
export LANGCHAIN_API_KEY="your_langsmith_key"
export LANGCHAIN_TRACING_V2=true
pytest tests/integration/test_langsmith_full_integration.py -v
```

### 3. Embedding Generation Tests (planned)

Tests for real embedding generation with external models.

**Requires**: Model downloads, GPU (optional)

## Test Fixtures

### Mock Fixtures (No API Keys Required)
```python
@pytest.fixture
def mock_llm():
    """Mock LLM for unit testing."""
    from tests.fixtures.mock_llm import create_mock_llm
    return create_mock_llm()

@pytest.fixture
def classifier_with_mock(mock_llm):
    """QueryClassifier with mocked LLM."""
    return QueryClassifier(llm=mock_llm)
```

### Integration Fixtures (Require API Keys)
```python
@pytest.fixture
def classifier():
    """Real QueryClassifier with actual LLM."""
    return QueryClassifier()  # Uses ANTHROPIC_API_KEY from environment
```

## Skipping Tests When API Keys Missing

Tests automatically skip when required credentials are missing:

```python
import os
import pytest

requires_api_key = pytest.mark.skipif(
    not os.getenv("ANTHROPIC_API_KEY"),
    reason="ANTHROPIC_API_KEY not set - skipping integration test"
)

@requires_api_key
@pytest.mark.integration
def test_llm_feature():
    # Test only runs if ANTHROPIC_API_KEY is set
    pass
```

**Output when skipped**:
```
tests/test_classifier.py::test_llm_feature SKIPPED (ANTHROPIC_API_KEY not set)
```

## Troubleshooting

### Issue: Integration tests failing with authentication error

**Cause**: API key not set or invalid

**Solution**:
```bash
# Check if API key is set
echo $ANTHROPIC_API_KEY

# Set API key
export ANTHROPIC_API_KEY="your_key_here"

# Verify it's loaded
pytest tests/test_classifier.py::test_should_classify_ambiguous_query_when_using_llm -v
```

### Issue: Tests skipped unexpectedly

**Cause**: API key not exported in current shell session

**Solution**:
```bash
# Load from .env file
source .env

# Or set explicitly
export ANTHROPIC_API_KEY="your_key"

# Verify
pytest --co -q -m integration  # Should show tests, not skip them
```

### Issue: Rate limit errors

**Cause**: Too many API calls in short time

**Solution**:
```bash
# Run tests sequentially (not in parallel)
pytest -m integration -n 1

# Add delays between tests (if needed)
pytest -m integration --durations=10
```

### Issue: LangSmith traces not appearing

**Cause**: Tracing not enabled or wrong project name

**Solution**:
```bash
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_PROJECT="bhagavad-gita-chatbot-test"
pytest -m integration --langsmith

# Check LangSmith UI
open https://smith.langchain.com
```

## Best Practices

### 1. Use Mocks for Unit Tests

```python
# ✅ Good: Unit test with mock (fast, no API key)
def test_llm_classification_with_mock(classifier_with_mock):
    result = classifier_with_mock.classify_llm("query")
    assert result.query_type == "thematic"

# ❌ Bad: Unit test calling real API (slow, requires key)
def test_llm_classification():
    classifier = QueryClassifier()  # Real LLM
    result = classifier.classify_llm("query")  # Real API call
```

### 2. Mark Integration Tests Clearly

```python
@requires_api_key
@pytest.mark.integration
def test_real_api_call():
    # Test makes actual API call
    pass
```

### 3. Keep Integration Tests Focused

Test integration points, not business logic:

```python
# ✅ Good: Tests LLM integration
@pytest.mark.integration
def test_llm_returns_valid_classification():
    result = classifier.classify_llm("query")
    assert result.query_type in ["verse_lookup", "thematic", "philosophical"]

# ❌ Bad: Tests business logic (should be unit test)
@pytest.mark.integration
def test_regex_pattern_matching():
    # This doesn't need real API - should be unit test
    pass
```

### 4. Clean Up Resources

```python
@pytest.fixture
def temp_langsmith_dataset():
    """Create temporary LangSmith dataset."""
    manager = DatasetManager()
    dataset_id = manager.create_dataset("temp_test_dataset")

    yield dataset_id

    # Cleanup after test
    manager.delete_dataset(dataset_id)
```

## CI/CD Considerations

### GitHub Actions

```yaml
# .github/workflows/test.yml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Run unit tests (no API keys)
        run: pytest -m "not integration"

      - name: Run integration tests (with secrets)
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          LANGCHAIN_API_KEY: ${{ secrets.LANGCHAIN_API_KEY }}
        run: pytest -m integration
```

### Separating Test Runs

```bash
# Fast feedback: Run unit tests first
pytest -m "not integration" -x  # Stop on first failure

# Full validation: Run integration tests after
pytest -m integration --tb=short
```

## Performance Targets

| Test Type | Target Time | Typical |
|-----------|-------------|---------|
| Unit tests (all) | <5s | ~2s |
| Single LLM test | <2s | ~1.5s |
| LangSmith test | <5s | ~3s |
| Full integration suite | <60s | ~30s |

## Related Documentation

- [Developer Guide](../../docs/developer-guide.md) - TDD workflow
- [API Reference](../../docs/api-reference.md) - Module documentation
- [LangSmith Integration](../../docs/langsmith-integration.md) - LangSmith setup

---

**Last Updated**: 2025-10-11
**Maintained by**: Bhagavad Gita Chatbot Team
