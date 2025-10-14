# LangSmith Testing Guide

## Overview
This guide shows how to run tests with LangSmith tracing enabled to monitor test execution and debug issues.

## Configuration

### Environment Variables (`.env`)
The following LangSmith environment variables are configured in your `.env` file:

```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT="bhagavad-gita-chatbot"
LANGCHAIN_API_KEY=your_langchain_api_key_here
```

### Automatic Loading
Environment variables are **automatically loaded** via `tests/conftest.py`:

```python
from dotenv import load_dotenv
load_dotenv()  # Loads .env at test session start
```

## Running Tests with LangSmith Tracing

### Method 1: Run Specific Test File (Recommended)
```bash
uv run pytest tests/test_langsmith_datasets.py -v
```

### Method 2: Run All Tests
```bash
uv run pytest -v
```

### Method 3: Run with Coverage
```bash
uv run pytest tests/test_langsmith_datasets.py -v --cov=bhagavad_gita_chatbot.evaluation
```

### Method 4: Run Specific Test Class
```bash
uv run pytest tests/test_langsmith_datasets.py::TestDatasetManager -v
```

### Method 5: Run Single Test
```bash
uv run pytest tests/test_langsmith_datasets.py::TestDatasetManager::test_create_dataset_success -v
```

## Viewing Traces in LangSmith

### Access LangSmith Dashboard
1. **URL:** https://smith.langchain.com
2. **Login** with your LangChain account
3. **Navigate** to project: `bhagavad-gita-chatbot`

### What You'll See
- **Test runs** with timestamps
- **Execution traces** for each test
- **Performance metrics** (latency, token usage)
- **Error details** if tests fail
- **Input/output** for each function call

### Filtering Traces
- **By test name:** Use search to find specific tests
- **By date:** Filter by test run date
- **By status:** Filter passed/failed tests
- **By metadata:** Filter by task_id, test_type, etc.

## Test Structure

### Test Files
- `tests/test_langsmith_datasets.py` - LangSmith dataset management tests (15 tests)
- `tests/test_embeddings.py` - Embedding generation tests (18 tests)
- `tests/test_embedding_quality.py` - Embedding quality validation (17 tests)
- `tests/test_data_parser.py` - Data parsing tests
- `tests/test_integration_data_pipeline.py` - Integration tests

### Test Classes in `test_langsmith_datasets.py`
1. **TestTaskTestCase** - Data model tests (2 tests)
2. **TestDatasetManager** - Dataset CRUD operations (9 tests)
3. **TestCreateEvaluationDatasets** - High-level dataset creation (4 tests)

## Debugging with LangSmith

### Enable Verbose Tracing
```bash
# Add -s flag to see print statements
uv run pytest tests/test_langsmith_datasets.py -v -s
```

### Check Specific Test Trace
1. Run the test
2. Go to LangSmith dashboard
3. Find the test run by name
4. Click on trace to see execution flow
5. Examine inputs/outputs at each step

### Common Issues

#### Traces Not Appearing
- **Check API key:** Verify `LANGCHAIN_API_KEY` is set correctly
- **Check tracing enabled:** Ensure `LANGCHAIN_TRACING_V2=true`
- **Check project name:** Verify `LANGCHAIN_PROJECT` matches dashboard
- **Check network:** Ensure you have internet access

#### Wrong Project
```bash
# Edit .env and update project name
LANGCHAIN_PROJECT="your-project-name"
```

## Example Test Run Output

```bash
$ uv run pytest tests/test_langsmith_datasets.py -v

============================= test session starts ==============================
platform darwin -- Python 3.11.13, pytest-8.4.2, pluggy-1.6.0
cachedir: .pytest_cache
rootdir: /Users/rajnishkhatri/Documents/dev_task
configfile: pyproject.toml
plugins: asyncio-1.2.0, anyio-4.11.0, langsmith-0.4.32, cov-7.0.0
collecting ... collected 15 items

tests/test_langsmith_datasets.py::TestTaskTestCase::test_create_test_case PASSED [  6%]
tests/test_langsmith_datasets.py::TestTaskTestCase::test_test_case_minimal PASSED [ 13%]
tests/test_langsmith_datasets.py::TestDatasetManager::test_init_with_project_name PASSED [ 20%]
tests/test_langsmith_datasets.py::TestDatasetManager::test_create_dataset_success PASSED [ 33%]
...
============================== 15 passed in 0.09s =========================
```

## Advanced Usage

### Run Tests with Custom Project
```bash
# Override project name for specific test run
LANGCHAIN_PROJECT="test-experiment" uv run pytest tests/test_langsmith_datasets.py -v
```

### Disable Tracing Temporarily
```bash
# Set tracing to false for one run
LANGCHAIN_TRACING_V2=false uv run pytest tests/test_langsmith_datasets.py -v
```

### Run with Pytest Markers
```bash
# Run only unit tests
uv run pytest -m unit -v

# Run only slow tests
uv run pytest -m slow -v

# Skip integration tests
uv run pytest -m "not integration" -v
```

## Best Practices

1. **Always check traces** after running important tests
2. **Use descriptive test names** for easier trace identification
3. **Add metadata** to test cases for better filtering
4. **Monitor latency** to catch performance regressions
5. **Review failed traces** to understand error context

## Related Documentation

- [LangSmith Documentation](https://docs.smith.langchain.com/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Project Testing Guide](../README.md#testing)

## Troubleshooting

### Reset LangSmith Cache
```bash
# Clear pytest cache
rm -rf .pytest_cache
```

### Verify Configuration
```bash
# Check environment variables are loaded
uv run python -c "from dotenv import load_dotenv; import os; load_dotenv(); \
  print(f'TRACING: {os.getenv(\"LANGCHAIN_TRACING_V2\")}'); \
  print(f'PROJECT: {os.getenv(\"LANGCHAIN_PROJECT\")}')"
```

---

**Last Updated:** October 11, 2025  
**Maintainer:** Development Team


