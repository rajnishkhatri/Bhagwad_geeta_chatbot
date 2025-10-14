"""Full integration POC: Chainlit + LangGraph + Database."""

import asyncio
import time
import json
import uuid
from typing import TypedDict, List
import chainlit as cl
import asyncpg
from sentence_transformers import SentenceTransformer
from langgraph.graph import StateGraph, END

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "database": "pocdb",
    "user": "pocuser",
    "password": "pocpassword",
}


# State schema for LangGraph
class ConversationState(TypedDict):
    """State for multi-turn conversation."""
    query: str
    conversation_history: str  # Retrieved context from previous turns
    node_a_result: str
    node_b_result: str
    session_id: str


# Database manager
class DatabaseManager:
    """Manages conversation persistence and retrieval."""

    def __init__(self):
        self.pool: asyncpg.Pool | None = None
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    async def setup(self):
        """Initialize database connection pool."""
        self.pool = await asyncpg.create_pool(**DB_CONFIG, min_size=2, max_size=5)

    async def close(self):
        """Close database connection pool."""
        if self.pool:
            await self.pool.close()

    def get_embedding(self, text: str) -> List[float]:
        """Generate embedding for text."""
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    async def create_session(self, session_id: uuid.UUID):
        """Create new conversation session."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO conversations (session_id, created_at)
                VALUES ($1, NOW())
                ON CONFLICT (session_id) DO NOTHING
                """,
                session_id,
            )

    async def save_turn(
        self,
        session_id: uuid.UUID,
        turn_number: int,
        user_query: str,
        bot_response: str,
    ):
        """Save conversation turn."""
        embedding = self.get_embedding(user_query)

        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO conversation_turns
                (session_id, turn_number, user_query, bot_response, embedding)
                VALUES ($1, $2, $3, $4, $5)
                """,
                session_id,
                turn_number,
                user_query,
                bot_response,
                embedding,
            )

    async def retrieve_context(
        self, session_id: uuid.UUID, query: str, top_k: int = 3
    ) -> str:
        """Retrieve relevant conversation history using semantic search."""
        query_embedding = self.get_embedding(query)

        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT
                    user_query,
                    bot_response,
                    1 - (embedding <=> $1::vector) AS similarity
                FROM conversation_turns
                WHERE session_id = $2
                  AND 1 - (embedding <=> $1::vector) > 0.7
                ORDER BY embedding <=> $1::vector
                LIMIT $3
                """,
                query_embedding,
                session_id,
                top_k,
            )

        if not rows:
            return "No relevant conversation history found."

        context_parts = []
        for row in rows:
            context_parts.append(
                f"Previous Q: {row['user_query']}\n"
                f"Previous A: {row['bot_response']}\n"
                f"(Relevance: {row['similarity']:.2f})"
            )

        return "\n\n".join(context_parts)


# LangGraph nodes
async def node_a(state: ConversationState) -> dict:
    """Node A: Process query with conversation context."""
    print(f"[Node A] Processing query: {state['query']}")
    print(f"[Node A] Context length: {len(state.get('conversation_history', ''))}")

    await asyncio.sleep(0.5)  # Simulate work

    result = f"Processed query: '{state['query']}'"
    if state.get("conversation_history"):
        result += " (with conversation context)"

    return {"node_a_result": result}


async def node_b(state: ConversationState) -> dict:
    """Node B: Enhance result."""
    print(f"[Node B] Enhancing: {state.get('node_a_result', '')}")

    await asyncio.sleep(0.5)  # Simulate work

    result = f"Enhanced: {state.get('node_a_result', '')}"
    return {"node_b_result": result}


def create_workflow():
    """Create LangGraph workflow."""
    workflow = StateGraph(ConversationState)
    workflow.add_node("node_a", node_a)
    workflow.add_node("node_b", node_b)
    workflow.set_entry_point("node_a")
    workflow.add_edge("node_a", "node_b")
    workflow.add_edge("node_b", END)
    return workflow.compile()


