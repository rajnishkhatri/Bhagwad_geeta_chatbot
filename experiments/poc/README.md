# Chainlit + LangGraph Integration POC

**Purpose:** Validate technical feasibility of integrating Chainlit UI with LangGraph multi-agent workflows, supporting multi-turn conversations with database persistence.

**Duration:** 3 days

**Goal:** Make a Go/No-Go decision before committing to full 4-week implementation.

---

## Prerequisites

### Required Tools
- Python 3.11+
- Docker and Docker Compose
- PostgreSQL client (optional, for debugging)

### Python Dependencies
```bash
# Install dependencies
uv pip install langgraph chainlit asyncpg pgvector sentence-transformers numpy
```

---

## Setup Instructions

### 1. Start PostgreSQL with pgvector

```bash
cd experiments/poc
docker-compose up -d
```

**Verify database is ready:**
```bash
docker-compose ps
# Should show postgres container as "Up" and "healthy"
```

**Check logs:**
```bash
docker-compose logs postgres
# Should see "database system is ready to accept connections"
```

### 2. Verify Database Setup

```bash
# Connect to database
docker exec -it poc_postgres psql -U pocuser -d pocdb

# Verify pgvector extension
pocdb=# \dx
# Should show "vector" extension

# Verify tables exist
pocdb=# \dt
# Should show "conversations" and "conversation_turns" tables

# Exit
pocdb=# \q
```

---

## Running POC Tests

### Day 1: LangGraph + Chainlit Streaming

**Test 1: Simple LangGraph workflow**
```bash
python simple_graph.py
```
**Expected output:**
- Two test runs: ainvoke() and astream()
- Total execution time: ~1.0s (0.5s per node)
- Events printed with timestamps

**Test 2: Chainlit step visualization**
```bash
chainlit run chainlit_poc.py
```
**Expected behavior:**
- Open browser to http://localhost:8000
- Send any message
- See 2 steps update in real-time
- Each step shows input/output

**Test 3: Integrated streaming**
```bash
chainlit run integrated_poc.py
```
**Expected behavior:**
- Send any message
- See 2 pre-announced steps update as workflow executes
- Final summary shows overhead (<100ms target)

**Success Criteria:**
- [ ] Streaming overhead <100ms
- [ ] Steps appear in correct order
- [ ] Real-time updates work smoothly

---

### Day 2: Database + Vector Search

**Test 4: Vector search performance**
```bash
python vector_search_poc.py
```
**Expected output:**
- Benchmarks at 10, 100, 1000 rows
- P95 latency <100ms for all dataset sizes
- Final summary: "All benchmarks passed"

**Success Criteria:**
- [ ] P95 latency <100ms for 1000 rows
- [ ] Latency scales sub-linearly
- [ ] No database connection errors

**Test 5: Hybrid search optimization**
```bash
python hybrid_search.py
```
**Expected output:**
- Comparison of pure semantic vs hybrid search
- 2-3x speedup for hybrid approach
- P95 latency <300ms for hybrid

**Success Criteria:**
- [ ] Hybrid search faster than pure semantic
- [ ] P95 latency <300ms
- [ ] Relevance quality maintained

---

### Day 3: Full Integration

**Test 6: End-to-end multi-turn conversation**
```bash
chainlit run full_integration_poc.py
```
**Expected behavior:**
- Send first message (e.g., "What is dharma?")
- See context retrieval + workflow execution
- Send related second message (e.g., "Tell me more about it")
- See previous context retrieved and used
- Total latency <2000ms per turn

**Test scenario:**
1. **Turn 1:** "What is dharma?" (cold start, no context)
2. **Turn 2:** "How do I practice it?" (should retrieve Turn 1 context)
3. **Turn 3:** "Give me an example" (should retrieve relevant context)

**Success Criteria:**
- [ ] Total latency <2000ms per turn
- [ ] Context retrieval <500ms
- [ ] Relevant conversation history retrieved
- [ ] Database persistence works across turns
- [ ] No errors or crashes

---

## Expected Performance Targets

| Component | Target | Test |
|-----------|--------|------|
| Streaming Overhead | <100ms | integrated_poc.py |
| Vector Search (1000 rows) | <100ms P95 | vector_search_poc.py |
| Hybrid Search | <300ms P95 | hybrid_search.py |
| Context Retrieval | <500ms | full_integration_poc.py |
| Workflow Execution | <1000ms | full_integration_poc.py |
| **Total Turn Latency** | **<2000ms** | **full_integration_poc.py** |

---

## Troubleshooting

### Database Connection Failed
```bash
# Check if PostgreSQL is running
docker-compose ps

# Restart if needed
docker-compose down
docker-compose up -d

# Wait for health check
docker-compose ps
```

### pgvector Extension Not Found
```bash
# Verify image
docker-compose images
# Should show "pgvector/pgvector:pg16"

# Check logs
docker-compose logs postgres | grep vector
```

### Slow Vector Search
```bash
# Check if index exists
docker exec -it poc_postgres psql -U pocuser -d pocdb -c "\d conversation_turns"
# Should show idx_turns_embedding index

# If missing, create it
docker exec -it poc_postgres psql -U pocuser -d pocdb -c "CREATE INDEX idx_turns_embedding ON conversation_turns USING ivfflat(embedding vector_cosine_ops) WITH (lists = 100);"
```

### Chainlit Port Already in Use
```bash
# Use different port
chainlit run full_integration_poc.py --port 8001
```

---

## Clean Up

```bash
# Stop database
docker-compose down

# Remove volumes (deletes all data)
docker-compose down -v
```

---

## Documentation

After completing all tests, document findings in:
- **POC_RESULTS.md**: Fill in all test results, observations, and Go/No-Go recommendation

---

## Files Overview

| File | Purpose | Run Time |
|------|---------|----------|
| `simple_graph.py` | Test LangGraph workflow | ~2s |
| `chainlit_poc.py` | Test Chainlit steps | Interactive |
| `integrated_poc.py` | Test streaming integration | Interactive |
| `vector_search_poc.py` | Benchmark vector search | ~30s |
| `hybrid_search.py` | Compare search approaches | ~60s |
| `full_integration_poc.py` | End-to-end integration | Interactive |
| `docker-compose.yml` | Database setup | - |
| `init.sql` | Database initialization | - |
| `schema.sql` | Schema documentation | - |

---

## Next Steps After POC

### If GO:
1. Review POC_RESULTS.md findings
2. Address any identified risks
3. Proceed with Phase 1 implementation (4-week plan)

### If NO-GO:
1. Document blockers in POC_RESULTS.md
2. Propose alternative architecture
3. Re-assess requirements

### If GO WITH MODIFICATIONS:
1. Document required changes in POC_RESULTS.md
2. Estimate impact on timeline
3. Get stakeholder approval

---

**Questions?** Contact: [Your Name/Team]
