"""Tests for LangSmith dataset creation and management.

Following TDD principles: Write tests first (RED phase).
"""

from unittest.mock import MagicMock, Mock, patch

import pytest

from bhagavad_gita_chatbot.evaluation.langsmith_datasets import (
    DatasetManager,
    TaskTestCase,
    create_evaluation_datasets,
)


class TestTaskTestCase:
    """Test TaskTestCase data model."""

    def test_create_test_case(self):
        """Test creating a test case with all fields."""
        test_case = TaskTestCase(
            task_id="2.1",
            test_name="test_parse_verse_basic",
            inputs={"verse_id": "BG2.47"},
            expected_output={"chapter": 2, "verse": 47},
            metadata={"test_type": "unit", "category": "parsing"},
        )

        assert test_case.task_id == "2.1"
        assert test_case.test_name == "test_parse_verse_basic"
        assert test_case.inputs["verse_id"] == "BG2.47"
        assert test_case.expected_output["chapter"] == 2
        assert test_case.metadata["test_type"] == "unit"

    def test_test_case_minimal(self):
        """Test creating test case with minimal fields."""
        test_case = TaskTestCase(
            task_id="2.2",
            test_name="test_normalize_text",
            inputs={"text": "test input"},
            expected_output={"normalized": "test input"},
        )

        assert test_case.task_id == "2.2"
        assert test_case.metadata == {}  # Default empty dict


class TestDatasetManager:
    """Test DatasetManager for LangSmith dataset operations."""

    @pytest.fixture
    def mock_langsmith_client(self):
        """Mock LangSmith client."""
        with patch("bhagavad_gita_chatbot.evaluation.langsmith_datasets.Client") as mock_client:
            client_instance = Mock()
            mock_client.return_value = client_instance
            yield client_instance

    @pytest.fixture
    def dataset_manager(self, mock_langsmith_client):
        """Create DatasetManager with mocked client."""
        manager = DatasetManager(project_name="test-project")
        return manager

    def test_init_with_project_name(self, mock_langsmith_client):
        """Test DatasetManager initialization with project name."""
        manager = DatasetManager(project_name="bhagavad-gita-chatbot")

        assert manager.project_name == "bhagavad-gita-chatbot"
        assert manager.client is not None

    def test_init_uses_config_project_name(self, mock_langsmith_client):
        """Test DatasetManager uses config project name if not provided."""
        with patch("bhagavad_gita_chatbot.evaluation.langsmith_datasets.Settings") as mock_settings:
            mock_settings.return_value.langchain_project = "config-project"
            manager = DatasetManager()

            assert manager.project_name == "config-project"

    def test_create_dataset_success(self, dataset_manager, mock_langsmith_client):
        """Test successful dataset creation."""
        mock_langsmith_client.create_dataset.return_value = Mock(id="dataset-123", name="test-dataset")

        dataset_id = dataset_manager.create_dataset(
            dataset_name="data-parsing-evaluation", description="Test dataset for data parsing"
        )

        assert dataset_id == "dataset-123"
        mock_langsmith_client.create_dataset.assert_called_once_with(
            dataset_name="data-parsing-evaluation",
            description="Test dataset for data parsing",
        )

    def test_create_dataset_already_exists(self, dataset_manager, mock_langsmith_client):
        """Test creating dataset that already exists returns existing ID."""
        existing_dataset = Mock(id="existing-123", name="existing-dataset")
        mock_langsmith_client.read_dataset.return_value = existing_dataset
        mock_langsmith_client.create_dataset.side_effect = Exception("Dataset already exists")

        dataset_id = dataset_manager.create_dataset(
            dataset_name="existing-dataset", description="Existing dataset"
        )

        assert dataset_id == "existing-123"
        mock_langsmith_client.read_dataset.assert_called_once_with(dataset_name="existing-dataset")

    def test_add_example_to_dataset(self, dataset_manager, mock_langsmith_client):
        """Test adding a single example to dataset."""
        test_case = TaskTestCase(
            task_id="2.1",
            test_name="test_example",
            inputs={"key": "value"},
            expected_output={"result": "output"},
            metadata={"category": "unit"},
        )

        mock_langsmith_client.create_example.return_value = Mock(id="example-456")

        example_id = dataset_manager.add_example(dataset_name="test-dataset", test_case=test_case)

        assert example_id == "example-456"
        mock_langsmith_client.create_example.assert_called_once()
        call_args = mock_langsmith_client.create_example.call_args[1]
        assert call_args["dataset_name"] == "test-dataset"
        assert call_args["inputs"] == {"key": "value"}
        assert call_args["outputs"] == {"result": "output"}
        assert call_args["metadata"]["task_id"] == "2.1"
        assert call_args["metadata"]["test_name"] == "test_example"

    def test_add_examples_batch(self, dataset_manager, mock_langsmith_client):
        """Test adding multiple examples in batch."""
        test_cases = [
            TaskTestCase(
                task_id="2.1",
                test_name=f"test_{i}",
                inputs={"verse_id": f"BG2.{i}"},
                expected_output={"chapter": 2, "verse": i},
            )
            for i in range(1, 6)
        ]

        mock_langsmith_client.create_examples.return_value = [
            Mock(id=f"example-{i}") for i in range(1, 6)
        ]

        example_ids = dataset_manager.add_examples_batch(dataset_name="test-dataset", test_cases=test_cases)

        assert len(example_ids) == 5
        assert example_ids[0] == "example-1"
        mock_langsmith_client.create_examples.assert_called_once()

    def test_list_datasets(self, dataset_manager, mock_langsmith_client):
        """Test listing all datasets in project."""
        # Use MagicMock to properly handle attribute access
        mock_dataset_1 = MagicMock()
        mock_dataset_1.id = "ds-1"
        mock_dataset_1.name = "dataset-1"
        mock_dataset_1.description = "First dataset"

        mock_dataset_2 = MagicMock()
        mock_dataset_2.id = "ds-2"
        mock_dataset_2.name = "dataset-2"
        mock_dataset_2.description = "Second dataset"

        mock_langsmith_client.list_datasets.return_value = [mock_dataset_1, mock_dataset_2]

        datasets = dataset_manager.list_datasets()

        assert len(datasets) == 2
        assert datasets[0]["id"] == "ds-1"
        assert datasets[0]["name"] == "dataset-1"
        assert datasets[1]["description"] == "Second dataset"

    def test_get_dataset_examples(self, dataset_manager, mock_langsmith_client):
        """Test retrieving examples from a dataset."""
        mock_examples = [
            Mock(
                id="ex-1",
                inputs={"verse_id": "BG2.47"},
                outputs={"chapter": 2},
                metadata={"task_id": "2.1"},
            ),
            Mock(
                id="ex-2",
                inputs={"verse_id": "BG3.35"},
                outputs={"chapter": 3},
                metadata={"task_id": "2.1"},
            ),
        ]
        mock_langsmith_client.list_examples.return_value = mock_examples

        examples = dataset_manager.get_dataset_examples(dataset_name="test-dataset")

        assert len(examples) == 2
        assert examples[0]["id"] == "ex-1"
        assert examples[0]["inputs"]["verse_id"] == "BG2.47"
        mock_langsmith_client.list_examples.assert_called_once_with(dataset_name="test-dataset")

    def test_delete_dataset(self, dataset_manager, mock_langsmith_client):
        """Test deleting a dataset."""
        mock_langsmith_client.delete_dataset.return_value = True

        result = dataset_manager.delete_dataset(dataset_name="test-dataset")

        assert result is True
        mock_langsmith_client.delete_dataset.assert_called_once_with(dataset_name="test-dataset")


