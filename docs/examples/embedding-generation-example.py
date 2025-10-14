"""Example: Embedding Generation with SentenceTransformerEmbedder

Demonstrates how to generate context-aware embeddings for Bhagavad Gita content
using the multilingual-e5-large model.

This example shows:
1. Basic embedding generation
2. Batch processing
3. Context-aware templates for different content types
4. Caching for performance
5. Multilingual embedding generation
"""

from typing import List
from bhagavad_gita_chatbot.embeddings import (
    SentenceTransformerEmbedder,
    EmbeddingChunk,
    EmbeddingResult,
)


def example_basic_embedding():
    """Generate embeddings for simple text."""
    print("=== Basic Embedding Generation ===\n")

    embedder = SentenceTransformerEmbedder()

    texts = [
        "What is karma yoga?",
        "The Bhagavad Gita teaches selfless action",
        "Perform your duty without attachment to results",
    ]

    for text in texts:
        embedding = embedder.embed(text)
        print(f"Text: {text}")
        print(f"Embedding dimension: {len(embedding)}")
        print(f"First 5 values: {embedding[:5]}")
        print()


def example_batch_processing():
    """Process multiple texts efficiently in batches."""
    print("=== Batch Embedding Generation ===\n")

    embedder = SentenceTransformerEmbedder()

    # Simulate verse texts
    verse_texts = [
        "You have the right to work, but never to the fruit of work.",
        "One who sees inaction in action, and action in inaction, is intelligent.",
        "The self-controlled soul, who moves amongst sense objects, attains peace.",
        "Content with whatever comes, free from pairs of opposites, is ever happy.",
        "Abandon all varieties of dharma and surrender unto Me alone.",
    ]

    print(f"Processing {len(verse_texts)} verse texts...")

    # Generate embeddings in batch
    embeddings = embedder.embed_batch(verse_texts)

    print(f"Generated {len(embeddings)} embeddings")
    print(f"Embedding dimension: {len(embeddings[0])}")
    print(f"\nExample verse: {verse_texts[0]}")
    print(f"Embedding (first 10 values): {embeddings[0][:10]}")
    print()


def example_content_types():
    """Generate embeddings with context-aware templates."""
    print("=== Context-Aware Embedding Generation ===\n")

    embedder = SentenceTransformerEmbedder()

    # Different content types benefit from different templates
    content_examples = {
        "verse": {
            "text": "You have the right to work, but never to the fruit of work.",
            "metadata": {"verse_id": "BG2.47", "chapter": 2, "verse": 47},
        },
        "commentary": {
            "text": "This verse teaches the principle of Karma Yoga - performing actions without attachment to results.",
            "metadata": {"author": "Sivananda", "verse_id": "BG2.47"},
        },
        "qa": {
            "text": "Q: What is karma yoga? A: Karma yoga is the path of selfless action without attachment to outcomes.",
            "metadata": {"language": "en", "category": "thematic"},
        },
    }

    for content_type, data in content_examples.items():
        # Create embedding chunk with context
        chunk = EmbeddingChunk(
            chunk_id=f"{content_type}_001",
            text=data["text"],
            metadata=data["metadata"],
            content_type=content_type,
        )

        # Generate embedding
        embedding = embedder.embed(chunk.text)

        print(f"Content Type: {content_type}")
        print(f"  Text: {chunk.text[:80]}...")
        print(f"  Metadata: {chunk.metadata}")
        print(f"  Embedding dim: {len(embedding)}")
        print()


def example_multilingual_embeddings():
    """Generate embeddings for multilingual content."""
    print("=== Multilingual Embedding Generation ===\n")

    embedder = SentenceTransformerEmbedder()

    # Same concept in different languages
    multilingual_texts = {
        "English": "Perform your duty without attachment to results",
        "Hindi": "फल की इच्छा के बिना अपने कर्तव्य का पालन करें",
        "Sanskrit (transliterated)": "Karmanyevadhikaraste ma phaleshu kadachana",
    }

    embeddings = []
    for language, text in multilingual_texts.items():
        embedding = embedder.embed(text)
        embeddings.append(embedding)
        print(f"{language}:")
        print(f"  Text: {text}")
        print(f"  Embedding dim: {len(embedding)}")

    # Calculate similarity between English and Hindi
    from numpy import dot
    from numpy.linalg import norm

    def cosine_similarity(a, b):
        return dot(a, b) / (norm(a) * norm(b))

    en_hi_similarity = cosine_similarity(embeddings[0], embeddings[1])
    print(f"\nSimilarity (English ↔ Hindi): {en_hi_similarity:.4f}")
    print("High similarity indicates good multilingual support!")
    print()


def example_caching():
    """Demonstrate caching for improved performance."""
    print("=== Embedding Caching ===\n")

    import time

    # Enable caching (default)
    embedder_cached = SentenceTransformerEmbedder()

    text = "What is karma yoga?"

    # First generation (cache miss)
    start = time.time()
    embedding1 = embedder_cached.embed(text)
    time1 = time.time() - start

    # Second generation (cache hit)
    start = time.time()
    embedding2 = embedder_cached.embed(text)
    time2 = time.time() - start

    print(f"Text: {text}")
    print(f"First generation (cache miss): {time1*1000:.2f}ms")
    print(f"Second generation (cache hit): {time2*1000:.2f}ms")
    print(f"Speedup: {time1/time2:.1f}x faster")
    print(f"Embeddings identical: {embedding1 == embedding2}")
    print()


