"""Vector search POC: Test semantic search with pgvector."""

import asyncio
import time
import uuid

import asyncpg
import numpy as np
from sentence_transformers import SentenceTransformer

# POC Configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "database": "pocdb",
    "user": "pocuser",
    "password": "pocpassword",
}

# Test queries for semantic search
TEST_QUERIES = [
    "What is dharma?",
    "How to control the mind?",
    "What happens after death?",
    "Why do we suffer?",
    "What is the nature of the soul?",
]

# Sample conversation turns for testing
SAMPLE_TURNS = [
    ("What is dharma according to Bhagavad Gita?", "Dharma refers to righteous duty..."),
    ("How can I control my mind?", "Lord Krishna teaches mind control through practice..."),
    ("What does Gita say about the soul?", "The soul is eternal and indestructible..."),
    ("Why do we experience suffering?", "Suffering arises from attachment and desires..."),
    ("What is karma yoga?", "Karma yoga is the path of selfless action..."),
    ("How to achieve liberation?", "Liberation comes through devotion, knowledge, and action..."),
    ("What is the role of meditation?", "Meditation helps in achieving mental clarity..."),
    ("How to deal with grief?", "Krishna consoles Arjuna about impermanence..."),
    ("What is the meaning of life?", "Life's purpose is self-realization and serving dharma..."),
    ("How to practice detachment?", "Detachment means performing duty without attachment to results..."),
]