# Chainlit stream adapter
class StreamAdapter:
    """Adapts LangGraph events to Chainlit steps."""

    def __init__(self):
        self.steps = {}
        self.start_time = time.time()

    async def initialize_steps(self):
        """Create Chainlit steps for workflow nodes."""
        step_a = cl.Step(name="🔵 Context Processing", type="tool")
        step_a.input = "Waiting to execute..."
        await step_a.send()

        step_b = cl.Step(name="🟢 Response Generation", type="tool")
        step_b.input = "Waiting to execute..."
        await step_b.send()

        self.steps = {"node_a": step_a, "node_b": step_b}

    async def handle_event(self, event: dict):
        """Handle LangGraph event and update Chainlit step."""
        for node_name, output in event.items():
            if node_name in self.steps:
                step = self.steps[node_name]
                elapsed = time.time() - self.start_time
                output_str = json.dumps(output, indent=2)
                step.output = f"```json\n{output_str}\n```\n\n⏱️ Elapsed: {elapsed:.2f}s"
                await step.update()


# Chainlit handlers
db_manager = DatabaseManager()


@cl.on_chat_start
async def on_chat_start():
    """Initialize POC session."""
    # Initialize database
    await db_manager.setup()

    # Create session
    session_id = uuid.uuid4()
    await db_manager.create_session(session_id)

    # Store session ID
    cl.user_session.set("session_id", session_id)
    cl.user_session.set("turn_number", 0)

    await cl.Message(
        content="# 🧪 Full Integration POC\\n\\n"
        "**Testing:** Chainlit + LangGraph + Database\\n\\n"
        "**Features:**\\n"
        "- Multi-turn conversation support\\n"
        "- Semantic search over conversation history\\n"
        "- Real-time step visualization\\n"
        "- Database persistence\\n\\n"
        "**Try asking related questions to test multi-turn context!**\\n\\n"
        f"Session ID: `{session_id}`"
    ).send()


@cl.on_chat_end
async def on_chat_end():
    """Clean up on session end."""
    await db_manager.close()


@cl.on_message
async def on_message(message: cl.Message):
    """Execute workflow with database integration."""
    # Get session info
    session_id = cl.user_session.get("session_id")
    turn_number = cl.user_session.get("turn_number", 0) + 1
    cl.user_session.set("turn_number", turn_number)

    # Show status
    status_msg = await cl.Message(
        content=f"⚙️ Processing turn {turn_number}...", author="system"
    ).send()

    # Step 1: Retrieve conversation context
    context_step = cl.Step(name="📚 Retrieving Context", type="tool")
    await context_step.send()

    context_start = time.time()
    conversation_history = await db_manager.retrieve_context(
        session_id, message.content, top_k=3
    )
    context_latency = (time.time() - context_start) * 1000

    context_step.output = (
        f"Retrieved conversation context in {context_latency:.2f}ms\\n\\n"
        f"```\\n{conversation_history[:200]}...\\n```"
    )
    await context_step.update()

    # Step 2: Execute workflow with streaming
    workflow = create_workflow()
    adapter = StreamAdapter()
    await adapter.initialize_steps()

    input_state: ConversationState = {
        "query": message.content,
        "conversation_history": conversation_history,
        "node_a_result": "",
        "node_b_result": "",
        "session_id": str(session_id),
    }

    workflow_start = time.time()
    final_state = {}

    try:
        async for event in workflow.astream(input_state):
            await adapter.handle_event(event)
            for node_name, output in event.items():
                final_state.update(output)
    except Exception as e:
        await cl.Message(content=f"❌ **Error**: {str(e)}", author="system").send()
        return

    workflow_latency = (time.time() - workflow_start) * 1000

    # Step 3: Save conversation turn
    bot_response = final_state.get("node_b_result", "N/A")
    await db_manager.save_turn(session_id, turn_number, message.content, bot_response)

    # Calculate total time
    total_time = context_latency + workflow_latency

    # Update status
    status_msg.content = f"✅ Turn {turn_number} completed in {total_time:.0f}ms"
    await status_msg.update()

    # Send final result
    await cl.Message(
        content=f"# ✅ Response Ready\\n\\n"
        f"**Your Query**: {message.content}\\n\\n"
        f"**Response**: {bot_response}\\n\\n"
        f"---\\n\\n"
        f"**Performance (Turn {turn_number})**:\\n"
        f"- Context Retrieval: {context_latency:.0f}ms\\n"
        f"- Workflow Execution: {workflow_latency:.0f}ms\\n"
        f"- **Total Time: {total_time:.0f}ms**\\n\\n"
        f"Target: <2000ms {'✅' if total_time < 2000 else '❌'}"
    ).send()


if __name__ == "__main__":
    # Run with: chainlit run full_integration_poc.py
    pass
