"""Hybrid search POC: Keyword filtering + Semantic re-ranking."""

import asyncio
import time
import uuid
from typing import List, Tuple
import asyncpg
import numpy as np
from sentence_transformers import SentenceTransformer
import re

# POC Configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "database": "pocdb",
    "user": "pocuser",
    "password": "pocpassword",
}

# Test queries
TEST_QUERIES = [
    "What is dharma?",
    "How to control the mind?",
    "What happens after death?",
    "Why do we suffer?",
    "What is the nature of the soul?",
]

# Sample data (100 turns for realistic testing)
SAMPLE_TURNS = [
    ("What is dharma according to Bhagavad Gita?", "Dharma refers to righteous duty and moral order..."),
    ("How can I control my mind?", "Lord Krishna teaches mind control through practice and detachment..."),
    ("What does Gita say about the soul?", "The soul (Atman) is eternal, indestructible, and beyond physical form..."),
    ("Why do we experience suffering?", "Suffering arises from attachment, desires, and ignorance of true self..."),
    ("What is karma yoga?", "Karma yoga is the path of selfless action without attachment to results..."),
    ("How to achieve liberation?", "Liberation (Moksha) comes through devotion, knowledge, and selfless action..."),
    ("What is the role of meditation?", "Meditation helps achieve mental clarity, self-realization, and inner peace..."),
    ("How to deal with grief and loss?", "Krishna consoles Arjuna by teaching impermanence of physical existence..."),
    ("What is the meaning of life?", "Life's purpose is self-realization, serving dharma, and spiritual evolution..."),
    ("How to practice detachment?", "Detachment means performing duty without craving for rewards or outcomes..."),
] * 10  # Repeat to get 100 turns


