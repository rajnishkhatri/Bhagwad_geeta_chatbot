"""Example: Query Classification with QueryClassifier

Demonstrates how to use the QueryClassifier agent to categorize
user queries into verse_lookup, thematic, or philosophical types.

This example shows:
1. Basic classification usage
2. Confidence-based routing
3. LLM fallback for ambiguous queries
4. Batch classification
"""

from bhagavad_gita_chatbot.agents import QueryClassifier, QueryClassification


def example_basic_classification():
    """Basic query classification examples."""
    print("=== Basic Query Classification ===\n")

    # Initialize classifier with default settings
    classifier = QueryClassifier(confidence_threshold=0.7)

    # Test different query types
    queries = [
        "Show me chapter 2 verse 47",
        "What is karma yoga?",
        "How do I deal with anxiety?",
        "BG 3.19",
        "Explain the concept of dharma",
        "What should I do when facing difficult decisions?",
    ]

    for query in queries:
        result = classifier.classify(query)
        print(f"Query: {query}")
        print(f"  Type: {result.query_type}")
        print(f"  Confidence: {result.confidence:.2f}")
        print(f"  Reasoning: {result.reasoning}")
        if result.patterns_matched:
            print(f"  Patterns: {', '.join(result.patterns_matched)}")
        print()


def example_confidence_based_routing():
    """Route queries based on classification confidence."""
    print("=== Confidence-Based Routing ===\n")

    classifier = QueryClassifier(confidence_threshold=0.7)

    query = "Tell me about karma"

    # Classify with regex only (no LLM fallback)
    regex_result = classifier.classify_regex(query)
    print(f"Query: {query}")
    print(f"Regex classification: {regex_result.query_type} (confidence: {regex_result.confidence:.2f})")

    # Check if we need LLM fallback
    if regex_result.confidence < 0.7:
        print("Confidence below threshold, using LLM fallback...")
        llm_result = classifier.classify_llm(query)
        print(f"LLM classification: {llm_result.query_type} (confidence: {llm_result.confidence:.2f})")
        print(f"LLM reasoning: {llm_result.reasoning}")
    else:
        print("Confidence sufficient, using regex result")
    print()


def example_llm_fallback():
    """Demonstrate LLM fallback for ambiguous queries."""
    print("=== LLM Fallback for Ambiguous Queries ===\n")

    classifier = QueryClassifier()

    # Queries that might need LLM interpretation
    ambiguous_queries = [
        "I'm struggling with my responsibilities",
        "Tell me about doing my duty without attachment",
        "What does the Gita say about fear?",
    ]

    for query in ambiguous_queries:
        result = classifier.classify(query, use_llm_fallback=True)
        print(f"Query: {query}")
        print(f"  Type: {result.query_type}")
        print(f"  Confidence: {result.confidence:.2f}")
        print(f"  Reasoning: {result.reasoning}")
        print(f"  Used LLM: {len(result.patterns_matched) == 0}")
        print()


def example_batch_classification():
    """Classify multiple queries efficiently."""
    print("=== Batch Classification ===\n")

    classifier = QueryClassifier()

    queries = [
        "Chapter 2 verse 47",
        "What is karma?",
        "How do I overcome fear?",
        "BG 18.66",
        "Explain dharma",
    ]

    results = []
    for query in queries:
        result = classifier.classify(query)
        results.append((query, result))

    # Display results table
    print(f"{'Query':<40} {'Type':<15} {'Confidence':<12} {'Method'}")
    print("-" * 80)
    for query, result in results:
        method = "Regex" if result.patterns_matched else "LLM"
        print(
            f"{query:<40} {result.query_type:<15} {result.confidence:<12.2f} {method}"
        )
    print()


