"""Chainlit application for Bhagavad Gita Chatbot.

This is a development testing interface for visualizing and debugging
the LangGraph multi-agent workflow. Not intended for production use.
"""

import os
from typing import Optional

import chainlit as cl
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


@cl.on_chat_start
async def on_chat_start() -> None:
    """Initialize chat session when user connects.

    Sets up session state and displays welcome message with disclaimer.
    """
    # Initialize session state
    cl.user_session.set("message_count", 0)
    cl.user_session.set("session_id", cl.user_session.get("id"))

    # Display welcome message
    welcome_message = """# 🕉️ Bhagavad Gita Chatbot - Development Testing Interface

**⚠️ NOTICE: This is a development testing interface. Not production-ready.**

Welcome! This interface allows you to interact with the Bhagavad Gita Chatbot
and visualize the multi-agent workflow in real-time.

**Available Features:**
- Real-time message streaming
- Agent execution visualization
- Source citations and verse references
- Language support: English and Hindi

**How to use:**
- Type your question about the Bhagavad Gita
- Watch as different agents process your query
- View retrieved verses and commentaries
- See validation results and faithfulness checks

Ask me anything about the Bhagavad Gita!
"""
    await cl.Message(content=welcome_message).send()


@cl.on_message
async def on_message(message: cl.Message) -> None:
    """Handle incoming user messages.

    Args:
        message: The incoming message from the user.
    """
    # Increment message count
    message_count = cl.user_session.get("message_count", 0)
    cl.user_session.set("message_count", message_count + 1)

    # Get user query
    user_query = message.content

    # Placeholder response - will be replaced with actual agent workflow
    response = f"""Thank you for your question: "{user_query}"

**🔧 Development Mode Notice:**
The actual agent workflow is not yet implemented. This is a placeholder response
to validate the Chainlit setup.

**Next Steps:**
- Connect LangGraph multi-agent workflow
- Implement agent visualization
- Add real-time streaming from agents
- Display retrieved verses and commentaries

Stay tuned!"""

    # Send response with streaming
    await cl.Message(content=response).send()


@cl.on_chat_end
async def on_chat_end() -> None:
    """Clean up when chat session ends."""
    message_count = cl.user_session.get("message_count", 0)
    print(f"Chat session ended. Total messages: {message_count}")


@cl.on_settings_update
async def on_settings_update(settings: dict) -> None:
    """Handle settings updates.

    Args:
        settings: Updated settings from the user.
    """
    print(f"Settings updated: {settings}")


# Environment flag to enable/disable Chainlit in production
def is_chainlit_enabled() -> bool:
    """Check if Chainlit UI is enabled via environment variable.

    Returns:
        True if Chainlit is enabled, False otherwise.
    """
    return os.getenv("ENABLE_CHAINLIT", "true").lower() in ("true", "1", "yes")


if __name__ == "__main__":
    # This file is run by the Chainlit CLI: `chainlit run app.py`
    print("Starting Chainlit development interface...")
    print(f"Chainlit enabled: {is_chainlit_enabled()}")