class HybridSearchPOC:
    """POC for testing hybrid search (keyword filter + semantic re-ranking)."""

    def __init__(self):
        self.pool: asyncpg.Pool | None = None
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.session_id = uuid.uuid4()

    async def setup(self):
        """Initialize database connection pool."""
        self.pool = await asyncpg.create_pool(**DB_CONFIG, min_size=2, max_size=5)
        print("✅ Database connection pool created")

    async def teardown(self):
        """Close database connection pool."""
        if self.pool:
            await self.pool.close()
            print("✅ Database connection pool closed")

    def get_embedding(self, text: str) -> List[float]:
        """Generate embedding for text."""
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def extract_keywords(self, query: str) -> List[str]:
        """Extract keywords from query for filtering."""
        # Remove common stop words
        stop_words = {
            "what", "is", "the", "how", "to", "can", "i", "do", "does", "in",
            "of", "a", "an", "and", "or", "but", "from", "with", "about",
        }

        # Tokenize and filter
        words = re.findall(r'\b\w+\b', query.lower())
        keywords = [w for w in words if w not in stop_words and len(w) > 2]

        return keywords

    async def insert_test_data(self, count: int = 100):
        """Insert test conversation turns."""
        print(f"\n📝 Inserting {count} test conversation turns...")

        async with self.pool.acquire() as conn:
            # Create conversation
            await conn.execute(
                """
                INSERT INTO conversations (session_id, created_at)
                VALUES ($1, NOW())
                ON CONFLICT (session_id) DO NOTHING
                """,
                self.session_id,
            )

            # Insert turns
            for i in range(count):
                turn_data = SAMPLE_TURNS[i % len(SAMPLE_TURNS)]
                user_query, bot_response = turn_data

                embedding = self.get_embedding(user_query)

                await conn.execute(
                    """
                    INSERT INTO conversation_turns
                    (session_id, turn_number, user_query, bot_response, embedding)
                    VALUES ($1, $2, $3, $4, $5)
                    """,
                    self.session_id,
                    i + 1,
                    user_query,
                    bot_response,
                    embedding,
                )

        print(f"✅ Inserted {count} conversation turns")

    async def semantic_search(
        self, query: str, session_id: uuid.UUID, top_k: int = 3
    ) -> Tuple[List[Tuple[float, dict]], float]:
        """Pure semantic search (baseline)."""
        query_embedding = self.get_embedding(query)

        start = time.time()
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT
                    turn_id,
                    user_query,
                    bot_response,
                    1 - (embedding <=> $1::vector) AS similarity
                FROM conversation_turns
                WHERE session_id = $2
                ORDER BY embedding <=> $1::vector
                LIMIT $3
                """,
                query_embedding,
                session_id,
                top_k,
            )
        latency = (time.time() - start) * 1000

        results = []
        for row in rows:
            results.append(
                (
                    row["similarity"],
                    {
                        "turn_id": row["turn_id"],
                        "user_query": row["user_query"],
                        "bot_response": row["bot_response"],
                    },
                )
            )

        return results, latency

    async def hybrid_search(
        self, query: str, session_id: uuid.UUID, top_k: int = 3
    ) -> Tuple[List[Tuple[float, dict]], float, dict]:
        """Hybrid search: Keyword filter + Semantic re-ranking."""
        start_total = time.time()

        # Step 1: Extract keywords
        keywords = self.extract_keywords(query)
        tsquery = " | ".join(keywords) if keywords else ""

        # Step 2: Keyword filtering (fast)
        start_filter = time.time()
        async with self.pool.acquire() as conn:
            candidates = await conn.fetch(
                """
                SELECT
                    turn_id,
                    user_query,
                    bot_response,
                    embedding
                FROM conversation_turns
                WHERE session_id = $1
                  AND (
                    to_tsvector('english', user_query) @@ to_tsquery('english', $2)
                    OR to_tsvector('english', bot_response) @@ to_tsquery('english', $2)
                  )
                ORDER BY turn_number DESC
                LIMIT 20
                """,
                session_id,
                tsquery,
            )
        filter_latency = (time.time() - start_filter) * 1000

        # Step 3: Semantic re-ranking (only on candidates)
        start_rerank = time.time()
        query_embedding = np.array(self.get_embedding(query))

        scored_candidates = []
        for row in candidates:
            turn_embedding = np.array(row["embedding"])
            # Cosine similarity
            similarity = float(np.dot(query_embedding, turn_embedding))

            if similarity > 0.7:  # Relevance threshold
                scored_candidates.append(
                    (
                        similarity,
                        {
                            "turn_id": row["turn_id"],
                            "user_query": row["user_query"],
                            "bot_response": row["bot_response"],
                        },
                    )
                )

        # Sort by similarity and take top_k
        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        results = scored_candidates[:top_k]

        rerank_latency = (time.time() - start_rerank) * 1000
        total_latency = (time.time() - start_total) * 1000

        timing = {
            "filter_ms": filter_latency,
            "rerank_ms": rerank_latency,
            "total_ms": total_latency,
            "candidates": len(candidates),
        }

        return results, total_latency, timing

    async def compare_approaches(self, dataset_size: int = 100):
        """Compare pure semantic vs hybrid search."""
        print(f"\n⏱️  Comparing search approaches (dataset size: {dataset_size})...")

        # Insert test data
        await self.insert_test_data(dataset_size)

        # Results storage
        semantic_latencies = []
        hybrid_latencies = []
        speedups = []

        for query in TEST_QUERIES:
            print(f"\n{'='*60}")
            print(f"Query: {query}")
            print("="*60)

            # Pure semantic search
            semantic_results, semantic_latency = await self.semantic_search(
                query, self.session_id, top_k=3
            )
            semantic_latencies.append(semantic_latency)

            print(f"\n🔵 Semantic Search: {semantic_latency:.2f}ms")
            for similarity, turn in semantic_results[:3]:
                print(f"  [{similarity:.3f}] {turn['user_query'][:50]}...")

            # Hybrid search
            hybrid_results, hybrid_latency, timing = await self.hybrid_search(
                query, self.session_id, top_k=3
            )
            hybrid_latencies.append(hybrid_latency)

            print(f"\n🟢 Hybrid Search: {hybrid_latency:.2f}ms")
            print(f"  Filter: {timing['filter_ms']:.2f}ms ({timing['candidates']} candidates)")
            print(f"  Rerank: {timing['rerank_ms']:.2f}ms")
            for similarity, turn in hybrid_results[:3]:
                print(f"  [{similarity:.3f}] {turn['user_query'][:50]}...")

            # Speedup
            speedup = semantic_latency / hybrid_latency if hybrid_latency > 0 else 1.0
            speedups.append(speedup)
            print(f"\n⚡ Speedup: {speedup:.2f}x")

        # Statistics
        print(f"\n{'='*80}")
        print("=== Performance Comparison ===")
        print("="*80)

        print(f"\n📊 Semantic Search:")
        print(f"  Average: {np.mean(semantic_latencies):.2f}ms")
        print(f"  P50: {np.percentile(semantic_latencies, 50):.2f}ms")
        print(f"  P95: {np.percentile(semantic_latencies, 95):.2f}ms")

        print(f"\n📊 Hybrid Search:")
        print(f"  Average: {np.mean(hybrid_latencies):.2f}ms")
        print(f"  P50: {np.percentile(hybrid_latencies, 50):.2f}ms")
        print(f"  P95: {np.percentile(hybrid_latencies, 95):.2f}ms")

        print(f"\n⚡ Speedup:")
        print(f"  Average: {np.mean(speedups):.2f}x")
        print(f"  Median: {np.median(speedups):.2f}x")

        # Evaluation
        hybrid_p95 = np.percentile(hybrid_latencies, 95)
        target_latency = 300  # ms
        if hybrid_p95 <= target_latency:
            print(f"\n✅ PASS: Hybrid P95 ({hybrid_p95:.2f}ms) <= target ({target_latency}ms)")
        else:
            print(f"\n❌ FAIL: Hybrid P95 ({hybrid_p95:.2f}ms) > target ({target_latency}ms)")

        return {
            "semantic_avg": np.mean(semantic_latencies),
            "hybrid_avg": np.mean(hybrid_latencies),
            "speedup": np.mean(speedups),
            "pass": hybrid_p95 <= target_latency,
        }

    async def cleanup(self):
        """Clean up test data."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM conversations WHERE session_id = $1", self.session_id
            )
        print("✅ Test data cleaned up")


async def main():
    """Run hybrid search POC."""
    print("=" * 80)
    print("=== Hybrid Search POC ===")
    print("=" * 80)

    poc = HybridSearchPOC()
    await poc.setup()

    try:
        result = await poc.compare_approaches(dataset_size=100)

        print("\n" + "=" * 80)
        print("=== Final Assessment ===")
        print("=" * 80)
        print(f"Semantic search avg: {result['semantic_avg']:.2f}ms")
        print(f"Hybrid search avg: {result['hybrid_avg']:.2f}ms")
        print(f"Average speedup: {result['speedup']:.2f}x")

        if result["pass"]:
            print("\n✅ Hybrid search meets performance targets!")
        else:
            print("\n⚠️  Hybrid search needs further optimization.")

        await poc.cleanup()

    finally:
        await poc.teardown()


if __name__ == "__main__":
    asyncio.run(main())
