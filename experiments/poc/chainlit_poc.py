"""Chainlit POC for testing step visualization with defensive coding."""

import asyncio
import logging
from typing import NoReturn
import chainlit as cl

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@cl.on_chat_start
async def on_chat_start() -> None:
    """Initialize chat session with welcome message.

    Raises:
        RuntimeError: If message fails to send
    """
    try:
        await cl.Message(
            content="# Chainlit POC\n\n"
            "Testing step visualization.\n\n"
            "Send any message to trigger workflow simulation."
        ).send()
        logger.info("Chat session started successfully")
    except Exception as e:
        logger.error(f"Failed to start chat session: {e}")
        raise RuntimeError(f"Chat start failed: {e}") from e


@cl.on_message
async def on_message(message: cl.Message) -> None:
    """Handle incoming message with simulated workflow steps.

    Args:
        message: Chainlit message object containing user input

    Raises:
        TypeError: If message is None or not a Message object
        RuntimeError: If step creation or update fails
    """
    # Defensive: Validate message
    if message is None:
        raise TypeError("message cannot be None")

    # Defensive: Check message has required attributes (duck typing)
    if not hasattr(message, "content"):
        raise TypeError("message must have 'content' attribute")

    # Defensive: Get content safely
    content = message.content if message.content else ""

    try:
        # Create steps
        step_a = cl.Step(name="🔵 Step A", type="tool")
        step_b = cl.Step(name="🟢 Step B", type="tool")

        # Send steps (show as pending)
        await step_a.send()
        await step_b.send()
        logger.info("Created and sent 2 workflow steps")

        # Simulate Step A execution
        step_a.input = f"Input: {content}"
        await step_a.update()

        await asyncio.sleep(0.5)  # Simulate work

        step_a.output = "✅ Step A completed successfully"
        await step_a.update()
        logger.info("Step A completed")

        # Simulate Step B execution
        step_b.input = "Input: Result from Step A"
        await step_b.update()

        await asyncio.sleep(0.5)  # Simulate work

        step_b.output = "✅ Step B completed successfully"
        await step_b.update()
        logger.info("Step B completed")

        # Send final response
        await cl.Message(
            content=f"✅ **Workflow Completed**\n\n"
            f"Your query: **{content}**\n\n"
            f"Both steps executed successfully!"
        ).send()
        logger.info("Final message sent successfully")

    except (AttributeError, RuntimeError) as e:
        logger.error(f"Failed to process message: {e}")
        raise RuntimeError(f"Message processing failed: {e}") from e


if __name__ == "__main__":
    # Run with: chainlit run chainlit_poc.py
    pass
