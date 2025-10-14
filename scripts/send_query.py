#!/usr/bin/env python3
"""Simple command-line client for the Bhagavad Gita chatbot.

This script provides a quick way to send queries to the local
LangGraph server from the command line.

Usage:
    uv run python scripts/send_query.py "What is karma yoga?"
    uv run python scripts/send_query.py "Show me BG 2.47"
"""

import sys

import requests


def send_query(query: str, server_url: str = "http://localhost:2024"):
    """Send query to local server and print response.

    Args:
        query: User query to send to chatbot
        server_url: Base URL of LangGraph server
    """
    url = f"{server_url}/runs/stream"

    payload = {"assistant_id": "bhagavad_gita_chatbot", "input": {"messages": [{"role": "user", "content": query}]}}

    print(f"\n🔍 Query: {query}")
    print("=" * 70)

    try:
        response = requests.post(url, json=payload, stream=True, timeout=30)
        response.raise_for_status()

        print("📡 Receiving response...\n")

        for line in response.iter_lines():
            if line:
                decoded = line.decode("utf-8")
                # Filter out control characters for cleaner output
                if "data:" in decoded:
                    print(decoded)

        print("\n" + "=" * 70)
        print("✅ Query completed")

    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to server")
        print(f"   Server URL: {server_url}")
        print("\n💡 Tip: Start the server with: uv run langgraph dev")
    except requests.exceptions.Timeout:
        print("\n❌ Error: Request timed out")
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ HTTP Error: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")


def main():
    """Parse command line arguments and send query."""
    if len(sys.argv) < 2:
        print("Usage: python send_query.py 'Your query here'")
        print("\nExamples:")
        print('  python send_query.py "What is karma yoga?"')
        print('  python send_query.py "Show me BG 2.47"')
        print('  python send_query.py "How do I deal with anxiety?"')
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    send_query(query)


if __name__ == "__main__":
    main()
