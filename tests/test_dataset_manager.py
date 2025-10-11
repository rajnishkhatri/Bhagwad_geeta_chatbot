"""Tests for dataset management system.

Following TDD approach - these tests are written BEFORE implementation.
"""

from pathlib import Path

import pytest

from bhagavad_gita_chatbot.evaluation.dataset_manager import DatasetManager
from bhagavad_gita_chatbot.evaluation.models import QADataset


class TestDatasetManager:
    """Test suite for dataset manager."""

    @pytest.fixture
    def dataset_dir(self) -> Path:
        """Dataset directory for testing."""
        return Path("outputs/qa_datasets")

    @pytest.fixture
    def manager(self, dataset_dir: Path) -> DatasetManager:
        """Create dataset manager."""
        return DatasetManager(dataset_dir)

    def test_should_load_validation_dataset_when_requested(self, manager: DatasetManager):
        """RED phase: Should load validation dataset."""
        dataset = manager.load_dataset(language="en", split="validation")

        assert isinstance(dataset, QADataset)
        assert dataset.language == "en"
        assert dataset.total_pairs == 500
        assert dataset.total_chapters == 18

    def test_should_load_test_dataset_when_requested(self, manager: DatasetManager):
        """RED phase: Should load test dataset."""
        dataset = manager.load_dataset(language="hi", split="test")

        assert isinstance(dataset, QADataset)
        assert dataset.language == "hi"
        assert dataset.total_pairs == 1000

    def test_should_load_langsmith_dataset_when_requested(self, manager: DatasetManager):
        """RED phase: Should load langsmith dataset."""
        dataset = manager.load_dataset(language="gu", split="langsmith")

        assert isinstance(dataset, QADataset)
        assert dataset.language == "gu"
        assert dataset.total_pairs == 2000

    def test_should_raise_error_when_invalid_language(self, manager: DatasetManager):
        """RED phase: Should raise error for invalid language."""
        with pytest.raises(ValueError, match="Language.*not supported"):
            manager.load_dataset(language="fr", split="validation")

    def test_should_raise_error_when_invalid_split(self, manager: DatasetManager):
        """RED phase: Should raise error for invalid split."""
        with pytest.raises(ValueError, match="Split.*not supported"):
            manager.load_dataset(language="en", split="train")

    def test_should_raise_error_when_file_not_found(self, manager: DatasetManager):
        """RED phase: Should raise error when dataset file missing."""
        # Temporarily change directory to non-existent location
        manager.dataset_dir = Path("/nonexistent/path")

        with pytest.raises(FileNotFoundError):
            manager.load_dataset(language="en", split="validation")

    def test_should_sample_dataset_when_size_specified(self, manager: DatasetManager):
        """RED phase: Should sample N pairs from dataset."""
        dataset = manager.load_dataset(language="en", split="validation")

        sampled = manager.sample(dataset, n=50, random_state=42)

        assert isinstance(sampled, QADataset)
        assert sampled.total_pairs == 50
        assert sampled.language == "en"

    def test_should_sample_reproducibly_when_random_state_set(self, manager: DatasetManager):
        """RED phase: Should give same sample with same random_state."""
        dataset = manager.load_dataset(language="en", split="validation")

        sample1 = manager.sample(dataset, n=50, random_state=42)
        sample2 = manager.sample(dataset, n=50, random_state=42)

        # Check same pairs in same order
        assert sample1.pairs[0].verse_id == sample2.pairs[0].verse_id
        assert sample1.pairs[-1].verse_id == sample2.pairs[-1].verse_id

    def test_should_filter_by_chapter_when_requested(self, manager: DatasetManager):
        """RED phase: Should filter dataset by chapter."""
        dataset = manager.load_dataset(language="en", split="validation")

        filtered = manager.filter_by_chapter(dataset, chapter=2)

        assert all(pair.chapter == 2 for pair in filtered.pairs)
        assert filtered.total_chapters == 1

    def test_should_filter_by_query_type_when_requested(self, manager: DatasetManager):
        """RED phase: Should filter dataset by query type."""
        dataset = manager.load_dataset(language="en", split="validation")

        filtered = manager.filter_by_query_type(dataset, query_type="thematic")

        assert all(pair.query_type == "thematic" for pair in filtered.pairs)
        assert filtered.total_pairs > 0

    def test_should_get_metadata_when_requested(self, manager: DatasetManager):
        """RED phase: Should load dataset metadata."""
        metadata = manager.get_metadata()

        assert "version" in metadata
        assert "generated_at" in metadata
        assert "split_sizes" in metadata
        assert "languages" in metadata
        assert len(metadata["languages"]) == 3  # en, hi, gu

    def test_should_list_available_datasets_when_requested(self, manager: DatasetManager):
        """RED phase: Should list all available datasets."""
        datasets = manager.list_available_datasets()

        assert len(datasets) == 9  # 3 languages × 3 splits
        assert {"language": "en", "split": "validation", "pairs": 500} in datasets
        assert {"language": "hi", "split": "test", "pairs": 1000} in datasets
        assert {"language": "gu", "split": "langsmith", "pairs": 2000} in datasets

    def test_should_export_to_langsmith_format_when_requested(self, manager: DatasetManager):
        """RED phase: Should export dataset to LangSmith format."""
        dataset = manager.load_dataset(language="en", split="validation")

        # Sample smaller dataset for export
        sampled = manager.sample(dataset, n=10, random_state=42)

        langsmith_data = manager.export_to_langsmith(sampled)

        assert isinstance(langsmith_data, list)
        assert len(langsmith_data) == 10
        # LangSmith format: list of dicts with 'inputs' and 'outputs'
        assert "inputs" in langsmith_data[0]
        assert "outputs" in langsmith_data[0]
        assert "question" in langsmith_data[0]["inputs"]
        assert "answer" in langsmith_data[0]["outputs"]

    def test_should_get_dataset_version_when_requested(self, manager: DatasetManager):
        """RED phase: Should return dataset version."""
        version = manager.get_version()

        assert isinstance(version, str)
        assert version == "1.0"  # From metadata