class VectorSearchPOC:
    """POC for testing semantic search performance with pgvector."""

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

    def get_embedding(self, text: str) -> list[float]:
        """Generate embedding for text with defensive validation.

        Args:
            text: Input text to embed

        Returns:
            384-dimensional embedding as list of floats

        Raises:
            TypeError: If text is None or not a string
            ValueError: If text is empty
        """
        # Step 1: Type checking
        if text is None or not isinstance(text, str):
            raise TypeError("text must be a string")

        # Step 2: Value validation
        if not text.strip():
            raise ValueError("text cannot be empty")

        # Step 3: Main logic
        embedding = self.model.encode(text, normalize_embeddings=True)

        # Step 4: Return
        return embedding.tolist()

    async def insert_test_data(self, count: int = 10):
        """Insert test conversation turns with defensive validation.

        Args:
            count: Number of turns to insert (default 10)

        Raises:
            TypeError: If count is not an integer
            ValueError: If count is not positive
            RuntimeError: If pool is not initialized
        """
        # Step 1: Type checking
        if not isinstance(count, int):
            raise TypeError("count must be an integer")

        # Step 2: Value validation
        if count <= 0:
            raise ValueError("count must be positive")

        # Step 3: State validation
        if self.pool is None:
            raise RuntimeError("Database pool not initialized")

        # Step 4: Main logic
        print(f"\n📝 Inserting {count} test conversation turns...")

        # Create conversation
        async with self.pool.acquire() as conn:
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
                # Convert list to PostgreSQL array string format
                embedding_str = '[' + ','.join(str(v) for v in embedding) + ']'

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
                    embedding_str,
                )

        print(f"✅ Inserted {count} conversation turns")

    async def semantic_search(
        self, query: str, session_id: uuid.UUID, top_k: int = 3
    ) -> list[tuple[float, dict]]:
        """Perform semantic search using vector similarity with defensive validation.

        Args:
            query: Search query text
            session_id: UUID of conversation session
            top_k: Number of results to return (default 3)

        Returns:
            List of (similarity_score, turn_data) tuples

        Raises:
            TypeError: If arguments have wrong types
            ValueError: If query is empty or top_k is invalid
            RuntimeError: If pool is not initialized
        """
        # Step 1: Type checking
        if not isinstance(query, str):
            raise TypeError("query must be a string")

        if not isinstance(top_k, int):
            raise TypeError("top_k must be an integer")

        # Step 2: Value validation
        if not query.strip():
            raise ValueError("query cannot be empty")

        if top_k < 1:
            raise ValueError("top_k must be positive")

        # Step 3: State validation
        if self.pool is None:
            raise RuntimeError("Database pool not initialized")

        # Step 4: Main logic
        # Generate query embedding
        query_embedding = self.get_embedding(query)
        # Convert list to PostgreSQL array string format
        query_embedding_str = '[' + ','.join(str(v) for v in query_embedding) + ']'

        # Search with cosine similarity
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
                query_embedding_str,
                session_id,
                top_k,
            )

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

        return results

    async def benchmark_search(self, dataset_size: int, num_queries: int = 5):
        """Benchmark semantic search performance with defensive validation.

        Args:
            dataset_size: Number of turns to insert for benchmarking
            num_queries: Number of test queries to run (default 5)

        Returns:
            Dict with performance statistics

        Raises:
            TypeError: If arguments have wrong types
            ValueError: If dataset_size or num_queries are invalid
        """
        # Step 1: Type checking
        if not isinstance(dataset_size, int):
            raise TypeError("dataset_size must be an integer")

        if not isinstance(num_queries, int):
            raise TypeError("num_queries must be an integer")

        # Step 2: Value validation
        if dataset_size < 1:
            raise ValueError("dataset_size must be positive")

        if num_queries < 1:
            raise ValueError("num_queries must be positive")

        # Step 3: Main logic
        print(f"\n⏱️  Benchmarking semantic search (dataset size: {dataset_size})...")

        # Insert test data
        await self.insert_test_data(dataset_size)

        # Run searches
        latencies = []
        for query in TEST_QUERIES[:num_queries]:
            start = time.time()
            results = await self.semantic_search(query, self.session_id, top_k=3)
            latency_ms = (time.time() - start) * 1000
            latencies.append(latency_ms)

            print(f"\nQuery: {query}")
            print(f"Latency: {latency_ms:.2f}ms")
            print("Top 3 results:")
            for similarity, turn in results:
                print(f"  - [{similarity:.3f}] {turn['user_query'][:60]}...")

        # Calculate statistics
        avg_latency = np.mean(latencies)
        p50_latency = np.percentile(latencies, 50)
        p95_latency = np.percentile(latencies, 95)
        p99_latency = np.percentile(latencies, 99)

        print(f"\n📊 Performance Statistics (n={num_queries}):")
        print(f"  Average latency: {avg_latency:.2f}ms")
        print(f"  P50 latency: {p50_latency:.2f}ms")
        print(f"  P95 latency: {p95_latency:.2f}ms")
        print(f"  P99 latency: {p99_latency:.2f}ms")

        # Evaluation
        target_latency = 100  # ms
        if p95_latency <= target_latency:
            print(f"\n✅ PASS: P95 latency ({p95_latency:.2f}ms) <= target ({target_latency}ms)")
        else:
            print(
                f"\n❌ FAIL: P95 latency ({p95_latency:.2f}ms) > target ({target_latency}ms)"
            )

        return {
            "dataset_size": dataset_size,
            "num_queries": num_queries,
            "avg_latency": avg_latency,
            "p50_latency": p50_latency,
            "p95_latency": p95_latency,
            "p99_latency": p99_latency,
            "pass": p95_latency <= target_latency,
        }

    async def cleanup(self):
        """Clean up test data with defensive validation.

        Raises:
            RuntimeError: If pool is not initialized
        """
        # Step 1: State validation
        if self.pool is None:
            raise RuntimeError("Database pool not initialized")

        # Step 2: Main logic
        async with self.pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM conversations WHERE session_id = $1", self.session_id
            )
        print("✅ Test data cleaned up")


async def main():
    """Run vector search POC."""
    print("=" * 80)
    print("=== Vector Search POC ===")
    print("=" * 80)

    poc = VectorSearchPOC()
    await poc.setup()

    results = {}

    try:
        # Test with different dataset sizes
        for size in [10, 100, 1000]:
            print(f"\n{'=' * 80}")
            print(f"Testing with {size} conversation turns")
            print("=" * 80)

            result = await poc.benchmark_search(dataset_size=size, num_queries=5)
            results[size] = result

            await poc.cleanup()

    finally:
        await poc.teardown()

    # Final summary
    print("\n" + "=" * 80)
    print("=== Final Summary ===")
    print("=" * 80)
    for size, result in results.items():
        status = "✅ PASS" if result["pass"] else "❌ FAIL"
        print(
            f"{size:4d} rows: P95={result['p95_latency']:6.2f}ms, "
            f"P99={result['p99_latency']:6.2f}ms {status}"
        )

    # Overall assessment
    all_pass = all(r["pass"] for r in results.values())
    if all_pass:
        print("\n✅ OVERALL: All benchmarks passed. Vector search is performant.")
    else:
        print(
            "\n⚠️  OVERALL: Some benchmarks failed. Consider hybrid search optimization."
        )


if __name__ == "__main__":
    asyncio.run(main())