def example_similarity_search():
    """Use embeddings for similarity search."""
    print("=== Similarity Search with Embeddings ===\n")

    embedder = SentenceTransformerEmbedder()

    # Query
    query = "How do I deal with stress?"
    query_embedding = embedder.embed(query)

    # Candidate verses
    verses = [
        "One who is not disturbed by the incessant flow of desires is peaceful.",
        "The self-controlled soul attains perfect peace.",
        "Abandon all varieties of dharma and surrender unto Me alone.",
        "You have the right to work, but never to the fruit of work.",
    ]

    verse_embeddings = embedder.embed_batch(verses)

    # Calculate similarities
    from numpy import dot
    from numpy.linalg import norm

    def cosine_similarity(a, b):
        return dot(a, b) / (norm(a) * norm(b))

    similarities = [
        (verse, cosine_similarity(query_embedding, verse_emb))
        for verse, verse_emb in zip(verses, verse_embeddings)
    ]

    # Sort by similarity
    similarities.sort(key=lambda x: x[1], reverse=True)

    print(f"Query: {query}\n")
    print("Most relevant verses:")
    for i, (verse, score) in enumerate(similarities, 1):
        print(f"{i}. [{score:.4f}] {verse}")
    print()


def example_chunk_optimization():
    """Demonstrate optimal chunk sizes for embeddings."""
    print("=== Chunk Size Optimization ===\n")

    embedder = SentenceTransformerEmbedder()

    # Long text (simulate verse + commentary)
    long_text = """
    You have the right to work, but never to the fruit of work.
    You should never engage in action for the sake of reward, nor should you long for inaction.

    Commentary by Swami Sivananda:
    This is one of the most important verses in the Bhagavad Gita. It teaches the
    principle of Karma Yoga - selfless action without attachment to results.
    The verse emphasizes that we should focus on performing our duties to the best
    of our ability, without being attached to success or failure.
    """

    # Different chunking strategies
    chunk_sizes = {
        "Full text": long_text,
        "First sentence": long_text.split(".")[0],
        "Verse only": long_text.split("\n\n")[0],
    }

    for strategy, text in chunk_sizes.items():
        embedding = embedder.embed(text.strip())
        print(f"Strategy: {strategy}")
        print(f"  Text length: {len(text.strip())} chars")
        print(f"  Embedding dim: {len(embedding)}")
        print(f"  First 5 values: {embedding[:5]}")
        print()


def example_performance_benchmark():
    """Benchmark embedding generation performance."""
    print("=== Performance Benchmark ===\n")

    import time

    embedder = SentenceTransformerEmbedder()

    # Generate test texts
    test_texts = [
        f"This is test verse number {i} about karma yoga and dharma."
        for i in range(100)
    ]

    # Benchmark batch processing
    start = time.time()
    embeddings = embedder.embed_batch(test_texts)
    batch_time = time.time() - start

    # Benchmark individual processing
    start = time.time()
    for text in test_texts[:10]:  # Only test 10 to save time
        embedding = embedder.embed(text)
    individual_time = (time.time() - start) * 10  # Estimate for 100

    print(f"Generated embeddings for {len(test_texts)} texts")
    print(f"Batch processing: {batch_time:.2f}s ({batch_time/len(test_texts)*1000:.2f}ms per text)")
    print(f"Individual processing (estimated): {individual_time:.2f}s ({individual_time/len(test_texts)*1000:.2f}ms per text)")
    print(f"Batch speedup: {individual_time/batch_time:.1f}x faster")
    print()


def example_device_selection():
    """Use different compute devices (CPU, GPU, MPS)."""
    print("=== Device Selection ===\n")

    import torch

    # Check available devices
    devices = ["cpu"]
    if torch.cuda.is_available():
        devices.append("cuda")
    if torch.backends.mps.is_available():
        devices.append("mps")

    print(f"Available devices: {', '.join(devices)}\n")

    text = "What is karma yoga?"

    for device in devices:
        try:
            embedder = SentenceTransformerEmbedder(device=device)
            import time

            start = time.time()
            embedding = embedder.embed(text)
            elapsed = time.time() - start

            print(f"Device: {device}")
            print(f"  Time: {elapsed*1000:.2f}ms")
            print(f"  Embedding dim: {len(embedding)}")
            print()
        except Exception as e:
            print(f"Device: {device}")
            print(f"  Error: {e}")
            print()


if __name__ == "__main__":
    """Run all examples."""

    print("\n" + "=" * 80)
    print(" Embedding Generation Examples - Bhagavad Gita Chatbot")
    print("=" * 80 + "\n")

    # Run examples
    example_basic_embedding()
    example_batch_processing()
    example_content_types()
    example_multilingual_embeddings()
    example_caching()
    example_similarity_search()
    example_chunk_optimization()
    example_performance_benchmark()
    example_device_selection()

    print("=" * 80)
    print(" All examples completed!")
    print("=" * 80)
