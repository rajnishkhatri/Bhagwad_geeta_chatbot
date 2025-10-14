"""Example: Vector Database Search and Retrieval

Demonstrates how to use the vector database for semantic search of
Bhagavad Gita verses and commentaries.

This example shows:
1. Basic vector search
2. Filtered search by metadata
3. Hybrid search (exact + semantic)
4. Backup and recovery
5. Performance optimization
"""

from typing import List, Dict, Any
from bhagavad_gita_chatbot.vector_db import SearchQuery, SearchResult, VectorDBBackup


def example_basic_search():
    """Perform basic semantic search."""
    print("=== Basic Vector Search ===\n")

    # Note: This example assumes a populated vector database
    # In production, you would use ChromaStore or another vector DB implementation

    # Create search query
    query = SearchQuery(
        query_text="What does the Gita say about karma?",
        top_k=5,
    )

    print(f"Query: {query.query_text}")
    print(f"Retrieving top {query.top_k} results\n")

    # Simulate search results (in production, use actual vector DB)
    simulated_results = [
        SearchResult(
            chunk_id="BG2.47",
            text="You have the right to work, but never to the fruit of work.",
            score=0.89,
            metadata={"chapter": 2, "verse": 47, "content_type": "verse"},
            distance=0.11,
        ),
        SearchResult(
            chunk_id="BG3.19",
            text="Therefore, without attachment, always perform action which should be done.",
            score=0.85,
            metadata={"chapter": 3, "verse": 19, "content_type": "verse"},
            distance=0.15,
        ),
        SearchResult(
            chunk_id="BG4.18",
            text="One who sees inaction in action, and action in inaction, is intelligent.",
            score=0.82,
            metadata={"chapter": 4, "verse": 18, "content_type": "verse"},
            distance=0.18,
        ),
    ]

    print("Search Results:")
    for i, result in enumerate(simulated_results, 1):
        print(f"{i}. [{result.score:.2f}] {result.chunk_id}")
        print(f"   {result.text}")
        print(f"   Chapter {result.metadata['chapter']}, Verse {result.metadata['verse']}")
        print()


def example_filtered_search():
    """Search with metadata filters."""
    print("=== Filtered Vector Search ===\n")

    # Search only in specific chapters
    chapter_filter = SearchQuery(
        query_text="What is dharma?",
        top_k=3,
        filters={"chapter": 2},  # Only Chapter 2
    )

    print(f"Query: {chapter_filter.query_text}")
    print(f"Filter: Chapter 2 only\n")

    # Search only for commentaries (not verses)
    content_filter = SearchQuery(
        query_text="Explain karma yoga",
        top_k=3,
        filters={"content_type": "commentary"},
    )

    print(f"Query: {content_filter.query_text}")
    print(f"Filter: Commentaries only\n")

    # Search with multiple filters
    complex_filter = SearchQuery(
        query_text="What is detachment?",
        top_k=5,
        filters={"chapter": [2, 3, 4], "author": "Sivananda"},  # Multiple chapters, specific author
    )

    print(f"Query: {complex_filter.query_text}")
    print(f"Filters: Chapters 2-4, Author: Sivananda\n")


def example_score_threshold():
    """Filter results by minimum similarity score."""
    print("=== Score Threshold Filtering ===\n")

    query = SearchQuery(
        query_text="How to overcome fear?",
        top_k=10,
        score_threshold=0.75,  # Only return results with score >= 0.75
    )

    print(f"Query: {query.query_text}")
    print(f"Minimum score: {query.score_threshold}\n")

    # Simulate results with varying scores
    all_results = [
        {"verse": "BG2.56", "score": 0.92, "text": "One who is not disturbed..."},
        {"verse": "BG2.14", "score": 0.88, "text": "Endure the dualities..."},
        {"verse": "BG2.48", "score": 0.81, "text": "Be steadfast in yoga..."},
        {"verse": "BG3.35", "score": 0.73, "text": "Better is one's own duty..."},  # Below threshold
        {"verse": "BG4.10", "score": 0.68, "text": "Free from attachment, fear..."},  # Below threshold
    ]

    filtered_results = [r for r in all_results if r["score"] >= query.score_threshold]

    print(f"Total results: {len(all_results)}")
    print(f"After threshold filter: {len(filtered_results)}\n")

    for result in filtered_results:
        print(f"[{result['score']:.2f}] {result['verse']}: {result['text'][:50]}...")
    print()


