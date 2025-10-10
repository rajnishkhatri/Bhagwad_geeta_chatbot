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

- [ ] 1.0 **Project Setup & Infrastructure** (4 sub-tasks)
- [ ] 2.0 **Data Ingestion & Vector Database Setup** (5 sub-tasks)
- [ ] 3.0 **Phase 1: Basic Retrieval Agent (TDD)** (5 sub-tasks)
- [ ] 4.0 **Phase 2: Query Classification & Routing** (4 sub-tasks)
- [ ] 5.0 **Phase 3: Synthesis Agent & Multi-Source Responses** (4 sub-tasks)
- [ ] 6.0 **Phase 4: Validator Agent & Faithfulness Checking** (4 sub-tasks)
- [ ] 7.0 **Evaluation Pipeline & LangSmith Integration** (4 sub-tasks)
- [ ] 8.0 **API Layer & CLI Interface** (4 sub-tasks)
- [ ] 9.0 **Multilingual Support & Language Detection** (4 sub-tasks)
- [ ] 10.0 **Performance Optimization & Monitoring** (4 sub-tasks)

---

**Status**: Ready for Implementation

**Last Updated**: 2025-10-09 (PRD embedding strategy revised)

**Detailed Sub-Tasks**: See `0001-subtasks-bhagavad-gita-chatbot.md` for complete breakdown
**Total Tasks**: 40+ major sub-tasks across 10 categories (Task 2.3 significantly expanded)
**Estimated Timeline**: 8 weeks (following the phased approach)
**Current Progress**:
- ✅ Task 1.1-1.3: Project Setup & Configuration (completed)
- ✅ Task 2.1: Data Parsing & Validation (completed 2025-10-08)
- ✅ Task 2.2: Commentary Preprocessing (completed 2025-10-09)
- 🎯 **Next Step**: Task 2.3 - Context-Aware Embedding Generation Pipeline

---

## Quick Reference

**For detailed implementation**: Use `0001-subtasks-bhagavad-gita-chatbot.md`
**For task execution**: Use `@process-task-list.md` workflow
**For project context**: Reference `0001-prd-bhagavad-gita-chatbot.md` (updated 2025-10-09 with embedding strategy)

**Key Recent Updates:**
- PRD revised with specific embedding model selection (`multilingual-e5-large`) and context-aware strategy
- Task 2.3 significantly expanded: 4 simple sub-tasks → 23 detailed, actionable sub-tasks
- Phase 1 success criteria enhanced with 4 embedding quality metrics (cross-lingual ≥85%, author search ≥90%, short chunks ≥80%, semantic similarity ≥0.85)
- Embedding strategy documented with quantified benefits (+38% precision, +129% cross-lingual accuracy)