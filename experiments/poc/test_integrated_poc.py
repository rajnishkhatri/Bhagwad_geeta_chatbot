"""Tests for integrated_poc.py - TDD RED phase."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from integrated_poc import StreamAdapter


class TestStreamAdapterInit:
    """Test StreamAdapter initialization."""

    def test_should_initialize_empty_steps_when_created(self):
        """StreamAdapter should start with empty steps dict."""
        adapter = StreamAdapter()
        assert adapter.steps == {}

    def test_should_initialize_start_time_when_created(self):
        """StreamAdapter should record start time."""
        adapter = StreamAdapter()
        assert adapter.start_time is not None
        assert isinstance(adapter.start_time, float)


class TestStreamAdapterInitializeSteps:
    """Test step initialization."""

    @pytest.mark.asyncio
    async def test_should_raise_when_chainlit_not_available(self):
        """initialize_steps should wrap Chainlit errors in RuntimeError (defensive)."""
        adapter = StreamAdapter()

        with patch("chainlit.Step", side_effect=ImportError("Chainlit not found")):
            with pytest.raises(RuntimeError, match="Step initialization failed"):
                await adapter.initialize_steps()

    @pytest.mark.asyncio
    async def test_should_create_steps_for_all_nodes(self):
        """initialize_steps should create steps for node_a and node_b."""
        adapter = StreamAdapter()

        mock_step_a = AsyncMock()
        mock_step_b = AsyncMock()

        with patch("chainlit.Step", side_effect=[mock_step_a, mock_step_b]):
            await adapter.initialize_steps()

            assert "node_a" in adapter.steps
            assert "node_b" in adapter.steps
            assert adapter.steps["node_a"] == mock_step_a
            assert adapter.steps["node_b"] == mock_step_b


class TestStreamAdapterHandleEvent:
    """Test event handling."""

    @pytest.mark.asyncio
    async def test_should_raise_when_event_none(self):
        """handle_event should raise TypeError for None event."""
        adapter = StreamAdapter()

        with pytest.raises(TypeError, match="event cannot be None"):
            await adapter.handle_event(None)  # type: ignore

    @pytest.mark.asyncio
    async def test_should_raise_when_event_not_dict(self):
        """handle_event should raise TypeError for non-dict event."""
        adapter = StreamAdapter()

        with pytest.raises(TypeError, match="event must be a dict"):
            await adapter.handle_event("invalid")  # type: ignore

    @pytest.mark.asyncio
    async def test_should_raise_when_event_empty(self):
        """handle_event should raise ValueError for empty event."""
        adapter = StreamAdapter()

        with pytest.raises(ValueError, match="event cannot be empty"):
            await adapter.handle_event({})

    @pytest.mark.asyncio
    async def test_should_skip_unknown_nodes(self):
        """handle_event should silently skip nodes not in steps dict."""
        adapter = StreamAdapter()
        adapter.steps = {"node_a": AsyncMock()}

        event = {"node_c": {"result": "unknown node"}}

        # Should not raise
        await adapter.handle_event(event)

    @pytest.mark.asyncio
    async def test_should_update_step_when_node_known(self):
        """handle_event should update step output for known nodes."""
        adapter = StreamAdapter()
        mock_step = AsyncMock()
        mock_step.output = ""
        adapter.steps = {"node_a": mock_step}

        event = {"node_a": {"node_a_result": "test result"}}

        await adapter.handle_event(event)

        # Verify step was updated
        mock_step.update.assert_called_once()
        assert mock_step.output != ""  # Should have JSON output

    @pytest.mark.asyncio
    async def test_should_handle_multiple_nodes_in_event(self):
        """handle_event should process multiple nodes in single event."""
        adapter = StreamAdapter()
        mock_step_a = AsyncMock()
        mock_step_b = AsyncMock()
        adapter.steps = {"node_a": mock_step_a, "node_b": mock_step_b}

        event = {
            "node_a": {"node_a_result": "result a"},
            "node_b": {"node_b_result": "result b"},
        }

        await adapter.handle_event(event)

        mock_step_a.update.assert_called_once()
        mock_step_b.update.assert_called_once()


class TestStreamAdapterElapsedTime:
    """Test elapsed time calculation."""

    @pytest.mark.asyncio
    async def test_should_include_elapsed_time_in_output(self):
        """handle_event should include elapsed time in step output."""
        adapter = StreamAdapter()
        mock_step = AsyncMock()
        mock_step.output = ""
        adapter.steps = {"node_a": mock_step}

        event = {"node_a": {"node_a_result": "test"}}

        await adapter.handle_event(event)

        # Check that elapsed time is in output
        assert "Elapsed:" in mock_step.output or "⏱️" in mock_step.output


class TestStreamAdapterOutputFormat:
    """Test output formatting."""

    @pytest.mark.asyncio
    async def test_should_log_and_continue_when_output_not_json_serializable(self):
        """handle_event should log error and continue for non-serializable output (defensive)."""
        adapter = StreamAdapter()
        mock_step = AsyncMock()
        adapter.steps = {"node_a": mock_step}

        # Create non-serializable event
        class NonSerializable:
            pass

        event = {"node_a": {"result": NonSerializable()}}

        # Should NOT raise exception (defensive: log and continue)
        await adapter.handle_event(event)

        # Verify step was NOT updated (because serialization failed)
        mock_step.update.assert_not_called()

    @pytest.mark.asyncio
    async def test_should_format_output_as_json(self):
        """handle_event should format output as JSON code block."""
        adapter = StreamAdapter()
        mock_step = AsyncMock()
        mock_step.output = ""
        adapter.steps = {"node_a": mock_step}

        event = {"node_a": {"node_a_result": "test"}}

        await adapter.handle_event(event)

        # Check JSON code block format
        assert "```json" in mock_step.output or "json" in mock_step.output.lower()


class TestStreamAdapterValidation:
    """Test defensive validation."""

    def test_should_validate_steps_dict_type(self):
        """steps should be a dict."""
        adapter = StreamAdapter()
        assert isinstance(adapter.steps, dict)

    def test_should_validate_start_time_type(self):
        """start_time should be a float."""
        adapter = StreamAdapter()
        assert isinstance(adapter.start_time, float)

    @pytest.mark.asyncio
    async def test_should_validate_initialized_before_handle(self):
        """handle_event should check if steps are initialized."""
        adapter = StreamAdapter()
        # Don't initialize steps

        event = {"node_a": {"result": "test"}}

        # Should handle gracefully or raise descriptive error
        # (Implementation can choose to skip or raise)
        try:
            await adapter.handle_event(event)
        except RuntimeError as e:
            assert "not initialized" in str(e).lower()
