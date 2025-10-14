# LangSmith Quick Reference

## 🚀 Running Full Integration Tests

### Complete Test Suite (NO MOCKS)
```bash
uv run pytest tests/integration/test_langsmith_full_integration.py -v
```

### With Detailed Output
```bash
uv run pytest tests/integration/test_langsmith_full_integration.py -v -s
```

### Quick Verification
```bash
uv run python scripts/verify_langsmith.py
```

---

## 📊 Test Results Summary

**Status:** ✅ **ALL 12 TESTS PASSED**

| Category | Tests | Status |
|----------|-------|--------|
| API Connection | 2 | ✅ |
| Dataset Management | 5 | ✅ |
| Trace Generation | 4 | ✅ |
| Cleanup | 1 | ✅ |

---

## 🌐 View in LangSmith

### Main Project
```
https://smith.langchain.com/projects?name=bhagavad-gita-chatbot
```

### Latest Test Run
```
https://smith.langchain.com/projects?name=bhagavad-gita-chatbot-test-20251011_131623
```

---

## ⚙️ Configuration

### Environment Variables (Auto-Loaded)
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=bhagavad-gita-chatbot
LANGCHAIN_API_KEY=lsv2_pt_3277020ad190...
```

Location: `.env` (auto-loaded via `tests/conftest.py`)

---

## 📝 What Was Created

### In Your LangSmith Account:
✅ **Projects:** Main + Test projects with timestamps  
✅ **Datasets:** Test dataset with 11 examples  
✅ **Traces:** 6+ traces including nested hierarchies  

### Example Traces:
1. `bhagavad_gita_verse_lookup_integration` - Verse lookup
2. `complete_verse_retrieval` - Nested trace (parent)
   - `fetch_verse_text` (child)
   - `fetch_commentary` (child)
3. `embedding_pipeline` - Embedding generation
   - `preprocess_verses` (child)
   - `generate_embeddings` (child)

---

## 🔍 Key Differences from Unit Tests

### Unit Tests (`test_langsmith_datasets.py`)
- ❌ Uses **MOCKS** (no real API calls)
- ✅ Fast (0.09s)
- ✅ No external dependencies
- ❌ Doesn't create real data
- ❌ Not visible in LangSmith dashboard

### Integration Tests (`test_langsmith_full_integration.py`)
- ✅ Uses **REAL API** (no mocks)
- ⚠️  Slower (6.87s)
- ⚠️  Requires API key
- ✅ Creates real data
- ✅ **Visible in LangSmith dashboard**

---

## 📚 Documentation

- **Full Report:** `analysis/langsmith-full-integration-test-results.md`
- **Testing Guide:** `docs/langsmith-testing-guide.md`
- **Troubleshooting:** `LANGSMITH_TROUBLESHOOTING.md`

---

## 💡 Quick Commands

### Verify LangSmith Connection
```bash
uv run python -c "
from dotenv import load_dotenv
from langsmith import Client
load_dotenv()
client = Client()
print(f'✅ Connected: {client.api_url}')
"
```

### List Your Projects
```bash
uv run python scripts/verify_langsmith.py
```

### Run Single Integration Test
```bash
uv run pytest tests/integration/test_langsmith_full_integration.py::TestLangSmithFullIntegration::test_08_send_traced_run -v -s
```

---

**Last Updated:** October 11, 2025  
**Status:** Fully Operational ✅


