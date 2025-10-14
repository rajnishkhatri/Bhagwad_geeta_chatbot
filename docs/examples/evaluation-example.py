"""Example: Evaluation Pipeline with LangSmith

Demonstrates how to use the evaluation module for testing and validating
the Bhagavad Gita chatbot with LangSmith integration.

This example shows:
1. Loading Q&A datasets
2. Creating stratified test splits
3. Ground truth validation
4. LangSmith dataset management
5. Running evaluations with metrics
"""

from typing import List, Dict
from bhagavad_gita_chatbot.evaluation import (
    QAParser,
    QAPair,
    QADataset,
    StratifiedSplitter,
    GroundTruthValidator,
    DatasetManager,
)


def example_load_qa_dataset():
    """Load and explore Q&A dataset."""
    print("=== Loading Q&A Dataset ===\n")

    parser = QAParser()

    # Load English Q&A pairs (simulated path)
    # In production: parser.parse("Gita/Bhagavad-Gita-QA/english_qa.json")

    # Simulate dataset
    sample_pairs = [
        QAPair(
            question="What does the Bhagavad Gita say about karma?",
            answer="The Bhagavad Gita teaches that one should perform their duty without attachment to results.",
            verse_ids=["BG2.47", "BG3.19"],
            language="en",
            category="thematic",
            difficulty="medium",
        ),
        QAPair(
            question="How do I deal with anxiety?",
            answer="The Gita advises to remain steadfast and undisturbed by dualities of pleasure and pain.",
            verse_ids=["BG2.14", "BG2.56"],
            language="en",
            category="philosophical",
            difficulty="medium",
        ),
        QAPair(
            question="Show me chapter 2 verse 47",
            answer="You have the right to work, but never to the fruit of work.",
            verse_ids=["BG2.47"],
            language="en",
            category="verse_lookup",
            difficulty="easy",
        ),
    ]

    dataset = QADataset(
        pairs=sample_pairs, language="en", source="bhagavad_gita_qa", metadata={"version": "1.0"}
    )

    print(f"Loaded dataset: {dataset.source}")
    print(f"Language: {dataset.language}")
    print(f"Total Q&A pairs: {len(dataset.pairs)}\n")

    # Analyze dataset
    categories = {}
    difficulties = {}

    for pair in dataset.pairs:
        categories[pair.category] = categories.get(pair.category, 0) + 1
        difficulties[pair.difficulty] = difficulties.get(pair.difficulty, 0) + 1

    print("Category distribution:")
    for category, count in categories.items():
        print(f"  {category}: {count}")

    print("\nDifficulty distribution:")
    for difficulty, count in difficulties.items():
        print(f"  {difficulty}: {count}")
    print()


def example_stratified_split():
    """Create stratified train/test splits."""
    print("=== Stratified Train/Test Split ===\n")

    # Create sample dataset
    pairs = [
        QAPair(
            question=f"Question {i}",
            answer=f"Answer {i}",
            verse_ids=["BG2.47"],
            language="en",
            category=["verse_lookup", "thematic", "philosophical"][i % 3],
            difficulty=["easy", "medium", "hard"][i % 3],
        )
        for i in range(30)
    ]

    dataset = QADataset(pairs=pairs, language="en", source="test")

    # Create stratified split
    splitter = StratifiedSplitter()
    train_dataset, test_dataset = splitter.split(dataset, test_size=0.2, stratify_by="category")

    print(f"Original dataset: {len(dataset.pairs)} pairs")
    print(f"Train set: {len(train_dataset.pairs)} pairs (80%)")
    print(f"Test set: {len(test_dataset.pairs)} pairs (20%)\n")

    # Verify stratification
    def count_categories(ds):
        counts = {}
        for pair in ds.pairs:
            counts[pair.category] = counts.get(pair.category, 0) + 1
        return counts

    train_cats = count_categories(train_dataset)
    test_cats = count_categories(test_dataset)

    print("Category distribution verification:")
    print(f"{'Category':<20} {'Train':>10} {'Test':>10} {'Test %':>10}")
    print("-" * 55)
    for category in set(train_cats.keys()) | set(test_cats.keys()):
        train_count = train_cats.get(category, 0)
        test_count = test_cats.get(category, 0)
        total = train_count + test_count
        test_pct = (test_count / total * 100) if total > 0 else 0
        print(f"{category:<20} {train_count:>10} {test_count:>10} {test_pct:>9.1f}%")
    print()


