"""Dataset management for evaluation datasets.

This module provides tools for loading, sampling, filtering, and exporting
Q&A datasets for evaluation purposes.
"""

import json
import random
from pathlib import Path
from typing import Dict, List, Literal

from bhagavad_gita_chatbot.evaluation.models import QADataset, QAPair


class DatasetManager:
    """Manager for evaluation datasets."""

    def __init__(self, dataset_dir: Path):
        """Initialize dataset manager.

        Args:
            dataset_dir: Directory containing dataset files
        """
        self.dataset_dir = dataset_dir
        self._metadata_cache: Dict | None = None

    def load_dataset(
        self, language: Literal["en", "hi", "gu"], split: Literal["validation", "test", "langsmith"]
    ) -> QADataset:
        """Load a dataset split.

        Args:
            language: Language code (en, hi, gu)
            split: Split name (validation, test, langsmith)

        Returns:
            QADataset loaded from file

        Raises:
            ValueError: If language or split not supported
            FileNotFoundError: If dataset file not found
        """
        # Validate inputs
        valid_languages = ["en", "hi", "gu"]
        valid_splits = ["validation", "test", "langsmith"]

        if language not in valid_languages:
            raise ValueError(f"Language '{language}' not supported. Must be one of: {valid_languages}")

        if split not in valid_splits:
            raise ValueError(f"Split '{split}' not supported. Must be one of: {valid_splits}")

        # Get metadata to determine file size
        metadata = self.get_metadata()
        split_sizes = metadata["split_sizes"]
        size = split_sizes[split]

        # Construct file path
        file_path = self.dataset_dir / f"{language}_{split}_{size}.json"

        if not file_path.exists():
            raise FileNotFoundError(f"Dataset file not found: {file_path}")

        # Load and parse JSON
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)

        # Convert to QADataset
        pairs = [
            QAPair(
                chapter=pair_data["chapter"],
                verse=pair_data["verse"],
                question=pair_data["question"],
                answer=pair_data["answer"],
                language=pair_data["language"],
            )
            for pair_data in data["pairs"]
        ]

        return QADataset(pairs=pairs, language=language, source=data.get("source", "Bhagavad-Gita-QA"))

    def sample(self, dataset: QADataset, n: int, random_state: int | None = None) -> QADataset:
        """Sample N pairs from dataset.

        Args:
            dataset: Dataset to sample from
            n: Number of pairs to sample
            random_state: Random seed for reproducibility

        Returns:
            New QADataset with sampled pairs
        """
        if random_state is not None:
            random.seed(random_state)

        sampled_pairs = random.sample(dataset.pairs, min(n, len(dataset.pairs)))

        return QADataset(pairs=sampled_pairs, language=dataset.language, source=dataset.source)

    def filter_by_chapter(self, dataset: QADataset, chapter: int) -> QADataset:
        """Filter dataset by chapter.

        Args:
            dataset: Dataset to filter
            chapter: Chapter number (1-18)

        Returns:
            New QADataset with only pairs from specified chapter
        """
        filtered_pairs = [pair for pair in dataset.pairs if pair.chapter == chapter]

        return QADataset(pairs=filtered_pairs, language=dataset.language, source=dataset.source)

    def filter_by_query_type(
        self, dataset: QADataset, query_type: Literal["verse_lookup", "thematic", "philosophical"]
    ) -> QADataset:
        """Filter dataset by query type.

        Args:
            dataset: Dataset to filter
            query_type: Type of query

        Returns:
            New QADataset with only pairs of specified query type
        """
        filtered_pairs = [pair for pair in dataset.pairs if pair.query_type == query_type]

        return QADataset(pairs=filtered_pairs, language=dataset.language, source=dataset.source)

    def get_metadata(self) -> Dict:
        """Get dataset metadata.

        Returns:
            Metadata dictionary with version, split sizes, etc.
        """
        if self._metadata_cache is not None:
            return self._metadata_cache

        metadata_path = self.dataset_dir / "dataset_metadata.json"

        if not metadata_path.exists():
            raise FileNotFoundError(f"Metadata file not found: {metadata_path}")

        with open(metadata_path, encoding="utf-8") as f:
            self._metadata_cache = json.load(f)

        return self._metadata_cache

    def list_available_datasets(self) -> List[Dict[str, str | int]]:
        """List all available datasets.

        Returns:
            List of dicts with language, split, and pair count
        """
        metadata = self.get_metadata()
        datasets = []

        for lang_info in metadata["languages"]:
            language = lang_info["language"]
            for split_name, split_info in lang_info["splits"].items():
                datasets.append({"language": language, "split": split_name, "pairs": split_info["size"]})

        return datasets

    def export_to_langsmith(self, dataset: QADataset) -> List[Dict]:
        """Export dataset to LangSmith format.

        LangSmith format:
        [
            {
                "inputs": {"question": "...", "language": "en"},
                "outputs": {"answer": "..."}
            },
            ...
        ]

        Args:
            dataset: Dataset to export

        Returns:
            List of dicts in LangSmith format
        """
        return [
            {
                "inputs": {
                    "question": pair.question,
                    "language": pair.language,
                    "verse_id": pair.verse_id,
                },
                "outputs": {"answer": pair.answer},
            }
            for pair in dataset.pairs
        ]

    def get_version(self) -> str:
        """Get dataset version.

        Returns:
            Version string
        """
        metadata = self.get_metadata()
        return metadata["version"]
