-- Initialize pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Verify pgvector installation
SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';

-- Create conversations table
CREATE TABLE IF NOT EXISTS conversations (
    session_id UUID PRIMARY KEY,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    metadata JSONB
);

-- Create conversation_turns table with vector support
CREATE TABLE IF NOT EXISTS conversation_turns (
    turn_id SERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES conversations(session_id) ON DELETE CASCADE,
    turn_number INTEGER NOT NULL,
    timestamp TIMESTAMP NOT NULL DEFAULT NOW(),
    user_query TEXT NOT NULL,
    bot_response TEXT NOT NULL,
    query_type VARCHAR(20),
    state JSONB,
    embedding VECTOR(384),  -- all-MiniLM-L6-v2 dimension
    UNIQUE(session_id, turn_number)
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_turns_session_id ON conversation_turns(session_id);
CREATE INDEX IF NOT EXISTS idx_turns_timestamp ON conversation_turns(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_turns_query_fts ON conversation_turns USING GIN(to_tsvector('english', user_query));
CREATE INDEX IF NOT EXISTS idx_turns_response_fts ON conversation_turns USING GIN(to_tsvector('english', bot_response));
CREATE INDEX IF NOT EXISTS idx_turns_embedding ON conversation_turns USING ivfflat(embedding vector_cosine_ops) WITH (lists = 100);

-- Insert test data for POC
INSERT INTO conversations (session_id, created_at) VALUES
('11111111-1111-1111-1111-111111111111', NOW() - INTERVAL '1 hour');

-- Verification queries
SELECT 'Database initialized successfully!' AS status;
SELECT COUNT(*) AS conversation_count FROM conversations;
SELECT COUNT(*) AS turn_count FROM conversation_turns;
