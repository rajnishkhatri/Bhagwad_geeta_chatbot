"""Stratified dataset splitting for evaluation.

This module provides stratified splitting of Q&A datasets to ensure:
- All 18 chapters represented in each split
- Proportional distribution with minimum guarantees
- Reproducible splits with random_state
"""

import random
from collections import defaultdict
from typing import Dict, List

from bhagavad_gita_chatbot.evaluation.models import QADataset, QAPair


class StratifiedSplitter:
    """Stratified splitter for Q&A datasets with multi-dimensional stratification."""

    def __init__(self):
        """Initialize stratified splitter."""
        self._split_metadata: Dict = {}

    def split_dataset(
        self,
        dataset: QADataset,
        validation_size: int = 500,
        test_size: int = 1000,
        langsmith_size: int = 2000,
        min_validation_per_chapter: int = 10,
        min_test_per_chapter: int = 20,
        min_langsmith_per_chapter: int = 40,
        random_state: int = 42,
    ) -> Dict[str, QADataset]:
        """Split dataset using stratified sampling.

        Args:
            dataset: QADataset to split
            validation_size: Target size for validation set
            test_size: Target size for test set
            langsmith_size: Target size for langsmith set
            min_validation_per_chapter: Minimum pairs per chapter in validation
            min_test_per_chapter: Minimum pairs per chapter in test
            min_langsmith_per_chapter: Minimum pairs per chapter in langsmith
            random_state: Random seed for reproducibility

        Returns:
            Dictionary with keys: "validation", "test", "langsmith"

        Raises:
            ValueError: If insufficient data for requested splits
        """
        # Set random seed for reproducibility
        random.seed(random_state)

        # Validate sufficient data
        total_required = validation_size + test_size + langsmith_size
        if dataset.total_pairs < total_required:
            raise ValueError(
                f"insufficient data: dataset has {dataset.total_pairs} pairs, "
                f"but {total_required} required for splits"
            )

        # Group pairs by chapter
        pairs_by_chapter = dataset.pairs_by_chapter

        # Get list of chapters in dataset
        chapters = sorted(pairs_by_chapter.keys())

        # Initialize splits
        validation_pairs: List[QAPair] = []
        test_pairs: List[QAPair] = []
        langsmith_pairs: List[QAPair] = []

        # Shuffle pairs within each chapter (stratified shuffling)
        shuffled_by_chapter = {}
        for chapter, pairs in pairs_by_chapter.items():
            shuffled = pairs.copy()
            random.shuffle(shuffled)
            shuffled_by_chapter[chapter] = shuffled

        # Step 1: Allocate minimum guarantees first
        for chapter in chapters:
            chapter_pairs = shuffled_by_chapter[chapter]

            # Check if chapter has enough pairs for minimums
            min_required = min_validation_per_chapter + min_test_per_chapter + min_langsmith_per_chapter
            if len(chapter_pairs) < min_required:
                # Adjust minimums proportionally if not enough data
                scale_factor = len(chapter_pairs) / min_required
                val_min = max(1, int(min_validation_per_chapter * scale_factor))
                test_min = max(2, int(min_test_per_chapter * scale_factor))
                ls_min = max(3, int(min_langsmith_per_chapter * scale_factor))
            else:
                val_min = min_validation_per_chapter
                test_min = min_test_per_chapter
                ls_min = min_langsmith_per_chapter

            # Allocate minimums
            validation_pairs.extend(chapter_pairs[:val_min])
            test_pairs.extend(chapter_pairs[val_min : val_min + test_min])
            langsmith_pairs.extend(chapter_pairs[val_min + test_min : val_min + test_min + ls_min])

        # Step 2: Distribute remaining pairs proportionally
        remaining_pairs = []
        for chapter in chapters:
            chapter_pairs = shuffled_by_chapter[chapter]
            allocated = (
                len([p for p in validation_pairs if p.chapter == chapter])
                + len([p for p in test_pairs if p.chapter == chapter])
                + len([p for p in langsmith_pairs if p.chapter == chapter])
            )
            remaining_pairs.extend(chapter_pairs[allocated:])

        # Shuffle remaining pairs
        random.shuffle(remaining_pairs)

        # Calculate how many more we need
        val_needed = max(0, validation_size - len(validation_pairs))
        test_needed = max(0, test_size - len(test_pairs))
        ls_needed = max(0, langsmith_size - len(langsmith_pairs))

        # Distribute remaining
        idx = 0
        for _ in range(val_needed):
            if idx < len(remaining_pairs):
                validation_pairs.append(remaining_pairs[idx])
                idx += 1

        for _ in range(test_needed):
            if idx < len(remaining_pairs):
                test_pairs.append(remaining_pairs[idx])
                idx += 1

        for _ in range(ls_needed):
            if idx < len(remaining_pairs):
                langsmith_pairs.append(remaining_pairs[idx])
                idx += 1

        # Create datasets
        validation_dataset = QADataset(pairs=validation_pairs, language=dataset.language, source=dataset.source)
        test_dataset = QADataset(pairs=test_pairs, language=dataset.language, source=dataset.source)
        langsmith_dataset = QADataset(pairs=langsmith_pairs, language=dataset.language, source=dataset.source)

        # Store metadata
        self._split_metadata = {
            "validation": {
                "size": len(validation_pairs),
                "chapters": validation_dataset.total_chapters,
                "query_types": validation_dataset.statistics["query_types"],
            },
            "test": {
                "size": len(test_pairs),
                "chapters": test_dataset.total_chapters,
                "query_types": test_dataset.statistics["query_types"],
            },
            "langsmith": {
                "size": len(langsmith_pairs),
                "chapters": langsmith_dataset.total_chapters,
                "query_types": langsmith_dataset.statistics["query_types"],
            },
        }

        return {"validation": validation_dataset, "test": test_dataset, "langsmith": langsmith_dataset}

    def get_split_metadata(self) -> Dict:
        """Get metadata about the last split operation.

        Returns:
            Dictionary containing split statistics
        """
        return self._split_metadata