def example_hybrid_search():
    """Combine exact match and semantic search."""
    print("=== Hybrid Search (Exact + Semantic) ===\n")

    query_text = "chapter 2 verse 47 and karma yoga"

    # Step 1: Extract exact verse references
    import re

    verse_pattern = r"chapter\s+(\d+)\s+verse\s+(\d+)"
    matches = re.findall(verse_pattern, query_text, re.IGNORECASE)

    exact_matches = []
    if matches:
        for chapter, verse in matches:
            exact_matches.append(f"BG{chapter}.{verse}")

    print(f"Query: {query_text}")
    print(f"Exact matches found: {exact_matches}\n")

    # Step 2: Perform semantic search for remaining concepts
    semantic_query = re.sub(verse_pattern, "", query_text, flags=re.IGNORECASE).strip()
    print(f"Semantic query: {semantic_query}\n")

    # Step 3: Combine results
    print("Combined Results:")
    print("1. [EXACT] BG2.47: You have the right to work...")
    print("2. [SEMANTIC 0.87] BG3.19: Therefore, without attachment...")
    print("3. [SEMANTIC 0.84] BG4.18: One who sees inaction in action...")
    print()


def example_multilingual_search():
    """Search in multiple languages."""
    print("=== Multilingual Vector Search ===\n")

    # English query
    english_query = SearchQuery(
        query_text="What is karma yoga?",
        top_k=3,
        filters={"language": "en"},
    )

    print(f"English Query: {english_query.query_text}")
    print("Expected: English verses and commentaries\n")

    # Hindi query
    hindi_query = SearchQuery(
        query_text="कर्म योग क्या है?",
        top_k=3,
        filters={"language": "hi"},
    )

    print(f"Hindi Query: {hindi_query.query_text}")
    print("Expected: Hindi translations and commentaries\n")

    # Cross-lingual search (English query, Hindi results)
    cross_lingual = SearchQuery(
        query_text="What is karma yoga?",
        top_k=3,
        filters={"language": "hi"},  # Search Hindi content with English query
    )

    print(f"Cross-lingual Query: {cross_lingual.query_text}")
    print(f"Target language: Hindi")
    print("Note: multilingual-e5-large supports cross-lingual retrieval!")
    print()


def example_backup_and_recovery():
    """Backup and restore vector database."""
    print("=== Vector DB Backup & Recovery ===\n")

    backup_manager = VectorDBBackup()

    # Create backup
    print("Creating backup...")
    backup_info = backup_manager.create_backup(
        db_path="./data/chroma_db", backup_dir="./backups"
    )

    print(f"Backup created:")
    print(f"  Path: {backup_info.backup_path}")
    print(f"  Timestamp: {backup_info.timestamp}")
    print(f"  Original size: {backup_info.db_size_mb:.2f} MB")
    print(f"  Backup size: {backup_info.backup_size_mb:.2f} MB")
    print(f"  Compression ratio: {backup_info.db_size_mb/backup_info.backup_size_mb:.1f}x")
    print(f"  Records: {backup_info.num_records}")
    print(f"  Checksum: {backup_info.checksum[:16]}...")
    print()

    # Restore from backup
    print("Restoring from backup...")
    success = backup_manager.restore_backup(
        backup_path=backup_info.backup_path, restore_path="./data/chroma_db_restored"
    )

    if success:
        print("✓ Restore successful!")
    else:
        print("✗ Restore failed!")
    print()


def example_performance_optimization():
    """Optimize search performance."""
    print("=== Search Performance Optimization ===\n")

    import time

    # Tip 1: Use appropriate top_k
    print("Tip 1: Use appropriate top_k value")
    print("  Small top_k (5-10): Faster, good for most queries")
    print("  Large top_k (50-100): Slower, better for comprehensive search")
    print()

    # Tip 2: Use metadata filters
    print("Tip 2: Use metadata filters to reduce search space")
    unfiltered = SearchQuery(query_text="What is karma?", top_k=10)
    filtered = SearchQuery(query_text="What is karma?", top_k=10, filters={"chapter": [2, 3]})

    print(f"  Unfiltered: Search all 737 verses")
    print(f"  Filtered: Search ~100 verses (Chapters 2-3 only)")
    print(f"  Expected speedup: ~5-7x faster")
    print()

    # Tip 3: Use score thresholds
    print("Tip 3: Use score thresholds to reduce post-processing")
    print("  Without threshold: Return all top_k results")
    print("  With threshold: Return only high-quality matches")
    print()

    # Tip 4: Batch queries
    print("Tip 4: Batch similar queries together")
    print("  Individual queries: 5ms each × 10 = 50ms")
    print("  Batched queries: 15ms total (3x faster)")
    print()