def example_custom_confidence_threshold():
    """Use custom confidence threshold for different use cases."""
    print("=== Custom Confidence Threshold ===\n")

    query = "What does the Gita teach about karma?"

    # Conservative (requires high confidence)
    conservative = QueryClassifier(confidence_threshold=0.9)
    result_conservative = conservative.classify(query)

    # Balanced (default)
    balanced = QueryClassifier(confidence_threshold=0.7)
    result_balanced = balanced.classify(query)

    # Permissive (accepts lower confidence)
    permissive = QueryClassifier(confidence_threshold=0.5)
    result_permissive = permissive.classify(query)

    print(f"Query: {query}")
    print(f"\nConservative (threshold=0.9):")
    print(f"  Type: {result_conservative.query_type}, Confidence: {result_conservative.confidence:.2f}")

    print(f"\nBalanced (threshold=0.7):")
    print(f"  Type: {result_balanced.query_type}, Confidence: {result_balanced.confidence:.2f}")

    print(f"\nPermissive (threshold=0.5):")
    print(f"  Type: {result_permissive.query_type}, Confidence: {result_permissive.confidence:.2f}")
    print()


def example_classification_reasoning():
    """Examine detailed classification reasoning."""
    print("=== Classification Reasoning ===\n")

    classifier = QueryClassifier()

    queries = [
        ("Show me BG 2.47", "verse_lookup"),
        ("What is karma yoga?", "thematic"),
        ("How do I deal with stress?", "philosophical"),
    ]

    for query, expected_type in queries:
        result = classifier.classify(query)
        print(f"Query: {query}")
        print(f"  Expected: {expected_type}")
        print(f"  Classified: {result.query_type}")
        print(f"  Confidence: {result.confidence:.2f}")
        print(f"  Reasoning: {result.reasoning}")
        if result.patterns_matched:
            print(f"  Matched patterns: {', '.join(result.patterns_matched)}")
        print(f"  ✓ Correct" if result.query_type == expected_type else "  ✗ Incorrect")
        print()


def example_multilingual_queries():
    """Classify queries in different languages."""
    print("=== Multilingual Query Classification ===\n")

    classifier = QueryClassifier()

    # Hindi queries (transliterated)
    queries = [
        ("adhyay 2 shlok 47 dikhao", "verse_lookup (Hindi)"),
        ("karma yoga kya hai?", "thematic (Hindi)"),
        ("What is dharma?", "thematic (English)"),
        ("Chapter 3 verse 19", "verse_lookup (English)"),
    ]

    for query, description in queries:
        result = classifier.classify(query)
        print(f"{description}")
        print(f"  Query: {query}")
        print(f"  Type: {result.query_type}")
        print(f"  Confidence: {result.confidence:.2f}")
        print()


def example_error_handling():
    """Handle edge cases and errors gracefully."""
    print("=== Error Handling ===\n")

    classifier = QueryClassifier()

    edge_cases = [
        "",  # Empty query
        "   ",  # Whitespace only
        "a" * 1000,  # Very long query
        "???",  # Non-alphanumeric
    ]

    for query in edge_cases:
        try:
            result = classifier.classify(query)
            print(f"Query: {repr(query[:50])}")
            print(f"  Type: {result.query_type}")
            print(f"  Confidence: {result.confidence:.2f}")
            print(f"  ✓ Handled successfully")
        except Exception as e:
            print(f"Query: {repr(query[:50])}")
            print(f"  ✗ Error: {type(e).__name__}: {e}")
        print()


if __name__ == "__main__":
    """Run all examples."""

    print("\n" + "=" * 80)
    print(" Query Classification Examples - Bhagavad Gita Chatbot")
    print("=" * 80 + "\n")

    # Run examples
    example_basic_classification()
    example_confidence_based_routing()
    # example_llm_fallback()  # Uncomment if you have API keys configured
    example_batch_classification()
    example_custom_confidence_threshold()
    example_classification_reasoning()
    example_multilingual_queries()
    example_error_handling()

    print("=" * 80)
    print(" All examples completed!")
    print("=" * 80)
