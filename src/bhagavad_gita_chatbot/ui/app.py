"""Chainlit application for Bhagavad Gita Chatbot.

This is a development testing interface for visualizing and debugging
the LangGraph multi-agent workflow. Not intended for production use.
"""

import os

import chainlit as cl
from dotenv import load_dotenv

from bhagavad_gita_chatbot.core.config import get_settings
from bhagavad_gita_chatbot.ui.workflow import (
    aggregate_session_metrics,
    calculate_similarity_stats,
    calculate_source_counts,
    calculate_total_tokens,
    format_dashboard_message,
    format_similarity_score,
    run_mock_workflow,
    run_real_workflow,
)

# Load environment variables
load_dotenv()

# Load settings
settings = get_settings()


@cl.on_chat_start
async def on_chat_start() -> None:
    """Initialize chat session when user connects.

    Sets up session state and displays welcome message with disclaimer.
    """
    # Initialize session state
    cl.user_session.set("message_count", 0)
    cl.user_session.set("session_id", cl.user_session.get("id"))
    cl.user_session.set("query_history", [])  # Track queries for cache simulation
    cl.user_session.set("session_data", [])  # Track all query states for dashboard

    # Display welcome message with workflow mode
    mode_description = (
        "**Mock Agents** (UI testing with simulated responses)"
        if settings.workflow_mode == "mock"
        else "**Real LangGraph Workflow** (production agents)"
    )

    welcome_message = f"""# 🕉️ Bhagavad Gita Chatbot - Development Testing Interface

**⚠️ NOTICE: This is a development testing interface. Not production-ready.**

**Workflow Mode**: {mode_description}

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

    # Create initial dashboard
    initial_metrics = aggregate_session_metrics([])
    dashboard_content = format_dashboard_message(initial_metrics)

    dashboard_msg = await cl.Message(content=dashboard_content).send()
    cl.user_session.set("dashboard_message_id", dashboard_msg.id)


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

    # Run workflow based on mode
    try:
        if settings.workflow_mode == "mock":
            state = await run_mock_workflow(user_query)
        else:  # "real"
            state = await run_real_workflow(user_query)

        # Build final response with agent execution results
        response_parts = [
            f'# 📖 Response to: "{user_query}"\n',
            state.get("response_text", "No response generated."),
        ]

        # Add metadata section
        response_parts.append("\n\n---\n")
        response_parts.append("### 📊 Execution Metadata\n")
        response_parts.append(f"- **Total Time**: {state.get('total_time', 0):.2f}s\n")
        response_parts.append(f"- **Query Type**: {state.get('query_type', 'unknown')}\n")
        response_parts.append(f"- **Verses Retrieved**: {state.get('verse_count', 0)}\n")

        # Add source counts breakdown
        retrieved_verses = state.get("retrieved_verses", [])
        if retrieved_verses:
            source_counts = calculate_source_counts(retrieved_verses)
            response_parts.append(f"  - **Unique Verses**: {source_counts['unique_verses']}\n")
            response_parts.append(f"  - **Total Chunks**: {source_counts['total_chunks']}\n")

            # Display author breakdown
            if source_counts["by_author"]:
                author_list = [f"{count} from {author}" for author, count in source_counts["by_author"].items()]
                response_parts.append(f"  - **Commentaries**: {', '.join(author_list)}\n")

        response_parts.append(f"- **Faithfulness Score**: {state.get('confidence_score', 0):.0%}\n")

        # Add performance breakdown if available
        if state.get("_metrics") and state["_metrics"].get("timing"):
            timing = state["_metrics"]["timing"]
            response_parts.append("\n### ⏱️ Performance Breakdown\n")
            response_parts.append(f"- **Classifier**: {timing.get('classifier', 0):.2f}s\n")
            response_parts.append(f"- **Router**: {timing.get('router', 0):.2f}s\n")
            response_parts.append(f"- **Retrieval**: {timing.get('retrieval', 0):.2f}s\n")
            response_parts.append(f"- **Synthesis**: {timing.get('synthesis', 0):.2f}s\n")
            response_parts.append(f"- **Validator**: {timing.get('validator', 0):.2f}s\n")

        # Add confidence scores section
        response_parts.append("\n### 🎯 Confidence Scores\n")
        response_parts.append(f"- **Classification**: {state.get('classification_confidence', 0):.0%}\n")
        response_parts.append(f"- **Retrieval**: {state.get('retrieval_confidence', 0):.0%}\n")
        response_parts.append(f"- **Synthesis**: {state.get('synthesis_confidence', 0):.0%}\n")
        response_parts.append(f"- **Validation**: {state.get('confidence_score', 0):.0%}\n")

        # Add similarity scores if verses retrieved
        if retrieved_verses:
            sim_stats = calculate_similarity_stats(retrieved_verses)
            response_parts.append("\n**Similarity Scores**:\n")
            response_parts.append(f"- **Average**: {format_similarity_score(sim_stats['avg'])}\n")
            response_parts.append(
                f"- **Range**: {format_similarity_score(sim_stats['min'])} - {format_similarity_score(sim_stats['max'])}\n"
            )
            response_parts.append(
                f"- **High Confidence**: {sim_stats['high_confidence_count']}/{len(retrieved_verses)} verses\n"
            )

        # Add token usage section
        if state.get("_metrics") and state["_metrics"].get("tokens"):
            tokens = state["_metrics"]["tokens"]
            total = calculate_total_tokens(tokens)

            response_parts.append("\n### 🪙 Token Usage\n")
            response_parts.append(
                f"- **Total**: {total['prompt'] + total['completion']:,} tokens "
                f"(Prompt: {total['prompt']:,}, Completion: {total['completion']:,})\n"
            )

            # Breakdown by agent
            if "classifier" in tokens:
                t = tokens["classifier"]
                response_parts.append(f"- **Classifier**: {t['prompt'] + t['completion']} tokens\n")
            if "synthesis" in tokens:
                t = tokens["synthesis"]
                response_parts.append(f"- **Synthesis**: {t['prompt'] + t['completion']} tokens\n")
            if "validator" in tokens:
                t = tokens["validator"]
                response_parts.append(f"- **Validator**: {t['prompt'] + t['completion']} tokens\n")

        # Add cache performance section
        if state.get("_metrics") and state["_metrics"].get("cache"):
            cache = state["_metrics"]["cache"]

            response_parts.append("\n### 💾 Cache Performance\n")

            # Embedding cache
            embedding_status = cache.get("embedding_cache_status", "unknown")
            embedding_icon = "✅ Hit" if embedding_status == "hit" else "❌ Miss"
            response_parts.append(f"- **Embedding Cache**: {embedding_icon}\n")

            # Response cache
            response_status = cache.get("response_cache_status", "unknown")
            response_icon = "✅ Hit" if response_status == "hit" else "❌ Miss"
            response_parts.append(f"- **Response Cache**: {response_icon}\n")

            # Session statistics
            query_history = cl.user_session.get("query_history", [])
            total_queries = len(query_history)
            if total_queries > 0:
                response_parts.append(f"- **Session Queries**: {total_queries}\n")

        if state.get("citations"):
            response_parts.append(f"\n**Citations**: {', '.join(state['citations'])}\n")

        response_parts.append("\n*💡 Tip: Check the step details above to see how each agent processed your query.*")

        final_response = "".join(response_parts)

        # Send response
        await cl.Message(content=final_response).send()

        # Store state in session data for aggregation
        session_data = cl.user_session.get("session_data", [])
        session_data.append(state)
        cl.user_session.set("session_data", session_data)

        # Update dashboard with latest metrics
        session_metrics = aggregate_session_metrics(session_data)

        # Prepare last query metrics
        last_query_metrics = {
            "total_time": state.get("total_time", 0),
            "tokens": 0,
            "cache": state.get("_metrics", {}).get("cache", {}),
        }

        if state.get("_metrics") and state["_metrics"].get("tokens"):
            token_total = calculate_total_tokens(state["_metrics"]["tokens"])
            last_query_metrics["tokens"] = token_total["prompt"] + token_total["completion"]

        dashboard_content = format_dashboard_message(session_metrics, last_query_metrics)

        # Update existing dashboard message
        dashboard_msg_id = cl.user_session.get("dashboard_message_id")
        if dashboard_msg_id:
            # Update the dashboard message with new content
            await cl.Message(content=dashboard_content, id=dashboard_msg_id).update()

    except Exception as e:
        # Error handling
        error_response = f"""❌ **Error processing query**

An error occurred while processing your query: {str(e)}

Please try again or rephrase your question."""
        await cl.Message(content=error_response).send()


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