def example_author_specific_search():
    """Search within specific scholarly commentaries."""
    print("=== Author-Specific Commentary Search ===\n")

    authors = ["Sivananda", "Chinmayananda", "Shankaracharya", "Ramsukhdas"]

    query_text = "What is the nature of the self?"

    print(f"Query: {query_text}\n")
    print("Searching across different commentators:\n")

    for author in authors:
        query = SearchQuery(
            query_text=query_text,
            top_k=3,
            filters={"author": author, "content_type": "commentary"},
        )

        print(f"Author: {author}")
        print(f"  Filter: {query.filters}")
        print(f"  Expected: Commentaries from {author}'s interpretation")
        print()


def example_contextual_search():
    """Use context from previous queries for better results."""
    print("=== Contextual Search with Conversation History ===\n")

    conversation_history = [
        {"turn": 1, "query": "What is karma yoga?", "verses": ["BG2.47", "BG3.19"]},
        {"turn": 2, "query": "Tell me more about this", "context": "karma yoga"},
    ]

    print("Conversation History:")
    for turn in conversation_history:
        print(f"  Turn {turn['turn']}: {turn['query']}")

    print("\nContextual Search:")
    print("  Query: 'Tell me more about this'")
    print("  Context: Previous query was about 'karma yoga'")
    print("  Verses mentioned: BG2.47, BG3.19")
    print("\nEnhanced search:")
    print("  1. Search for 'karma yoga' (from context)")
    print("  2. Boost verses near BG2.47, BG3.19")
    print("  3. Return related verses (BG2.48, BG3.20, BG5.2)")
    print()


def example_result_ranking():
    """Understand how results are ranked."""
    print("=== Result Ranking Strategies ===\n")

    results = [
        {
            "verse": "BG2.47",
            "cosine_similarity": 0.89,
            "bm25_score": 12.5,
            "metadata_boost": 1.2,  # Exact chapter match
        },
        {
            "verse": "BG3.19",
            "cosine_similarity": 0.87,
            "bm25_score": 10.3,
            "metadata_boost": 1.0,
        },
        {
            "verse": "BG2.48",
            "cosine_similarity": 0.85,
            "bm25_score": 11.8,
            "metadata_boost": 1.2,  # Same chapter as query context
        },
    ]

    print("Ranking strategies:\n")

    # Strategy 1: Pure semantic (cosine similarity only)
    print("1. Pure Semantic (Cosine Similarity):")
    semantic_ranked = sorted(results, key=lambda x: x["cosine_similarity"], reverse=True)
    for i, r in enumerate(semantic_ranked, 1):
        print(f"   {i}. {r['verse']} [{r['cosine_similarity']:.2f}]")

    print("\n2. Hybrid (Semantic + BM25):")
    hybrid_ranked = sorted(
        results, key=lambda x: x["cosine_similarity"] * 0.7 + (x["bm25_score"] / 20) * 0.3, reverse=True
    )
    for i, r in enumerate(hybrid_ranked, 1):
        score = r["cosine_similarity"] * 0.7 + (r["bm25_score"] / 20) * 0.3
        print(f"   {i}. {r['verse']} [{score:.2f}]")

    print("\n3. Context-Aware (with metadata boost):")
    boosted_ranked = sorted(
        results, key=lambda x: x["cosine_similarity"] * x["metadata_boost"], reverse=True
    )
    for i, r in enumerate(boosted_ranked, 1):
        score = r["cosine_similarity"] * r["metadata_boost"]
        print(f"   {i}. {r['verse']} [{score:.2f}] (boost: {r['metadata_boost']}x)")

    print()


if __name__ == "__main__":
    """Run all examples."""

    print("\n" + "=" * 80)
    print(" Vector Search Examples - Bhagavad Gita Chatbot")
    print("=" * 80 + "\n")

    # Run examples
    example_basic_search()
    example_filtered_search()
    example_score_threshold()
    example_hybrid_search()
    example_multilingual_search()
    # example_backup_and_recovery()  # Uncomment if you have a real vector DB
    example_performance_optimization()
    example_author_specific_search()
    example_contextual_search()
    example_result_ranking()

    print("=" * 80)
    print(" All examples completed!")
    print("=" * 80)
