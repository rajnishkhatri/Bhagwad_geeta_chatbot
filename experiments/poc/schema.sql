-- Schema definition for POC
-- This file documents the database schema used in the POC

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Conversations table: Stores session metadata
CREATE TABLE conversations (
    session_id UUID PRIMARY KEY,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    metadata JSONB
);

-- Conversation turns table: Stores individual user-bot exchanges
CREATE TABLE conversation_turns (
    turn_id SERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES conversations(session_id) ON DELETE CASCADE,
    turn_number INTEGER NOT NULL,
    timestamp TIMESTAMP NOT NULL DEFAULT NOW(),
    user_query TEXT NOT NULL,
    bot_response TEXT NOT NULL,
    query_type VARCHAR(20),  -- e.g., 'verse_lookup', 'thematic', 'philosophical'
    state JSONB,  -- LangGraph state snapshot
    embedding VECTOR(384),  -- Sentence embedding for semantic search
    UNIQUE(session_id, turn_number)
);

-- Performance indexes
CREATE INDEX idx_turns_session_id ON conversation_turns(session_id);
CREATE INDEX idx_turns_timestamp ON conversation_turns(timestamp DESC);

-- Full-text search indexes for keyword filtering (hybrid search)
CREATE INDEX idx_turns_query_fts ON conversation_turns
    USING GIN(to_tsvector('english', user_query));
CREATE INDEX idx_turns_response_fts ON conversation_turns
    USING GIN(to_tsvector('english', bot_response));

-- Vector similarity index (IVFFlat for approximate nearest neighbor)
-- lists = 100 is appropriate for up to 10,000 rows
-- For production, adjust based on dataset size: lists ≈ sqrt(num_rows)
CREATE INDEX idx_turns_embedding ON conversation_turns
    USING ivfflat(embedding vector_cosine_ops) WITH (lists = 100);

-- Query performance expectations:
-- - Session lookup (idx_turns_session_id): <10ms
-- - Keyword filter (idx_turns_query_fts): <50ms for <1000 rows
-- - Vector search (idx_turns_embedding): <100ms for <1000 rows
-- - Hybrid search: <300ms total (keyword filter + vector re-ranking)