class TestCreateEvaluationDatasets:
    """Test high-level dataset creation function."""

    @pytest.fixture
    def mock_dataset_manager(self):
        """Mock DatasetManager."""
        with patch("bhagavad_gita_chatbot.evaluation.langsmith_datasets.DatasetManager") as mock_cls:
            manager_instance = Mock()
            mock_cls.return_value = manager_instance
            yield manager_instance

    def test_create_all_task_datasets(self, mock_dataset_manager):
        """Test creating datasets for all tasks (2.1-2.4)."""
        mock_dataset_manager.create_dataset.return_value = "dataset-id"
        mock_dataset_manager.add_examples_batch.return_value = ["ex-1", "ex-2"]

        with patch(
            "bhagavad_gita_chatbot.evaluation.langsmith_datasets.curate_test_cases"
        ) as mock_curate:
            # Mock curated test cases for each task
            mock_curate.side_effect = lambda task_id: [
                TaskTestCase(
                    task_id=task_id,
                    test_name=f"test_{i}",
                    inputs={"param": f"value_{i}"},
                    expected_output={"result": i},
                )
                for i in range(1, 51)  # 50 examples per task
            ]

            result = create_evaluation_datasets(tasks=["2.1", "2.2", "2.3", "2.4"])

            assert len(result) == 4
            assert "2.1" in result
            assert result["2.1"]["dataset_id"] == "dataset-id"
            assert result["2.1"]["example_count"] == 2
            assert mock_dataset_manager.create_dataset.call_count == 4
            assert mock_dataset_manager.add_examples_batch.call_count == 4

    def test_create_single_task_dataset(self, mock_dataset_manager):
        """Test creating dataset for a single task."""
        mock_dataset_manager.create_dataset.return_value = "dataset-2.3"
        mock_dataset_manager.add_examples_batch.return_value = ["ex-1"]

        with patch(
            "bhagavad_gita_chatbot.evaluation.langsmith_datasets.curate_test_cases"
        ) as mock_curate:
            mock_curate.return_value = [
                TaskTestCase(
                    task_id="2.3",
                    test_name="test_embedding",
                    inputs={"text": "sample"},
                    expected_output={"embedding_dim": 1024},
                )
            ]

            result = create_evaluation_datasets(tasks=["2.3"])

            assert len(result) == 1
            assert "2.3" in result
            mock_dataset_manager.create_dataset.assert_called_once()

    def test_create_datasets_with_custom_project(self, mock_dataset_manager):
        """Test creating datasets with custom project name."""
        mock_dataset_manager.create_dataset.return_value = "ds-id"
        mock_dataset_manager.add_examples_batch.return_value = ["ex-1"]

        with patch(
            "bhagavad_gita_chatbot.evaluation.langsmith_datasets.curate_test_cases"
        ) as mock_curate:
            mock_curate.return_value = [
                TaskTestCase(
                    task_id="2.1",
                    test_name="test_1",
                    inputs={"a": 1},
                    expected_output={"b": 2},
                )
            ]

            result = create_evaluation_datasets(tasks=["2.1"], project_name="custom-project")

            assert "2.1" in result

    def test_dataset_creation_error_handling(self, mock_dataset_manager):
        """Test error handling when dataset creation fails."""
        mock_dataset_manager.create_dataset.side_effect = Exception("API error")

        with pytest.raises(Exception, match="API error"):
            create_evaluation_datasets(tasks=["2.1"])
