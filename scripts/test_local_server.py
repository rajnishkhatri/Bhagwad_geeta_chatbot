#!/usr/bin/env python3
"""Test LangGraph local server with sample queries.

This script tests the local LangGraph Platform server by sending
queries through the SDK and inspecting the responses.

Usage:
    uv run python scripts/test_local_server.py
"""

import asyncio

from langgraph_sdk import get_client
from langsmith import Client


async def test_classification():
    """Test query classification through local server."""

    # Connect to local server
    client = get_client(url="http://localhost:2024")

    # Test queries covering all query types
    test_queries = [
        "What does BG 2.47 say?",  # verse_lookup
        "Explain the concept of karma yoga",  # thematic
        "How should I deal with anxiety?",  # philosophical
    ]

    for query in test_queries:
        print(f"\n{'=' * 70}")
        print(f"Query: {query}")
        print(f"{'=' * 70}")

        # Create a thread for conversation
        thread = await client.threads.create()

        # Send message and stream response
        async for chunk in client.runs.stream(
            thread["thread_id"],
            "bhagavad_gita_chatbot",
            input={"messages": [{"role": "user", "content": query}]},
            stream_mode="values",
        ):
            # Print state updates
            if "query_type" in chunk:
                print(f"✓ Classification: {chunk['query_type']}")
                print(f"✓ Confidence: {chunk.get('classification_confidence', 0):.2f}")
                print(f"✓ Reasoning: {chunk.get('classification_reasoning', 'N/A')}")

            if "response_text" in chunk:
                print(f"\n📝 Response:\n{chunk['response_text']}")


async def test_streaming():
    """Test streaming responses with updates mode."""
    client = get_client(url="http://localhost:2024")

    thread = await client.threads.create()

    print("\n" + "=" * 70)
    print("Streaming Response Test (Updates Mode)")
    print("=" * 70)

    async for chunk in client.runs.stream(
        thread["thread_id"],
        "bhagavad_gita_chatbot",
        input={"messages": [{"role": "user", "content": "What is dharma?"}]},
        stream_mode="updates",
    ):
        print(f"Node Update: {chunk[0]} -> {list(chunk[1].keys())}")


async def test_state_inspection():
    """Test inspecting state after run completion."""
    client = get_client(url="http://localhost:2024")

    print("\n" + "=" * 70)
    print("State Inspection Test")
    print("=" * 70)

    # Create thread and send query
    thread = await client.threads.create()
    print(f"Created thread: {thread['thread_id']}")

    # Run to completion
    async for _ in client.runs.stream(
        thread["thread_id"],
        "bhagavad_gita_chatbot",
        input={"messages": [{"role": "user", "content": "Show me BG 3.19"}]},
        stream_mode="values",
    ):
        pass

    # Get final state
    state = await client.threads.get_state(thread["thread_id"])
    print(f"\n📊 Final State:")
    print(f"  Query Type: {state['values'].get('query_type', 'N/A')}")
    print(f"  Confidence: {state['values'].get('classification_confidence', 0):.2f}")
    print(f"  Verse Count: {state['values'].get('verse_count', 0)}")


async def main():
    """Run all tests."""
    print("🚀 Testing LangGraph Local Server")
    print("=" * 70)
    print("Server URL: http://localhost:2024")
    print("Project: bhagavad-gita-chatbot")
    print("=" * 70)

    try:
        await test_classification()
        await test_streaming()
        await test_state_inspection()
        print("\n✅ All tests completed successfully!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Tip: Make sure the server is running with 'uv run langgraph dev'")


if __name__ == "__main__":
    asyncio.run(main())
