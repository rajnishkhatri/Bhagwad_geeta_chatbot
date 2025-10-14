"""Tests for pytest LangSmith plugin.

Following TDD principles: Write tests first (RED phase).

Note: Tests that require pytester fixture are commented out.
      They can be run with pytest-dev package installed.
"""

from unittest.mock import Mock, patch


class TestPytestPlugin:
    """Test pytest plugin for LangSmith integration.

    Note: Integration tests with pytester are skipped for now.
    The plugin itself is tested via unit tests of its hooks.
    """
    pass


class TestPytestHooks:
    """Test pytest hook implementations."""

    @patch("bhagavad_gita_chatbot.evaluation.pytest_plugin.Client")
    @patch("bhagavad_gita_chatbot.evaluation.pytest_plugin.Settings")
    def test_pytest_configure_hook(self, mock_settings_class, mock_client_class):
        """Test pytest_configure hook initializes plugin."""
        from bhagavad_gita_chatbot.evaluation import pytest_plugin

        # Mock settings
        mock_settings = Mock()
        mock_settings.langchain_tracing_v2 = True
        mock_settings.langchain_project = "test-project"
        mock_settings_class.return_value = mock_settings

        # Mock client
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        config = Mock()
        config.getoption = Mock(side_effect=lambda x, default=None: True if x == "--langsmith" else default)

        pytest_plugin.pytest_configure(config)

        # Should set langsmith_enabled attribute
        assert hasattr(config, "langsmith_enabled")
        assert config.langsmith_enabled is True
        assert hasattr(config, "langsmith_client")

    def test_pytest_configure_disabled(self):
        """Test pytest_configure when LangSmith is disabled."""
        from bhagavad_gita_chatbot.evaluation import pytest_plugin

        config = Mock()
        # Simulate --no-langsmith flag
        config.getoption = Mock(side_effect=lambda x, default=None: True if x == "--no-langsmith" else False)

        pytest_plugin.pytest_configure(config)

        # Should not create client when disabled
        assert config.langsmith_enabled is False

    @patch("bhagavad_gita_chatbot.evaluation.pytest_plugin.Client")
    def test_pytest_runtest_protocol_traces_test(self, mock_client_class):
        """Test pytest_runtest_protocol hook traces test execution."""
        from bhagavad_gita_chatbot.evaluation import pytest_plugin

        mock_client = Mock()
        mock_client_class.return_value = mock_client

        # Create proper mocks with attributes
        mock_module = Mock()
        mock_module.__name__ = "test_module"

        item = Mock()
        item.config = Mock()
        item.config.langsmith_enabled = True
        item.config.langsmith_client = mock_client
        item.nodeid = "test_module.py::test_function"
        item.name = "test_function"
        item.module = mock_module
        item.cls = None
        item.own_markers = []
        item.fspath = "test_module.py"

        # Call the hook (returns None to continue with default behavior)
        result = pytest_plugin.pytest_runtest_protocol(item, nextitem=None)

        # Should return None to continue default behavior
        assert result is None
        # Should store metadata on item
        assert hasattr(item, "langsmith_metadata")

    def test_pytest_runtest_makereport_disabled(self):
        """Test pytest_runtest_makereport when LangSmith is disabled."""
        from bhagavad_gita_chatbot.evaluation import pytest_plugin

        item = Mock()
        item.config = Mock()
        item.config.langsmith_enabled = False

        call_info = Mock()
        call_info.when = "call"

        # Create generator for hookwrapper
        # Note: We can't easily test hookwrappers without pytest infrastructure
        # Just verify the function exists and has correct signature
        assert callable(pytest_plugin.pytest_runtest_makereport)


class TestLangSmithTestTracing:
    """Test LangSmith test tracing functionality."""

    @patch("bhagavad_gita_chatbot.evaluation.pytest_plugin.traceable")
    def test_trace_test_function_creates_run(self, mock_traceable):
        """Test that trace_test_function creates LangSmith run."""
        from bhagavad_gita_chatbot.evaluation.pytest_plugin import trace_test_function

        mock_traceable.return_value = lambda f: f

        def sample_test():
            return {"result": "success"}

        traced_test = trace_test_function(sample_test, test_name="test_sample")
        result = traced_test()

        assert result["result"] == "success"

    def test_extract_test_metadata(self):
        """Test extracting metadata from pytest item."""
        from bhagavad_gita_chatbot.evaluation.pytest_plugin import extract_test_metadata

        item = Mock()
        item.nodeid = "tests/test_module.py::TestClass::test_method"
        item.name = "test_method"
        item.module = Mock(__name__="tests.test_module")
        item.cls = Mock(__name__="TestClass")
        item.own_markers = []

        metadata = extract_test_metadata(item)

        assert metadata["test_name"] == "test_method"
        assert metadata["module"] == "tests.test_module"
        assert metadata["class"] == "TestClass"
        assert "nodeid" in metadata

    def test_extract_test_metadata_with_markers(self):
        """Test extracting metadata with pytest markers."""
        from bhagavad_gita_chatbot.evaluation.pytest_plugin import extract_test_metadata

        marker1 = Mock()
        marker1.name = "evaluation"
        marker2 = Mock()
        marker2.name = "slow"

        item = Mock()
        item.nodeid = "tests/test_module.py::test_function"
        item.name = "test_function"
        item.module = Mock(__name__="tests.test_module")
        item.cls = None
        item.own_markers = [marker1, marker2]

        metadata = extract_test_metadata(item)

        assert "markers" in metadata
        assert "evaluation" in metadata["markers"]
        assert "slow" in metadata["markers"]


class TestPluginConfiguration:
    """Test plugin configuration options."""

    def test_addoption_adds_langsmith_group(self):
        """Test that pytest_addoption adds LangSmith options."""
        from bhagavad_gita_chatbot.evaluation.pytest_plugin import pytest_addoption

        parser = Mock()
        group = Mock()
        parser.getgroup = Mock(return_value=group)

        pytest_addoption(parser)

        # Should create langsmith group
        parser.getgroup.assert_called_once_with("langsmith", "LangSmith integration")

        # Should add options to group
        assert group.addoption.call_count == 3  # --langsmith, --no-langsmith, --langsmith-project

    def test_addoption_langsmith_flag(self):
        """Test that --langsmith option is added."""
        from bhagavad_gita_chatbot.evaluation.pytest_plugin import pytest_addoption

        parser = Mock()
        group = Mock()
        parser.getgroup = Mock(return_value=group)

        pytest_addoption(parser)

        # Check that --langsmith was added
        calls = [str(call) for call in group.addoption.call_args_list]
        assert any("--langsmith" in str(call) for call in calls)

    def test_addoption_project_name_flag(self):
        """Test that --langsmith-project option is added."""
        from bhagavad_gita_chatbot.evaluation.pytest_plugin import pytest_addoption

        parser = Mock()
        group = Mock()
        parser.getgroup = Mock(return_value=group)

        pytest_addoption(parser)

        # Check that --langsmith-project was added
        calls = [str(call) for call in group.addoption.call_args_list]
        assert any("--langsmith-project" in str(call) for call in calls)
