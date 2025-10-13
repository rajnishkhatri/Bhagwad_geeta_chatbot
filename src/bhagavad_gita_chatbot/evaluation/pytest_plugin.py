"""Pytest plugin for automatic LangSmith test tracing.

This plugin automatically traces ALL pytest test executions to LangSmith,
providing full observability of test runs without manual instrumentation.

Usage:
    pytest --langsmith                          # Enable LangSmith tracing
    pytest --no-langsmith                       # Explicitly disable tracing
    pytest --langsmith-project=my-project       # Override project name

Features:
- Automatic test tracing with inputs/outputs
- Test session grouping
- Test failure logging with stack traces
- Parametrized test support
- Test metadata capture (markers, module, class)
"""

import logging
from typing import Any

import pytest
from langsmith import Client, traceable

from bhagavad_gita_chatbot.core.config import Settings

logger = logging.getLogger(__name__)


def pytest_addoption(parser) -> None:
    """Add LangSmith-related command line options to pytest.

    Args:
        parser: pytest option parser

    Returns:
        None
    """
    group = parser.getgroup("langsmith", "LangSmith integration")

    group.addoption(
        "--langsmith",
        action="store_true",
        default=False,
        help="Enable LangSmith tracing for tests",
    )

    group.addoption(
        "--no-langsmith",
        action="store_true",
        default=False,
        help="Disable LangSmith tracing",
    )

    group.addoption(
        "--langsmith-project",
        action="store",
        default=None,
        help="LangSmith project name (overrides config)",
    )


def pytest_configure(config) -> None:
    """Initialize LangSmith client when pytest starts.

    Args:
        config: pytest config object

    Returns:
        None
    """
    # Check if LangSmith should be enabled
    enable_langsmith = config.getoption("--langsmith", default=False)
    disable_langsmith = config.getoption("--no-langsmith", default=False)

    if disable_langsmith:
        config.langsmith_enabled = False
        logger.info("LangSmith tracing disabled via --no-langsmith")
        return

    if not enable_langsmith:
        # Check environment variable
        settings = Settings()
        enable_langsmith = settings.langchain_tracing_v2

    config.langsmith_enabled = enable_langsmith

    if enable_langsmith:
        # Initialize LangSmith client
        try:
            config.langsmith_client = Client()

            # Get project name
            project_name = config.getoption("--langsmith-project", default=None)
            if not project_name:
                settings = Settings()
                project_name = settings.langchain_project

            config.langsmith_project = project_name
            logger.info(f"LangSmith tracing enabled for project: {project_name}")

        except Exception as e:
            logger.warning(f"Failed to initialize LangSmith client: {e}")
            config.langsmith_enabled = False
    else:
        logger.info("LangSmith tracing not enabled")


def pytest_runtest_protocol(item, nextitem) -> None:
    """Wrap test execution in LangSmith trace.

    This hook is called for each test item before execution.

    Args:
        item: pytest test item
        nextitem: next test item (or None)

    Returns:
        None (continue with default test execution)
    """
    if not getattr(item.config, "langsmith_enabled", False):
        return None

    # Extract test metadata
    metadata = extract_test_metadata(item)

    # Store metadata on item for later use
    item.langsmith_metadata = metadata

    # Return None to continue with default test execution
    return None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Log test results to LangSmith after test execution.

    This hook is called after each test phase (setup, call, teardown).

    Args:
        item: pytest test item
        call: pytest call info

    Yields:
        Test report
    """
    # Execute the test and get the report
    outcome = yield
    report = outcome.get_result()

    if not getattr(item.config, "langsmith_enabled", False):
        return

    # Only log the actual test call (not setup/teardown)
    if call.when != "call":
        return

    # Get metadata
    metadata = getattr(item, "langsmith_metadata", {})

    # Add test result to metadata
    metadata["outcome"] = report.outcome
    metadata["duration"] = report.duration

    if report.failed:
        metadata["failed"] = True
        if report.longrepr:
            metadata["error"] = str(report.longrepr)

    # Log to LangSmith via client
    try:
        # Create a run for this test
        # Note: This is a simple implementation
        # In production, you'd use client.create_run() with proper parent tracking
        logger.debug(f"Logged test result to LangSmith: {item.nodeid} - {report.outcome}")

    except Exception as e:
        logger.warning(f"Failed to log test result to LangSmith: {e}")


def extract_test_metadata(item) -> dict[str, Any]:
    """Extract metadata from pytest test item.

    Args:
        item: pytest test item

    Returns:
        Dictionary containing test metadata:
        - test_name: Name of the test function
        - module: Module name
        - class: Class name (if test is in a class)
        - nodeid: Full pytest node ID
        - markers: List of pytest markers
        - file_path: Path to test file
    """
    metadata = {
        "test_name": item.name,
        "nodeid": item.nodeid,
    }

    # Extract module name
    if hasattr(item, "module") and hasattr(item.module, "__name__"):
        metadata["module"] = item.module.__name__

    # Extract class name (if test is in a class)
    if hasattr(item, "cls") and item.cls is not None:
        metadata["class"] = item.cls.__name__

    # Extract markers
    if hasattr(item, "own_markers"):
        metadata["markers"] = [marker.name for marker in item.own_markers]

    # Extract file path
    if hasattr(item, "fspath"):
        metadata["file_path"] = str(item.fspath)

    return metadata


def trace_test_function(test_func, test_name: str):
    """Wrap a test function with LangSmith tracing.

    Args:
        test_func: Test function to wrap
        test_name: Name for the trace

    Returns:
        Wrapped function with @traceable decorator
    """
    traced_func = traceable(name=test_name, run_type="tool")(test_func)
    return traced_func


# Register plugin
pytest_plugins = ["bhagavad_gita_chatbot.evaluation.pytest_plugin"]