def example_ground_truth_validation():
    """Validate chatbot responses against ground truth."""
    print("=== Ground Truth Validation ===\n")

    validator = GroundTruthValidator()

    # Test case 1: Perfect match
    print("Test 1: Perfect Match")
    ground_truth = "The Bhagavad Gita teaches selfless action without attachment to results."
    response = "The Bhagavad Gita teaches selfless action without attachment to results."
    verse_ids = ["BG2.47", "BG3.19"]

    result = validator.validate(response, ground_truth, verse_ids)

    print(f"Ground Truth: {ground_truth}")
    print(f"Response: {response}")
    print(f"Accuracy: {result['accuracy']:.2f}")
    print(f"Faithfulness: {result['faithfulness']:.2f}")
    print(f"Citation Score: {result['citation_score']:.2f}")
    print()

    # Test case 2: Partial match
    print("Test 2: Partial Match")
    response_partial = "The Gita teaches about karma yoga and selfless action."

    result2 = validator.validate(response_partial, ground_truth, verse_ids)

    print(f"Ground Truth: {ground_truth}")
    print(f"Response: {response_partial}")
    print(f"Accuracy: {result2['accuracy']:.2f}")
    print(f"Faithfulness: {result2['faithfulness']:.2f}")
    print()

    # Test case 3: Hallucination detected
    print("Test 3: Hallucination Detection")
    response_hallucination = "The Gita says you should always seek material wealth and success."

    result3 = validator.validate(response_hallucination, ground_truth, verse_ids)

    print(f"Ground Truth: {ground_truth}")
    print(f"Response: {response_hallucination}")
    print(f"Accuracy: {result3['accuracy']:.2f}")
    print(f"Faithfulness: {result3['faithfulness']:.2f}")
    if result3.get("hallucinations"):
        print(f"⚠️ Hallucinations detected: {result3['hallucinations']}")
    print()


def example_langsmith_dataset_creation():
    """Create and manage LangSmith datasets."""
    print("=== LangSmith Dataset Creation ===\n")

    manager = DatasetManager()

    # Create dataset
    dataset_name = "verse-lookup-test"
    dataset_id = manager.create_dataset(
        dataset_name=dataset_name, description="Test cases for verse lookup queries"
    )

    print(f"Created dataset: {dataset_name}")
    print(f"Dataset ID: {dataset_id}\n")

    # Add test cases
    from bhagavad_gita_chatbot.evaluation.test_cases import TaskTestCase

    test_cases = [
        TaskTestCase(
            task_id="verse_lookup_001",
            test_name="test_exact_verse_reference",
            inputs={"query": "Show me chapter 2 verse 47"},
            expected_output={"verse_id": "BG2.47", "query_type": "verse_lookup"},
        ),
        TaskTestCase(
            task_id="verse_lookup_002",
            test_name="test_bg_notation",
            inputs={"query": "What does BG 3.19 say?"},
            expected_output={"verse_id": "BG3.19", "query_type": "verse_lookup"},
        ),
    ]

    print(f"Adding {len(test_cases)} test cases...")
    for test_case in test_cases:
        manager.add_example(dataset_name, test_case)
        print(f"  ✓ Added: {test_case.test_name}")

    print("\nDataset created successfully!")
    print(f"View at: https://smith.langchain.com → {dataset_name}")
    print()


def example_list_datasets():
    """List all available LangSmith datasets."""
    print("=== Listing LangSmith Datasets ===\n")

    manager = DatasetManager()

    datasets = manager.list_datasets()

    print(f"Found {len(datasets)} datasets:\n")

    for i, dataset in enumerate(datasets, 1):
        print(f"{i}. {dataset['name']}")
        print(f"   Description: {dataset.get('description', 'N/A')}")
        print(f"   Examples: {dataset.get('example_count', 0)}")
        print(f"   Created: {dataset.get('created_at', 'N/A')}")
        print()


def example_retrieve_dataset_examples():
    """Retrieve examples from a dataset."""
    print("=== Retrieving Dataset Examples ===\n")

    manager = DatasetManager()
    dataset_name = "verse-lookup-test"

    print(f"Retrieving examples from: {dataset_name}\n")

    examples = manager.get_dataset_examples(dataset_name)

    print(f"Found {len(examples)} examples:\n")

    for i, example in enumerate(examples, 1):
        print(f"Example {i}:")
        print(f"  Inputs: {example['inputs']}")
        print(f"  Expected: {example['expected_output']}")
        print(f"  ID: {example['id']}")
        print()


def example_run_evaluation():
    """Run evaluation with metrics tracking."""
    print("=== Running Evaluation with Metrics ===\n")

    # Simulate evaluation results
    test_results = [
        {"query": "Show me BG 2.47", "expected": "BG2.47", "predicted": "BG2.47", "correct": True},
        {"query": "What is karma?", "expected": "thematic", "predicted": "thematic", "correct": True},
        {
            "query": "How do I deal with stress?",
            "expected": "philosophical",
            "predicted": "philosophical",
            "correct": True,
        },
        {
            "query": "Chapter 3 verse 19",
            "expected": "BG3.19",
            "predicted": "BG3.19",
            "correct": True,
        },
        {"query": "Tell me about dharma", "expected": "thematic", "predicted": "philosophical", "correct": False},
    ]

    # Calculate metrics
    total = len(test_results)
    correct = sum(1 for r in test_results if r["correct"])
    accuracy = correct / total

    print(f"Evaluation Results:")
    print(f"  Total test cases: {total}")
    print(f"  Correct: {correct}")
    print(f"  Incorrect: {total - correct}")
    print(f"  Accuracy: {accuracy:.2%}\n")

    # Per-category breakdown
    print("Detailed Results:")
    for i, result in enumerate(test_results, 1):
        status = "✓" if result["correct"] else "✗"
        print(f"{i}. {status} {result['query']}")
        print(f"   Expected: {result['expected']}, Predicted: {result['predicted']}")
    print()


