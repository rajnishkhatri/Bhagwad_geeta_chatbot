"""Database Manager with Defensive Coding (TDD GREEN Phase)."""

import asyncio
import logging
import uuid
from typing import Any
import asyncpg

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections and operations with defensive coding."""

    def __init__(self, config: dict[str, Any] | None) -> None:
        """Initialize database manager with configuration validation.

        Args:
            config: Database configuration dictionary

        Raises:
            ValueError: If config is invalid or missing required fields
        """
        # Defensive: Validate config is not None
        if config is None:
            raise ValueError("Invalid database config: config cannot be None")

        # Defensive: Validate all required fields present
        required_fields = ["host", "port", "database", "user", "password"]
        if not all(field in config for field in required_fields):
            missing = [f for f in required_fields if f not in config]
            raise ValueError(
                f"Invalid database config: missing required fields {missing}"
            )

        # Defensive: Validate port is integer
        if not isinstance(config["port"], int):
            raise ValueError(
                f"Invalid database config: port must be an integer, got {type(config['port']).__name__}"
            )

        self.config = config
        self.pool: asyncpg.Pool | None = None

    async def setup(self) -> None:
        """Initialize database connection pool.

        Raises:
            asyncpg.InvalidPasswordError: If credentials are invalid
            asyncpg.PostgresError: If connection fails
        """
        try:
            self.pool = await asyncpg.create_pool(
                host=self.config["host"],
                port=self.config["port"],
                database=self.config["database"],
                user=self.config["user"],
                password=self.config["password"],
                min_size=2,
                max_size=5,
                command_timeout=10.0,
            )
            logger.info("Database connection pool created successfully")
        except asyncpg.InvalidPasswordError as e:
            logger.error(f"Invalid database credentials: {e}")
            raise
        except asyncpg.PostgresError as e:
            logger.error(f"Database connection failed: {e}")
            raise

    async def close(self) -> None:
        """Close database connection pool."""
        if self.pool:
            await self.pool.close()
            logger.info("Database connection pool closed")

    def _ensure_pool_initialized(self) -> None:
        """Defensive check: Ensure pool is initialized before operations.

        Raises:
            RuntimeError: If pool not initialized
        """
        if self.pool is None:
            raise RuntimeError(
                "Connection pool not initialized. Call setup() first."
            )

    async def create_session(self, session_id: uuid.UUID | Any) -> None:
        """Create new conversation session.

        Args:
            session_id: UUID for the session

        Raises:
            TypeError: If session_id is not UUID
            RuntimeError: If pool not initialized
        """
        # Defensive: Ensure pool initialized
        self._ensure_pool_initialized()

        # Defensive: Validate session_id is UUID
        if not isinstance(session_id, uuid.UUID):
            raise TypeError(
                f"session_id must be UUID, got {type(session_id).__name__}"
            )

        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO conversations (session_id, created_at)
                    VALUES ($1, NOW())
                    ON CONFLICT (session_id) DO NOTHING
                    """,
                    session_id,
                )
            logger.info(f"Session created: {session_id}")
        except asyncpg.PostgresError as e:
            logger.error(f"Failed to create session {session_id}: {e}")
            raise

    async def save_turn(
        self,
        session_id: uuid.UUID,
        turn_number: int,
        user_query: str,
        bot_response: str,
    ) -> None:
        """Save conversation turn.

        Args:
            session_id: Session UUID
            turn_number: Turn sequence number (must be >= 1)
            user_query: User's query text
            bot_response: Bot's response text

        Raises:
            ValueError: If user_query is empty or turn_number invalid
            RuntimeError: If pool not initialized
        """
        # Defensive: Ensure pool initialized
        self._ensure_pool_initialized()

        # Defensive: Validate turn_number
        if turn_number < 1:
            raise ValueError(
                f"turn_number must be positive integer >= 1, got {turn_number}"
            )

        # Defensive: Validate user_query not empty
        if not user_query or not user_query.strip():
            raise ValueError("user_query cannot be empty or whitespace")

        # Defensive: Validate bot_response not empty
        if not bot_response or not bot_response.strip():
            raise ValueError("bot_response cannot be empty or whitespace")

        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO conversation_turns
                    (session_id, turn_number, user_query, bot_response, timestamp)
                    VALUES ($1, $2, $3, $4, NOW())
                    """,
                    session_id,
                    turn_number,
                    user_query.strip(),
                    bot_response.strip(),
                )
            logger.info(
                f"Turn {turn_number} saved for session {session_id}"
            )
        except asyncpg.PostgresError as e:
            logger.error(
                f"Failed to save turn {turn_number} for session {session_id}: {e}"
            )
            raise

    async def retrieve_turns(
        self, session_id: uuid.UUID, limit: int = 10
    ) -> list[dict[str, Any]]:
        """Retrieve conversation turns for a session.

        Args:
            session_id: Session UUID
            limit: Maximum number of turns to retrieve (default: 10)

        Returns:
            List of turn dictionaries ordered by turn_number

        Raises:
            RuntimeError: If pool not initialized
        """
        # Defensive: Ensure pool initialized
        self._ensure_pool_initialized()

        # Defensive: Validate limit
        if limit < 1:
            raise ValueError(f"limit must be positive, got {limit}")

        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(
                    """
                    SELECT turn_number, user_query, bot_response, timestamp
                    FROM conversation_turns
                    WHERE session_id = $1
                    ORDER BY turn_number ASC
                    LIMIT $2
                    """,
                    session_id,
                    limit,
                )

            turns = []
            for row in rows:
                turns.append(
                    {
                        "turn_number": row["turn_number"],
                        "user_query": row["user_query"],
                        "bot_response": row["bot_response"],
                        "timestamp": row["timestamp"],
                    }
                )

            logger.info(
                f"Retrieved {len(turns)} turns for session {session_id}"
            )
            return turns

        except asyncpg.PostgresError as e:
            logger.error(
                f"Failed to retrieve turns for session {session_id}: {e}"
            )
            raise

    async def cleanup_session(self, session_id: uuid.UUID) -> None:
        """Delete session and all associated turns (for testing cleanup).

        Args:
            session_id: Session UUID to delete

        Raises:
            RuntimeError: If pool not initialized
        """
        # Defensive: Ensure pool initialized
        self._ensure_pool_initialized()

        try:
            async with self.pool.acquire() as conn:
                # CASCADE delete will remove turns automatically
                await conn.execute(
                    "DELETE FROM conversations WHERE session_id = $1",
                    session_id,
                )
            logger.info(f"Session cleaned up: {session_id}")
        except asyncpg.PostgresError as e:
            logger.error(f"Failed to cleanup session {session_id}: {e}")
            raise


# Manual test for quick validation
async def manual_test():
    """Quick manual test of DatabaseManager."""
    config = {
        "host": "localhost",
        "port": 5433,
        "database": "pocdb",
        "user": "pocuser",
        "password": "pocpassword",
    }

    manager = DatabaseManager(config)
    await manager.setup()

    # Test session creation
    session_id = uuid.uuid4()
    await manager.create_session(session_id)
    print(f"✅ Created session: {session_id}")

    # Test turn saving
    await manager.save_turn(session_id, 1, "What is dharma?", "Dharma is...")
    await manager.save_turn(session_id, 2, "Tell me more", "Dharma refers...")
    print("✅ Saved 2 turns")

    # Test turn retrieval
    turns = await manager.retrieve_turns(session_id)
    print(f"✅ Retrieved {len(turns)} turns")
    for turn in turns:
        print(f"  Turn {turn['turn_number']}: {turn['user_query'][:30]}...")

    # Cleanup
    await manager.cleanup_session(session_id)
    print("✅ Cleaned up session")

    await manager.close()


if __name__ == "__main__":
    asyncio.run(manual_test())
