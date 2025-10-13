"""LangSmith dataset creation and management for evaluation.

This module provides:
- TaskTestCase model for test case representation
- DatasetManager for creating and managing LangSmith datasets
- create_evaluation_datasets() for high-level dataset creation
- curate_test_cases() for extracting test cases from existing tests
"""

import logging
from typing import Any

from langsmith import Client
from pydantic import BaseModel, Field

from bhagavad_gita_chatbot.core.config import Settings

logger = logging.getLogger(__name__)


class TaskTestCase(BaseModel):
    """Represents a single test case for evaluation dataset.

    Follows LangSmith dataset schema:
    - inputs: Input parameters for the function under test
    - expected_output: Ground truth expected output
    - metadata: Additional context (task_id, test_name, category)
    """

    task_id: str = Field(..., description="Task ID (e.g., '2.1', '2.3')")
    test_name: str = Field(..., description="Name of the test case")
    inputs: dict[str, Any] = Field(..., description="Input parameters")
    expected_output: dict[str, Any] = Field(..., description="Expected output (ground truth)")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class DatasetManager:
    """Manages LangSmith datasets for evaluation.

    Handles:
    - Creating datasets in LangSmith
    - Adding examples (test cases) to datasets
    - Listing datasets and examples
    - Deleting datasets
    """

    def __init__(self, project_name: str | None = None):
        """Initialize DatasetManager.

        Args:
            project_name: LangSmith project name. If None, uses config value.
        """
        self.settings = Settings()
        self.project_name = project_name or self.settings.langchain_project
        self.client = Client()

    def create_dataset(self, dataset_name: str, description: str = "") -> str:
        """Create a new dataset in LangSmith.

        Args:
            dataset_name: Unique name for the dataset
            description: Human-readable description

        Returns:
            Dataset ID (str)

        Note:
            If dataset already exists, returns existing dataset ID.
        """
        try:
            dataset = self.client.create_dataset(
                dataset_name=dataset_name,
                description=description,
            )
            return dataset.id
        except Exception as e:
            # Dataset already exists, return existing ID
            logger.info(f"Dataset '{dataset_name}' already exists, retrieving existing: {e}")
            existing_dataset = self.client.read_dataset(dataset_name=dataset_name)
            return existing_dataset.id

    def add_example(self, dataset_name: str, test_case: TaskTestCase) -> str:
        """Add a single example to a dataset.

        Args:
            dataset_name: Name of the dataset
            test_case: TaskTestCase to add

        Returns:
            Example ID (str)
        """
        # Merge test_case metadata with default metadata
        metadata = {
            "task_id": test_case.task_id,
            "test_name": test_case.test_name,
            **test_case.metadata,
        }

        example = self.client.create_example(
            dataset_name=dataset_name,
            inputs=test_case.inputs,
            outputs=test_case.expected_output,
            metadata=metadata,
        )
        return example.id

    def add_examples_batch(self, dataset_name: str, test_cases: list[TaskTestCase]) -> list[str]:
        """Add multiple examples to a dataset in batch.

        Args:
            dataset_name: Name of the dataset
            test_cases: List of TaskTestCase objects

        Returns:
            List of example IDs
        """
        # Prepare examples for batch creation
        examples = [
            {
                "inputs": tc.inputs,
                "outputs": tc.expected_output,
                "metadata": {"task_id": tc.task_id, "test_name": tc.test_name, **tc.metadata},
            }
            for tc in test_cases
        ]

        result = self.client.create_examples(
            dataset_name=dataset_name,
            inputs=[ex["inputs"] for ex in examples],
            outputs=[ex["outputs"] for ex in examples],
            metadata=[ex["metadata"] for ex in examples],
        )

        # create_examples returns a dict with 'example_ids' key
        if isinstance(result, dict) and "example_ids" in result:
            return result["example_ids"]
        # Fallback: if it returns a list of objects
        elif isinstance(result, list):
            return [ex if isinstance(ex, str) else ex.id for ex in result]
        else:
            return []

    def list_datasets(self) -> list[dict[str, Any]]:
        """List all datasets in the project.

        Returns:
            List of dataset dictionaries with id, name, description
        """
        datasets = self.client.list_datasets()
        return [
            {
                "id": ds.id,
                "name": ds.name,
                "description": ds.description,
            }
            for ds in datasets
        ]

    def get_dataset_examples(self, dataset_name: str) -> list[dict[str, Any]]:
        """Get all examples from a dataset.

        Args:
            dataset_name: Name of the dataset

        Returns:
            List of example dictionaries with id, inputs, outputs, metadata
        """
        examples = self.client.list_examples(dataset_name=dataset_name)
        return [
            {
                "id": ex.id,
                "inputs": ex.inputs,
                "outputs": ex.outputs,
                "metadata": ex.metadata,
            }
            for ex in examples
        ]

    def delete_dataset(self, dataset_name: str) -> bool:
        """Delete a dataset.

        Args:
            dataset_name: Name of the dataset to delete

        Returns:
            True if successful
        """
        self.client.delete_dataset(dataset_name=dataset_name)
        return True