def example_custom_evaluators():
    """Use custom evaluators for specific tasks."""
    print("=== Custom Evaluators ===\n")

    from bhagavad_gita_chatbot.evaluation.evaluators import (
        evaluate_verse_parsing,
        evaluate_embedding_generation,
        evaluate_vector_search,
    )

    # Evaluator 1: Verse Parsing
    print("1. Verse Parsing Evaluator")
    verse_result = evaluate_verse_parsing("BG2.47")
    print(f"   Input: BG2.47")
    print(f"   Parsed Chapter: {verse_result['chapter']}")
    print(f"   Parsed Verse: {verse_result['verse']}")
    print(f"   Valid: {verse_result['valid']}")
    print()

    # Evaluator 2: Embedding Generation
    print("2. Embedding Generation Evaluator")
    embedding_result = evaluate_embedding_generation(text="karma yoga", language="en")
    print(f"   Input: 'karma yoga'")
    print(f"   Embedding dimension: {embedding_result['dimension']}")
    print(f"   Generation time: {embedding_result['time_ms']:.2f}ms")
    print(f"   Success: {embedding_result['success']}")
    print()

    # Evaluator 3: Vector Search
    print("3. Vector Search Evaluator")
    search_result = evaluate_vector_search(query="What is dharma?", top_k=5)
    print(f"   Query: 'What is dharma?'")
    print(f"   Results retrieved: {search_result['num_results']}")
    print(f"   Avg similarity: {search_result['avg_similarity']:.2f}")
    print(f"   Search time: {search_result['time_ms']:.2f}ms")
    print()


def example_batch_evaluation():
    """Evaluate multiple test cases in batch."""
    print("=== Batch Evaluation ===\n")

    # Load test dataset
    test_pairs = [
        {"query": "Show me BG 2.47", "expected_type": "verse_lookup"},
        {"query": "What is karma yoga?", "expected_type": "thematic"},
        {"query": "How do I overcome fear?", "expected_type": "philosophical"},
    ]

    print(f"Running batch evaluation on {len(test_pairs)} queries...\n")

    results = []
    for pair in test_pairs:
        # Simulate classification (in production, use actual classifier)
        predicted_type = pair["expected_type"]  # Simplified
        correct = predicted_type == pair["expected_type"]

        results.append(
            {"query": pair["query"], "expected": pair["expected_type"], "predicted": predicted_type, "correct": correct}
        )

    # Summary
    accuracy = sum(1 for r in results if r["correct"]) / len(results)

    print("Batch Evaluation Results:")
    print(f"  Accuracy: {accuracy:.2%}")
    print(f"  Total: {len(results)}")
    print(f"  Correct: {sum(1 for r in results if r['correct'])}")
    print()


def example_performance_tracking():
    """Track performance metrics over time."""
    print("=== Performance Tracking ===\n")

    # Simulate metrics from multiple runs
    runs = [
        {"date": "2025-10-01", "accuracy": 0.87, "avg_time_ms": 150},
        {"date": "2025-10-05", "accuracy": 0.91, "avg_time_ms": 120},
        {"date": "2025-10-10", "accuracy": 0.94, "avg_time_ms": 100},
    ]

    print("Performance over time:")
    print(f"{'Date':<12} {'Accuracy':>10} {'Avg Time':>12}")
    print("-" * 40)
    for run in runs:
        print(f"{run['date']:<12} {run['accuracy']:>9.2%} {run['avg_time_ms']:>10.0f}ms")

    print(f"\nImprovement:")
    print(f"  Accuracy: {runs[0]['accuracy']:.2%} → {runs[-1]['accuracy']:.2%} (+{(runs[-1]['accuracy'] - runs[0]['accuracy'])*100:.1f}%)")
    print(f"  Speed: {runs[0]['avg_time_ms']:.0f}ms → {runs[-1]['avg_time_ms']:.0f}ms (-{runs[0]['avg_time_ms'] - runs[-1]['avg_time_ms']:.0f}ms)")
    print()


if __name__ == "__main__":
    """Run all examples."""

    print("\n" + "=" * 80)
    print(" Evaluation Examples - Bhagavad Gita Chatbot")
    print("=" * 80 + "\n")

    # Run examples
    example_load_qa_dataset()
    example_stratified_split()
    example_ground_truth_validation()
    # example_langsmith_dataset_creation()  # Uncomment if LangSmith is configured
    # example_list_datasets()  # Uncomment if LangSmith is configured
    # example_retrieve_dataset_examples()  # Uncomment if LangSmith is configured
    example_run_evaluation()
    example_custom_evaluators()
    example_batch_evaluation()
    example_performance_tracking()

    print("=" * 80)
    print(" All examples completed!")
    print("=" * 80)
