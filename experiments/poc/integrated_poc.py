"""Integrated POC: LangGraph + Chainlit with Defensive Coding."""

import asyncio
import json
import logging
import time
from typing import Any

import chainlit as cl
from simple_graph import create_simple_workflow

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StreamAdapter:
    """Adapts LangGraph events to Chainlit steps with defensive coding."""

    def __init__(self) -> None:
        """Initialize stream adapter."""
        self.steps: dict[str, cl.Step] = {}
        self.start_time: float = time.time()

    async def initialize_steps(self) -> None:
        """Create Chainlit steps for workflow nodes.

        Raises:
            RuntimeError: If step creation fails
        """
        try:
            step_a = cl.Step(name="🔵 Node A (Processing)", type="tool")
            step_a.input = "Waiting to execute..."
            await step_a.send()

            step_b = cl.Step(name="🟢 Node B (Enhancing)", type="tool")
            step_b.input = "Waiting to execute..."
            await step_b.send()

            self.steps = {"node_a": step_a, "node_b": step_b}
            logger.info("Chainlit steps initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize steps: {e}")
            raise RuntimeError(f"Step initialization failed: {e}") from e

    async def handle_event(self, event: dict[str, Any]) -> None:
        """Handle LangGraph event and update Chainlit step.

        Args:
            event: LangGraph event dictionary {node_name: {output}}

        Raises:
            TypeError: If event is None or not a dict
            ValueError: If event is empty
        """
        # Defensive: Check None first
        if event is None:
            raise TypeError("event cannot be None")

        # Defensive: Validate event is dict
        if not isinstance(event, dict):
            raise TypeError(f"event must be a dict, got {type(event).__name__}")

        # Defensive: Validate event is not empty
        if not event:
            raise ValueError("event cannot be empty")

        # LangGraph event format: {"node_name": {"key": "value"}}
        for node_name, output in event.items():
            # Defensive: Validate output is dict
            if not isinstance(output, dict):
                logger.warning(
                    f"Output for node {node_name} is not dict, got {type(output).__name__}"
                )
                continue

            if node_name in self.steps:
                try:
                    step = self.steps[node_name]
                    elapsed = time.time() - self.start_time

                    # Format output (defensive: raise on json serialization errors)
                    try:
                        output_str = json.dumps(output, indent=2)
                    except (TypeError, ValueError) as e:
                        logger.error(f"Failed to serialize output for node {node_name}: {e}")
                        raise TypeError(f"Output for node {node_name} is not JSON serializable: {e}") from e

                    # Update step
                    step.output = (
                        f"```json\n{output_str}\n```\n\n⏱️ Elapsed: {elapsed:.2f}s"
                    )
                    await step.update()
                    logger.debug(f"Updated step {node_name} at {elapsed:.2f}s")
                except Exception as e:
                    logger.error(f"Failed to update step {node_name}: {e}")
                    # Continue processing other events
                    continue
            else:
                logger.warning(f"Unknown node in event: {node_name}")


@cl.on_chat_start
async def on_chat_start():
    """Initialize POC session."""
    await cl.Message(
        content="# 🧪 LangGraph + Chainlit Integration POC\n\n"
        "Testing streaming integration between LangGraph workflow and Chainlit UI.\n\n"
        "**What this tests:**\n"
        "- LangGraph workflow execution\n"
        "- Event streaming (astream)\n"
        "- Real-time Chainlit step updates\n"
        "- Latency overhead measurement\n\n"
        "**Send any message to trigger the workflow!**"
    ).send()


@cl.on_message
async def on_message(message: cl.Message) -> None:
    """Execute workflow with streaming and defensive error handling.

    Args:
        message: Chainlit message from user
    """
    # Defensive: Validate message content
    if not message or not message.content:
        logger.warning("Received empty message")
        await cl.Message(
            content="⚠️ Please enter a valid query.", author="system"
        ).send()
        return

    # Defensive: Sanitize input (strip whitespace)
    query = message.content.strip()
    if not query:
        await cl.Message(
            content="⚠️ Query cannot be empty.", author="system"
        ).send()
        return

    logger.info(f"Processing query: {query[:50]}...")

    try:
        # Create workflow
        workflow = create_simple_workflow()
    except Exception as e:
        logger.error(f"Failed to create workflow: {e}")
        await cl.Message(
            content=f"❌ **Workflow Error**: Failed to initialize workflow: {e}",
            author="system",
        ).send()
        return

    try:
        # Create stream adapter
        adapter = StreamAdapter()
        await adapter.initialize_steps()
    except RuntimeError as e:
        logger.error(f"Failed to initialize adapter: {e}")
        await cl.Message(
            content=f"❌ **Initialization Error**: {e}", author="system"
        ).send()
        return

    # Show status
    status_msg = await cl.Message(
        content="⚙️ Executing workflow...", author="system"
    ).send()

    # Prepare input
    input_state = {
        "query": query,
        "node_a_result": "",
        "node_b_result": "",
        "execution_time": 0,
    }

    # Execute with streaming
    start_time = time.time()
    final_state: dict[str, Any] = {}

    try:
        async for event in workflow.astream(input_state):
            # Defensive: Validate event
            if event is None:
                logger.warning("Received None event, skipping")
                continue

            await adapter.handle_event(event)

            # Accumulate state
            for _node_name, output in event.items():
                if isinstance(output, dict):
                    final_state.update(output)

    except asyncio.CancelledError:
        logger.info("Workflow execution cancelled")
        await cl.Message(
            content="⚠️ **Cancelled**: Workflow execution was cancelled.",
            author="system",
        ).send()
        return
    except Exception as e:
        logger.error(f"Workflow execution error: {e}", exc_info=True)
        await cl.Message(
            content=f"❌ **Execution Error**: {str(e)}\n\n"
            f"Please check the logs for details.",
            author="system",
        ).send()
        return

    total_time = time.time() - start_time

    # Update status
    status_msg.content = f"✅ Workflow completed in {total_time:.2f}s"
    try:
        await status_msg.update()
    except Exception as e:
        logger.warning(f"Failed to update status message: {e}")

    # Extract results (defensive: use .get() with defaults)
    node_a_result = final_state.get("node_a_result", "N/A")
    node_b_result = final_state.get("node_b_result", "N/A")

    # Calculate overhead
    expected_time = 1.0  # 0.5s per node
    overhead_ms = (total_time - expected_time) * 1000
    overhead_status = "✅" if overhead_ms < 100 else "❌"

    # Send final result
    try:
        await cl.Message(
            content=f"# ✅ Workflow Completed\n\n"
            f"**Your Query**: {query}\n\n"
            f"**Node A Result**: {node_a_result}\n\n"
            f"**Node B Result**: {node_b_result}\n\n"
            f"---\n\n"
            f"**Performance**:\n"
            f"- Total Time: {total_time:.2f}s\n"
            f"- Expected: ~{expected_time:.1f}s (0.5s per node)\n"
            f"- Overhead: {overhead_ms:.0f}ms\n"
            f"- Target: <100ms overhead {overhead_status}"
        ).send()
        logger.info(f"Query completed in {total_time:.2f}s (overhead: {overhead_ms:.0f}ms)")
    except Exception as e:
        logger.error(f"Failed to send final result: {e}")


if __name__ == "__main__":
    # Run with: chainlit run integrated_poc.py
    pass
