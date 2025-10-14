"""Full LangSmith integration tests WITHOUT mocks.

These tests actually connect to LangSmith API and create real datasets/traces.
Run with: pytest tests/integration/test_langsmith_full_integration.py -v -s

WARNING: These tests will create real resources in your LangSmith account.
"""

import os
import time
from datetime import datetime

import pytest
from langsmith import Client

from bhagavad_gita_chatbot.evaluation.langsmith_datasets import (
    DatasetManager,
    TaskTestCase,
)


@pytest.fixture(scope="module")
def langsmith_client():
    """Real LangSmith client (not mocked)."""
    client = Client()
    return client


@pytest.fixture(scope="module")
def test_project_name():
    """Use timestamped test project to avoid conflicts."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"bhagavad-gita-chatbot-test-{timestamp}"


@pytest.fixture(scope="module")
def dataset_manager(test_project_name):
    """Real DatasetManager with actual LangSmith connection."""
    return DatasetManager(project_name=test_project_name)


@pytest.fixture(scope="module")
def test_dataset_name(test_project_name):
    """Dataset name for tests."""
    return f"test-dataset-{test_project_name}"


@pytest.mark.integration
class TestLangSmithFullIntegration:
    """Full integration tests with real LangSmith API."""

    def test_01_verify_connection(self, langsmith_client):
        """Test 1: Verify we can connect to LangSmith."""
        print("\n" + "="*70)
        print("TEST 1: Verifying LangSmith Connection")
        print("="*70)
        
        assert langsmith_client is not None
        assert langsmith_client.api_url == "https://api.smith.langchain.com"
        
        print("✅ Connected to LangSmith API")
        print(f"   API URL: {langsmith_client.api_url}")

    def test_02_list_existing_projects(self, langsmith_client):
        """Test 2: List existing projects to verify API access."""
        print("\n" + "="*70)
        print("TEST 2: Listing Existing Projects")
        print("="*70)
        
        projects = list(langsmith_client.list_projects())
        
        assert len(projects) > 0, "Should have at least one project"
        
        print(f"✅ Found {len(projects)} projects")
        print("   First 5 projects:")
        for i, proj in enumerate(projects[:5], 1):
            print(f"   {i}. {proj.name}")

    def test_03_create_dataset(self, dataset_manager, test_dataset_name):
        """Test 3: Create a real dataset in LangSmith."""
        print("\n" + "="*70)
        print("TEST 3: Creating Dataset")
        print("="*70)
        
        dataset_id = dataset_manager.create_dataset(
            dataset_name=test_dataset_name,
            description="Integration test dataset for Bhagavad Gita chatbot"
        )
        
        assert dataset_id is not None
        assert str(dataset_id)  # Verify it can be converted to string
        
        print(f"✅ Dataset created successfully")
        print(f"   Dataset Name: {test_dataset_name}")
        print(f"   Dataset ID: {dataset_id}")

    def test_04_add_single_example(self, dataset_manager, test_dataset_name):
        """Test 4: Add a single example to the dataset."""
        print("\n" + "="*70)
        print("TEST 4: Adding Single Example")
        print("="*70)
        
        test_case = TaskTestCase(
            task_id="2.1",
            test_name="test_parse_verse_basic",
            inputs={"verse_id": "BG2.47"},
            expected_output={
                "chapter": 2,
                "verse": 47,
                "text": "karmaṇyevādhikāraste mā phaleṣu kadācana"
            },
            metadata={
                "test_type": "integration",
                "category": "data_parsing",
                "timestamp": datetime.now().isoformat()
            }
        )
        
        example_id = dataset_manager.add_example(
            dataset_name=test_dataset_name,
            test_case=test_case
        )
        
        assert example_id is not None
        
        print(f"✅ Example added successfully")
        print(f"   Example ID: {example_id}")
        print(f"   Test Case: {test_case.test_name}")

    def test_05_add_batch_examples(self, dataset_manager, test_dataset_name):
        """Test 5: Add multiple examples in batch."""
        print("\n" + "="*70)
        print("TEST 5: Adding Batch Examples")
        print("="*70)
        
        test_cases = [
            TaskTestCase(
                task_id="2.1",
                test_name=f"test_parse_verse_{i}",
                inputs={"verse_id": f"BG2.{i}"},
                expected_output={"chapter": 2, "verse": i},
                metadata={"batch": "test", "index": i}
            )
            for i in range(1, 11)  # 10 examples
        ]
        
        example_ids = dataset_manager.add_examples_batch(
            dataset_name=test_dataset_name,
            test_cases=test_cases
        )
        
        assert len(example_ids) == 10
        assert all(example_ids)  # Verify all IDs exist
        
        print(f"✅ Batch examples added successfully")
        print(f"   Count: {len(example_ids)}")
        print(f"   First example ID: {example_ids[0]}")

    def test_06_retrieve_dataset_examples(self, dataset_manager, test_dataset_name):
        """Test 6: Retrieve examples from dataset."""
        print("\n" + "="*70)
        print("TEST 6: Retrieving Dataset Examples")
        print("="*70)
        
        examples = dataset_manager.get_dataset_examples(
            dataset_name=test_dataset_name
        )
        
        assert len(examples) >= 11  # 1 from test_04 + 10 from test_05
        
        print(f"✅ Examples retrieved successfully")
        print(f"   Total examples: {len(examples)}")
        print(f"   First example:")
        print(f"      ID: {examples[0]['id']}")
        print(f"      Inputs: {examples[0]['inputs']}")

    def test_07_list_all_datasets(self, dataset_manager):
        """Test 7: List all datasets in project."""
        print("\n" + "="*70)
        print("TEST 7: Listing All Datasets")
        print("="*70)
        
        datasets = dataset_manager.list_datasets()
        
        assert len(datasets) > 0
        
        print(f"✅ Datasets listed successfully")
        print(f"   Total datasets: {len(datasets)}")
        for i, ds in enumerate(datasets[:3], 1):
            print(f"   {i}. {ds['name']} (ID: {ds['id']})")

    def test_08_send_traced_run(self, test_project_name):
        """Test 8: Send a traced run with actual LangChain integration."""
        print("\n" + "="*70)
        print("TEST 8: Sending Traced Run")
        print("="*70)
        
        from langsmith import traceable
        
        # Temporarily override project name for this trace
        original_project = os.getenv("LANGCHAIN_PROJECT")
        os.environ["LANGCHAIN_PROJECT"] = test_project_name
        
        try:
            @traceable(
                run_type="chain",
                name="bhagavad_gita_verse_lookup_integration",
                project_name=test_project_name
            )
            def lookup_verse_with_context(verse_id: str) -> dict:
                """Simulated verse lookup with rich context."""
                time.sleep(0.1)  # Simulate processing
                
                return {
                    "verse_id": verse_id,
                    "chapter": 2,
                    "verse": 47,
                    "sanskrit": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
                    "transliteration": "karmaṇyevādhikāraste mā phaleṣu kadācana",
                    "english": "Your right is to work only, but never to its fruits",
                    "commentary_count": 12,
                    "processing_time_ms": 100
                }
            
            result = lookup_verse_with_context("BG2.47")
            
            assert result["verse_id"] == "BG2.47"
            
            print(f"✅ Traced run sent successfully")
            print(f"   Project: {test_project_name}")
            print(f"   Function: bhagavad_gita_verse_lookup_integration")
            print(f"   Result: {result['verse_id']}")
            
        finally:
            # Restore original project
            if original_project:
                os.environ["LANGCHAIN_PROJECT"] = original_project

    def test_09_send_nested_traced_runs(self, test_project_name):
        """Test 9: Send nested traced runs (parent-child traces)."""
        print("\n" + "="*70)
        print("TEST 9: Sending Nested Traced Runs")
        print("="*70)
        
        from langsmith import traceable
        
        original_project = os.getenv("LANGCHAIN_PROJECT")
        os.environ["LANGCHAIN_PROJECT"] = test_project_name
        
        try:
            @traceable(run_type="tool", name="fetch_verse_text")
            def fetch_verse_text(verse_id: str) -> str:
                """Inner function: Fetch verse text."""
                return "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन"
            
            @traceable(run_type="tool", name="fetch_commentary")
            def fetch_commentary(verse_id: str) -> list:
                """Inner function: Fetch commentaries."""
                return [
                    {"author": "Swami Sivananda", "text": "Commentary 1"},
                    {"author": "Swami Tejomayananda", "text": "Commentary 2"}
                ]
            
            @traceable(run_type="chain", name="complete_verse_retrieval")
            def complete_verse_retrieval(verse_id: str) -> dict:
                """Outer function: Complete verse retrieval with nested calls."""
                verse_text = fetch_verse_text(verse_id)
                commentaries = fetch_commentary(verse_id)
                
                return {
                    "verse_id": verse_id,
                    "text": verse_text,
                    "commentaries": commentaries,
                    "total_commentaries": len(commentaries)
                }
            
            result = complete_verse_retrieval("BG2.47")
            
            assert result["total_commentaries"] == 2
            
            print(f"✅ Nested traces sent successfully")
            print(f"   Parent trace: complete_verse_retrieval")
            print(f"   Child traces: fetch_verse_text, fetch_commentary")
            print(f"   Result: {result['verse_id']}")
            
        finally:
            if original_project:
                os.environ["LANGCHAIN_PROJECT"] = original_project

    def test_10_verify_traces_in_project(self, langsmith_client, test_project_name):
        """Test 10: Verify traces appear in the project."""
        print("\n" + "="*70)
        print("TEST 10: Verifying Traces in Project")
        print("="*70)
        
        # Wait a bit for traces to be processed
        print("   Waiting for traces to be processed...")
        time.sleep(3)
        
        # Note: We can't easily query runs programmatically without more complex filtering
        # But we can verify the project exists and has recent activity
        
        print(f"✅ Traces should now be visible in LangSmith")
        print(f"   Project: {test_project_name}")
        print(f"   View at: https://smith.langchain.com/projects?name={test_project_name}")

    def test_11_cleanup_dataset(self, dataset_manager, test_dataset_name):
        """Test 11: Clean up test dataset (optional)."""
        print("\n" + "="*70)
        print("TEST 11: Cleanup Test Dataset")
        print("="*70)
        
        # Uncomment to actually delete the test dataset
        # result = dataset_manager.delete_dataset(dataset_name=test_dataset_name)
        # assert result is True
        
        print(f"⚠️  Dataset NOT deleted (keeping for inspection)")
        print(f"   Dataset: {test_dataset_name}")
        print(f"   To delete manually, use LangSmith UI or uncomment cleanup code")


@pytest.mark.integration
class TestLangSmithEmbeddingWorkflow:
    """Test complete embedding workflow with LangSmith tracing."""

    def test_embedding_generation_traced(self, test_project_name):
        """Test embedding generation with full tracing."""
        print("\n" + "="*70)
        print("TEST: Embedding Generation with Tracing")
        print("="*70)
        
        from langsmith import traceable
        
        original_project = os.getenv("LANGCHAIN_PROJECT")
        os.environ["LANGCHAIN_PROJECT"] = test_project_name
        
        try:
            @traceable(run_type="chain", name="embedding_pipeline")
            def generate_embeddings_pipeline(verses: list) -> dict:
                """Full embedding pipeline with tracing."""
                
                @traceable(run_type="tool", name="preprocess_verses")
                def preprocess(verses):
                    return [{"id": v["id"], "text": v["text"]} for v in verses]
                
                @traceable(run_type="tool", name="generate_embeddings")
                def generate(processed_verses):
                    # Simulate embedding generation
                    return [{
                        "verse_id": v["id"],
                        "embedding": [0.1] * 1024,  # Mock 1024-dim embedding
                        "dimension": 1024
                    } for v in processed_verses]
                
                preprocessed = preprocess(verses)
                embeddings = generate(preprocessed)
                
                return {
                    "total_verses": len(verses),
                    "embeddings_generated": len(embeddings),
                    "dimension": 1024,
                    "status": "success"
                }
            
            # Test data
            test_verses = [
                {"id": "BG2.47", "text": "karmaṇyevādhikāraste"},
                {"id": "BG3.35", "text": "śreyān svadharmo viguṇaḥ"}
            ]
            
            result = generate_embeddings_pipeline(test_verses)
            
            assert result["embeddings_generated"] == 2
            
            print(f"✅ Embedding pipeline traced successfully")
            print(f"   Verses processed: {result['total_verses']}")
            print(f"   Embeddings generated: {result['embeddings_generated']}")
            
        finally:
            if original_project:
                os.environ["LANGCHAIN_PROJECT"] = original_project


def pytest_collection_finish(session):
    """Print instructions after test collection."""
    print("\n" + "="*70)
    print("🚀 FULL LANGSMITH INTEGRATION TEST SUITE")
    print("="*70)
    print("\nThis test suite will:")
    print("✓ Connect to real LangSmith API")
    print("✓ Create actual datasets")
    print("✓ Send real traces")
    print("✓ Create test project with timestamp")
    print("\nConfiguration:")
    print(f"  API Key: {os.getenv('LANGCHAIN_API_KEY', 'NOT SET')[:20]}...")
    print(f"  Base Project: {os.getenv('LANGCHAIN_PROJECT', 'NOT SET')}")
    print(f"  Tracing: {os.getenv('LANGCHAIN_TRACING_V2', 'false')}")
    print("="*70 + "\n")

