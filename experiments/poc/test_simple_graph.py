"""Tests for simple_graph.py - TDD RED phase."""

import asyncio
import pytest
from simple_graph import SimpleState, node_a, node_b, create_simple_workflow


class TestSimpleState:
    """Test SimpleState TypedDict validation."""

    def test_should_have_required_keys_when_creating_state(self):
        """Verify SimpleState has all required keys."""
        state: SimpleState = {
            "query": "test query",
            "node_a_result": "",
            "node_b_result": "",
            "execution_time": 0.0,
        }
        assert "query" in state
        assert "node_a_result" in state
        assert "node_b_result" in state
        assert "execution_time" in state


class TestNodeA:
    """Test node_a processing logic."""

    @pytest.mark.asyncio
    async def test_should_return_processed_result_when_valid_state(self):
        """Node A should process query and return result."""
        state: SimpleState = {
            "query": "test query",
            "node_a_result": "",
            "node_b_result": "",
            "execution_time": 0.0,
        }

        result = await node_a(state)

        assert "node_a_result" in result
        assert "Processed: test query" == result["node_a_result"]

    @pytest.mark.asyncio
    async def test_should_raise_when_query_missing(self):
        """Node A should raise KeyError when query is missing."""
        invalid_state = {
            "node_a_result": "",
            "node_b_result": "",
            "execution_time": 0.0,
        }

        with pytest.raises(KeyError, match="query"):
            await node_a(invalid_state)  # type: ignore

    @pytest.mark.asyncio
    async def test_should_raise_when_query_empty(self):
        """Node A should raise ValueError when query is empty string."""
        state: SimpleState = {
            "query": "",
            "node_a_result": "",
            "node_b_result": "",
            "execution_time": 0.0,
        }

        with pytest.raises(ValueError, match="query cannot be empty"):
            await node_a(state)

    @pytest.mark.asyncio
    async def test_should_raise_when_query_not_string(self):
        """Node A should raise TypeError when query is not a string."""
        invalid_state = {
            "query": 123,  # Not a string
            "node_a_result": "",
            "node_b_result": "",
            "execution_time": 0.0,
        }

        with pytest.raises(TypeError, match="query must be a string"):
            await node_a(invalid_state)  # type: ignore


class TestNodeB:
    """Test node_b enhancement logic."""

    @pytest.mark.asyncio
    async def test_should_return_enhanced_result_when_valid_state(self):
        """Node B should enhance node_a_result."""
        state: SimpleState = {
            "query": "test query",
            "node_a_result": "Processed: test query",
            "node_b_result": "",
            "execution_time": 0.0,
        }

        result = await node_b(state)

        assert "node_b_result" in result
        assert "Enhanced: Processed: test query" == result["node_b_result"]

    @pytest.mark.asyncio
    async def test_should_raise_when_node_a_result_missing(self):
        """Node B should raise KeyError when node_a_result is missing."""
        invalid_state = {
            "query": "test",
            "node_b_result": "",
            "execution_time": 0.0,
        }

        with pytest.raises(KeyError, match="node_a_result"):
            await node_b(invalid_state)  # type: ignore

    @pytest.mark.asyncio
    async def test_should_raise_when_node_a_result_empty(self):
        """Node B should raise ValueError when node_a_result is empty."""
        state: SimpleState = {
            "query": "test",
            "node_a_result": "",
            "node_b_result": "",
            "execution_time": 0.0,
        }

        with pytest.raises(ValueError, match="node_a_result cannot be empty"):
            await node_b(state)


class TestWorkflow:
    """Test workflow compilation and execution."""

    def test_should_create_workflow_when_called(self):
        """Workflow should compile successfully."""
        workflow = create_simple_workflow()
        assert workflow is not None

    @pytest.mark.asyncio
    async def test_should_execute_workflow_when_valid_input(self):
        """Workflow should execute both nodes in sequence."""
        workflow = create_simple_workflow()

        input_state: SimpleState = {
            "query": "test query",
            "node_a_result": "",
            "node_b_result": "",
            "execution_time": 0.0,
        }

        result = await workflow.ainvoke(input_state)

        assert result["node_a_result"] == "Processed: test query"
        assert result["node_b_result"] == "Enhanced: Processed: test query"

    @pytest.mark.asyncio
    async def test_should_stream_events_when_using_astream(self):
        """Workflow should stream events for each node."""
        workflow = create_simple_workflow()

        input_state: SimpleState = {
            "query": "test query",
            "node_a_result": "",
            "node_b_result": "",
            "execution_time": 0.0,
        }

        events = []
        async for event in workflow.astream(input_state):
            events.append(event)

        assert len(events) == 2  # One event per node
        assert "node_a" in events[0]
        assert "node_b" in events[1]

    @pytest.mark.asyncio
    async def test_should_raise_when_input_state_invalid(self):
        """Workflow should raise error when input state is invalid."""
        workflow = create_simple_workflow()

        invalid_state = {"query": ""}  # Missing required fields and empty query

        with pytest.raises((ValueError, KeyError)):
            await workflow.ainvoke(invalid_state)  # type: ignore
