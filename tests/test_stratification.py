"""Tests for stratified dataset splitting.

Following TDD approach - these tests are written BEFORE implementation.
"""

from pathlib import Path

import pytest

from bhagavad_gita_chatbot.evaluation.models import QAPair, QADataset
from bhagavad_gita_chatbot.evaluation.stratified_splitter import StratifiedSplitter


class TestStratifiedSplitter:
    """Test suite for stratified dataset splitting."""

    @pytest.fixture
    def sample_dataset(self) -> QADataset:
        """Create a sample dataset with realistic distribution."""
        pairs = []

        # Create imbalanced distribution similar to real data
        # Chapter 1: 50 pairs, Chapter 2: 100 pairs, Chapter 3: 30 pairs
        chapter_counts = {1: 50, 2: 100, 3: 30}

        pair_id = 1
        for chapter, count in chapter_counts.items():
            for i in range(count):
                # Mix query types
                if i % 3 == 0:
                    question = f"Show me Chapter {chapter}, Verse {i+1}"
                elif i % 3 == 1:
                    question = f"What is the meaning of verse {chapter}.{i+1}?"
                else:
                    question = f"How do I apply the teaching from {chapter}.{i+1}?"

                pairs.append(
                    QAPair(
                        chapter=chapter,
                        verse=i + 1,
                        question=question,
                        answer=f"Answer for {chapter}.{i+1}",
                        language="en",
                    )
                )
                pair_id += 1

        return QADataset(pairs=pairs, language="en", source="test")

    @pytest.fixture
    def full_dataset(self) -> QADataset:
        """Create dataset with all 18 chapters for comprehensive testing."""
        pairs = []

        # Simulate real distribution
        chapter_sizes = {
            1: 235,
            2: 360,
            3: 215,
            4: 210,
            5: 145,
            6: 235,
            7: 150,
            8: 140,
            9: 170,
            10: 210,
            11: 275,
            12: 100,
            13: 170,
            14: 135,
            15: 100,
            16: 120,
            17: 140,
            18: 390,
        }

        for chapter, size in chapter_sizes.items():
            for i in range(size):
                pairs.append(
                    QAPair(
                        chapter=chapter,
                        verse=i + 1,
                        question=f"Question for {chapter}.{i+1}",
                        answer=f"Answer for {chapter}.{i+1}",
                        language="en",
                    )
                )

        return QADataset(pairs=pairs, language="en", source="test")

    def test_should_create_splits_with_exact_sizes_when_splitting(self, sample_dataset: QADataset):
        """RED phase: Test split sizes match specifications."""
        splitter = StratifiedSplitter()

        splits = splitter.split_dataset(
            sample_dataset,
            validation_size=20,
            test_size=40,
            langsmith_size=80,
            min_validation_per_chapter=2,  # Lower minimums for small dataset
            min_test_per_chapter=4,
            min_langsmith_per_chapter=8,
        )

        assert "validation" in splits
        assert "test" in splits
        assert "langsmith" in splits

        # Allow reasonable deviation (10% for small datasets)
        assert abs(splits["validation"].total_pairs - 20) <= 5
        assert abs(splits["test"].total_pairs - 40) <= 8
        assert abs(splits["langsmith"].total_pairs - 80) <= 15

    def test_should_ensure_all_chapters_in_each_split_when_full_dataset(self, full_dataset: QADataset):
        """RED phase: All 18 chapters must appear in each split."""
        splitter = StratifiedSplitter()

        splits = splitter.split_dataset(full_dataset, validation_size=500, test_size=1000, langsmith_size=2000)

        # Check each split has all 18 chapters
        for split_name, split_dataset in splits.items():
            chapters = set(pair.chapter for pair in split_dataset.pairs)
            assert len(chapters) == 18, f"{split_name} missing chapters: {set(range(1, 19)) - chapters}"

    def test_should_maintain_proportional_distribution_within_tolerance(self, full_dataset: QADataset):
        """RED phase: Chapter distribution should be proportional with ±10% tolerance."""
        splitter = StratifiedSplitter()

        splits = splitter.split_dataset(full_dataset, validation_size=500, test_size=1000, langsmith_size=2000)

        # Check proportions for test split
        test_split = splits["test"]
        total_pairs = full_dataset.total_pairs

        for chapter in range(1, 19):
            # Calculate expected proportion
            chapter_pairs_in_full = sum(1 for pair in full_dataset.pairs if pair.chapter == chapter)
            expected_proportion = chapter_pairs_in_full / total_pairs

            # Calculate actual proportion in test split
            chapter_pairs_in_test = sum(1 for pair in test_split.pairs if pair.chapter == chapter)
            actual_proportion = chapter_pairs_in_test / test_split.total_pairs

            # Allow ±10% tolerance (as absolute difference, not multiplicative)
            tolerance = 0.10  # 10% absolute tolerance
            diff = abs(actual_proportion - expected_proportion)

            assert (
                diff <= tolerance
            ), f"Chapter {chapter}: expected {expected_proportion:.3f}, got {actual_proportion:.3f}, diff {diff:.3f}"

    def test_should_create_non_overlapping_splits_when_splitting(self, full_dataset: QADataset):
        """RED phase: No Q&A pair should appear in multiple splits."""
        splitter = StratifiedSplitter()

        splits = splitter.split_dataset(full_dataset, validation_size=500, test_size=1000, langsmith_size=2000)

        # Create sets of verse IDs for each split
        validation_ids = {pair.verse_id for pair in splits["validation"].pairs}
        test_ids = {pair.verse_id + f"_q{hash(pair.question)}" for pair in splits["test"].pairs}
        langsmith_ids = {pair.verse_id + f"_q{hash(pair.question)}" for pair in splits["langsmith"].pairs}

        # Check no overlaps (note: same verse can have different questions)
        # So we check by combining verse_id + question hash
        validation_unique = {pair.verse_id + f"_q{hash(pair.question)}" for pair in splits["validation"].pairs}
        test_unique = {pair.verse_id + f"_q{hash(pair.question)}" for pair in splits["test"].pairs}
        langsmith_unique = {pair.verse_id + f"_q{hash(pair.question)}" for pair in splits["langsmith"].pairs}

        assert len(validation_unique & test_unique) == 0, "Overlap between validation and test"
        assert len(validation_unique & langsmith_unique) == 0, "Overlap between validation and langsmith"
        assert len(test_unique & langsmith_unique) == 0, "Overlap between test and langsmith"

    def test_should_respect_minimum_guarantees_when_small_chapters(self, full_dataset: QADataset):
        """RED phase: Small chapters (12, 15) should have minimum representation."""
        splitter = StratifiedSplitter()

        splits = splitter.split_dataset(
            full_dataset,
            validation_size=500,
            test_size=1000,
            langsmith_size=2000,
            min_validation_per_chapter=10,
            min_test_per_chapter=20,
            min_langsmith_per_chapter=40,
        )

        # Check chapter 12 (100 pairs in full dataset)
        val_ch12 = sum(1 for pair in splits["validation"].pairs if pair.chapter == 12)
        test_ch12 = sum(1 for pair in splits["test"].pairs if pair.chapter == 12)
        ls_ch12 = sum(1 for pair in splits["langsmith"].pairs if pair.chapter == 12)

        assert val_ch12 >= 10, f"Chapter 12 validation has {val_ch12}, expected ≥10"
        assert test_ch12 >= 20, f"Chapter 12 test has {test_ch12}, expected ≥20"
        assert ls_ch12 >= 40, f"Chapter 12 langsmith has {ls_ch12}, expected ≥40"

    def test_should_be_reproducible_with_same_random_state(self, full_dataset: QADataset):
        """RED phase: Same random_state should produce identical splits."""
        splitter = StratifiedSplitter()

        splits1 = splitter.split_dataset(full_dataset, random_state=42)
        splits2 = splitter.split_dataset(full_dataset, random_state=42)

        # Check validation splits are identical
        val1_ids = [(p.chapter, p.verse, p.question) for p in splits1["validation"].pairs]
        val2_ids = [(p.chapter, p.verse, p.question) for p in splits2["validation"].pairs]

        assert val1_ids == val2_ids, "Splits should be identical with same random_state"

    def test_should_preserve_query_type_distribution_approximately(self, full_dataset: QADataset):
        """RED phase: Query type distribution should be approximately preserved."""
        splitter = StratifiedSplitter()

        splits = splitter.split_dataset(full_dataset, validation_size=500, test_size=1000, langsmith_size=2000)

        # Get original query type distribution
        original_stats = full_dataset.statistics["query_types"]
        total_original = sum(original_stats.values())

        original_dist = {qtype: count / total_original for qtype, count in original_stats.items()}

        # Check test split distribution
        test_stats = splits["test"].statistics["query_types"]
        total_test = sum(test_stats.values())
        test_dist = {qtype: count / total_test for qtype, count in test_stats.items()}

        # Allow ±5% tolerance for each query type
        for qtype in original_dist:
            if qtype in test_dist:
                diff = abs(original_dist[qtype] - test_dist[qtype])
                assert diff <= 0.05, f"Query type {qtype}: diff {diff:.3f} > 0.05 tolerance"

    def test_should_export_split_metadata_when_splitting(self, full_dataset: QADataset):
        """RED phase: Should generate metadata about splits."""
        splitter = StratifiedSplitter()

        splits = splitter.split_dataset(full_dataset, validation_size=500, test_size=1000, langsmith_size=2000)

        metadata = splitter.get_split_metadata()

        assert metadata is not None
        assert "validation" in metadata
        assert "test" in metadata
        assert "langsmith" in metadata

        # Each split metadata should have statistics
        assert "size" in metadata["validation"]
        assert "chapters" in metadata["validation"]
        assert "query_types" in metadata["validation"]

    def test_should_raise_error_when_insufficient_data(self, sample_dataset: QADataset):
        """RED phase: Should raise error if split sizes exceed dataset size."""
        splitter = StratifiedSplitter()

        with pytest.raises(ValueError, match="insufficient data"):
            # Try to split more than available
            splitter.split_dataset(sample_dataset, validation_size=100, test_size=200, langsmith_size=300)