def curate_test_cases(task_id: str) -> list[TaskTestCase]:
    """Curate test cases from existing tests for a specific task.

    This function extracts representative test cases from the existing
    test suite for Tasks 2.1-2.4 and converts them into TaskTestCase objects
    suitable for LangSmith datasets.

    Args:
        task_id: Task identifier (e.g., "2.1", "2.2", "2.3", "2.4")

    Returns:
        List of TaskTestCase objects (50 examples per task)

    Raises:
        ValueError: If task_id is not recognized
    """
    from bhagavad_gita_chatbot.evaluation.test_cases import (
        curate_task_2_1_test_cases,
        curate_task_2_2_test_cases,
        curate_task_2_3_test_cases,
        curate_task_2_4_test_cases,
    )

    task_curators = {
        "2.1": curate_task_2_1_test_cases,
        "2.2": curate_task_2_2_test_cases,
        "2.3": curate_task_2_3_test_cases,
        "2.4": curate_task_2_4_test_cases,
    }

    if task_id not in task_curators:
        raise ValueError(f"Unknown task_id: {task_id}. Must be one of {list(task_curators.keys())}")

    return task_curators[task_id]()


def create_evaluation_datasets(tasks: list[str], project_name: str | None = None) -> dict[str, dict[str, Any]]:
    """Create evaluation datasets for specified tasks.

    High-level function that:
    1. Creates a DatasetManager
    2. For each task, creates a dataset
    3. Curates test cases from existing tests
    4. Adds test cases to the dataset

    Args:
        tasks: List of task IDs (e.g., ["2.1", "2.2", "2.3", "2.4"])
        project_name: Optional project name (uses config if not provided)

    Returns:
        Dictionary mapping task_id to dataset info:
        {
            "2.1": {
                "dataset_id": "...",
                "dataset_name": "data-parsing-evaluation",
                "example_count": 50
            },
            ...
        }

    Example:
        >>> result = create_evaluation_datasets(["2.1", "2.3"])
        >>> print(result["2.1"]["dataset_name"])
        data-parsing-evaluation
    """
    manager = DatasetManager(project_name=project_name)
    result = {}

    # Dataset name mapping
    dataset_names = {
        "2.1": "data-parsing-evaluation",
        "2.2": "commentary-preprocessing-evaluation",
        "2.3": "embedding-quality-evaluation",
        "2.4": "vector-db-evaluation",
    }

    dataset_descriptions = {
        "2.1": "Evaluation dataset for data parsing and validation (Task 2.1)",
        "2.2": "Evaluation dataset for commentary preprocessing (Task 2.2)",
        "2.3": "Evaluation dataset for embedding generation quality (Task 2.3)",
        "2.4": "Evaluation dataset for vector database indexing and backup (Task 2.4)",
    }

    for task_id in tasks:
        dataset_name = dataset_names[task_id]
        description = dataset_descriptions[task_id]

        # Create dataset
        dataset_id = manager.create_dataset(dataset_name=dataset_name, description=description)

        # Curate test cases from existing tests
        test_cases = curate_test_cases(task_id)

        # Add examples to dataset (batch)
        example_ids = []
        if test_cases:
            example_ids = manager.add_examples_batch(dataset_name=dataset_name, test_cases=test_cases)

        result[task_id] = {
            "dataset_id": dataset_id,
            "dataset_name": dataset_name,
            "example_count": len(example_ids),
        }

    return result
