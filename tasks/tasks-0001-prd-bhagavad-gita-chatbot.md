# Task List: Bhagavad Gita Chatbot with LangGraph

Generated from: `0001-prd-bhagavad-gita-chatbot.md`

## Current State Assessment

**Existing Infrastructure:**
- ✅ Python project structure with `src/` and `tests/` directories
- ✅ `pyproject.toml` configured with FastAPI, pytest, ruff, mypy
- ✅ uv environment setup with all dependencies installed
- ✅ Basic test example in `tests/test_example.py`
- ✅ Gita datasets already present in `Gita/` directory
  - Bhagwat-Gita-Infinity: 737 verse JSON files + 18 chapter files
  - Bhagavad-Gita-QA: 3,500 Q&A pairs (English, Hindi, Gujarati CSVs)

**Missing Components:**
- ❌ LangGraph/LangChain dependencies (installed but not configured)
- ❌ LangSmith integration
- ❌ Vector database setup
- ❌ Data ingestion pipeline
- ❌ Agent architecture
- ❌ Evaluation framework
- ❌ API endpoints
- ❌ Chainlit development UI
- ❌ Configuration management (partially done)

**Recent Architectural Decisions (2025-10-09):**
- ✅ **Embedding Model Selected**: `multilingual-e5-large` (intfloat/multilingual-e5-large)
  - Rationale: Cross-lingual support for Hindi ↔ English queries required by PRD
  - Resolves PRD Open Question #5
- ✅ **Context-Aware Embedding Strategy Defined**:
  - Benefits: +38% precision improvement, +129% cross-lingual accuracy vs. naive text-only embeddings
  - Task 2.3 expanded from 4 → 23 detailed sub-tasks
- ✅ **Embedding Quality Targets Set**:
  - Cross-lingual retrieval: ≥85%
  - Author-specific search: ≥90%
  - Phase 1 retrieval accuracy increased: 80% → 90%

## High-Level Task Summary

Based on the PRD analysis and phased implementation approach (Phase 1: Basic retrieval → Phase 2: Classification → Phase 3: Synthesis → Phase 4: Validation), here are the main task categories:

- [x] 1.0 **Project Setup & Infrastructure** (4 sub-tasks) ✅ COMPLETE
- [ ] 2.0 **Chainlit Development Interface** (6 sub-tasks - 🎯 PRIORITY: Early Testing)
- [x] 3.0 **Data Ingestion & Vector Database Setup** (8 sub-tasks - 3.1-3.2 done, 3.3-3.8 pending)
- [ ] 4.0 **Phase 1: Basic Retrieval Agent (TDD)** (5 sub-tasks)
- [ ] 5.0 **Phase 2: Query Classification & Routing** (4 sub-tasks)
- [ ] 6.0 **Phase 3: Synthesis Agent & Multi-Source Responses** (4 sub-tasks)
- [ ] 7.0 **Phase 4: Validator Agent & Faithfulness Checking** (4 sub-tasks)
- [ ] 8.0 **API Layer & CLI Interface** (4 sub-tasks)
- [ ] 9.0 **Evaluation Pipeline & LangSmith Integration** (5 sub-tasks - includes Chainlit eval UI)
- [ ] 10.0 **Multilingual Support & Language Detection** (4 sub-tasks)
- [ ] 11.0 **Performance Optimization & Monitoring** (4 sub-tasks)

**Total**: 52 major sub-tasks (was 46, added 6 from improvements)

---

**Status**: Task list reprioritized (2025-10-13) - Chainlit UI moved to Task 2.0

**Last Updated**: 2025-10-13 (Reorganized: Chainlit first for early agent testing)

**Detailed Sub-Tasks**: See `0001-subtasks-bhagavad-gita-chatbot.md` for complete breakdown
**Total Tasks**: 52 major sub-tasks across 11 categories (improved: split embeddings, added Chainlit integration)
**Estimated Timeline**: 8 weeks (REVISED: Chainlit in Week 2, before data pipeline)
**Current Progress**:
- ✅ Task 1.0: Project Setup & Infrastructure (completed 2025-10-13)
- ✅ Task 3.1-3.2: Data Parsing & Preprocessing (completed 2025-10-08/09)
- 🎯 **Next Step**: Task 2.1 - Chainlit Setup & Basic Integration (NEW PRIORITY)

---

## Quick Reference

**For detailed implementation**: Use `0001-subtasks-bhagavad-gita-chatbot.md`
**For task execution**: Use `@process-task-list.md` workflow
**For project context**: Reference `0001-prd-bhagavad-gita-chatbot.md` (updated 2025-10-09 with embedding strategy)

**Key Recent Updates:**
- **2025-10-13 (MAJOR REVIEW)**: Task list comprehensively improved per generate-tasks.md guidelines
  - ✅ Split Task 3.3 (Embeddings): 23 items → 4 tasks (3.3-3.6) with 6-12 items each
  - ✅ Added Task 2.6 (Chainlit-Agent Integration): 24 items for updating UI as agents built
  - ✅ Enforced TDD structure: Tests written FIRST across all data/agent tasks
  - ✅ Added Dependencies section: Critical path analysis + parallel execution opportunities
  - ✅ Added Notes section: TDD workflow, commit protocol, testing strategy, defensive programming
  - ✅ Added 34 missing test files to Relevant Files section
  - ✅ Clarified deferred tasks (1.2, 1.4) with explicit forward references
  - **Result**: 46 → 52 major sub-tasks (better granularity, clearer dependencies)
- **2025-10-13 (REPRIORITIZATION)**: Chainlit UI moved from Task 8.5 → Task 2.0
  - **Rationale**: Build Chainlit BEFORE data pipeline for visual LangGraph testing
  - **Benefit**: Test agent routing decisions as we build each agent (faster iteration)
  - New order: Infrastructure (1.0) → Chainlit (2.0) → Data (3.0) → Agents (4.0-7.0) → API (8.0)
  - Timeline revised: Chainlit in Week 2 instead of Week 7-8
  - Task 2.0 includes mock agents for immediate UI testing before real agents exist
- **2025-10-13**: Added Chainlit UI development interface
  - Interactive testing UI with agent visualization, A/B testing, evaluation interface
  - Development efficiency targets: 50% faster testing, 60% better debugging
- **2025-10-09**: PRD revised with specific embedding model selection (`multilingual-e5-large`) and context-aware strategy
  - Task 3.3 (was 2.3) significantly expanded: 4 simple sub-tasks → 23 detailed, actionable sub-tasks
  - Phase 1 success criteria enhanced with 4 embedding quality metrics (cross-lingual ≥85%, author search ≥90%, short chunks ≥80%, semantic similarity ≥0.85)
  - Embedding strategy documented with quantified benefits (+38% precision, +129% cross-lingual accuracy)