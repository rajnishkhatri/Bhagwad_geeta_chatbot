"""TDD RED Phase: Tests for database operations (without embeddings)."""

import asyncio
import uuid
import pytest
import asyncpg
from typing import Any

# Database configuration for testing
TEST_DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "database": "pocdb",
    "user": "pocuser",
    "password": "pocpassword",
}


class TestDatabaseManagerInitialization:
    """Test database manager initialization with defensive coding."""

    def test_should_raise_value_error_when_config_is_none(self):
        """RED: Test that None config raises ValueError."""
        from database_poc import DatabaseManager

        with pytest.raises(ValueError, match="Invalid database config"):
            DatabaseManager(None)

    def test_should_raise_value_error_when_config_missing_host(self):
        """RED: Test that missing host raises ValueError."""
        from database_poc import DatabaseManager

        invalid_config = {
            "port": 5433,
            "database": "pocdb",
            "user": "pocuser",
            "password": "pocpassword",
        }

        with pytest.raises(ValueError, match="Invalid database config"):
            DatabaseManager(invalid_config)

    def test_should_raise_value_error_when_config_has_invalid_port(self):
        """RED: Test that invalid port type raises ValueError."""
        from database_poc import DatabaseManager

        invalid_config = {
            "host": "localhost",
            "port": "not_a_number",  # Invalid type
            "database": "pocdb",
            "user": "pocuser",
            "password": "pocpassword",
        }

        with pytest.raises(ValueError, match="port must be an integer"):
            DatabaseManager(invalid_config)

    def test_should_create_manager_when_valid_config(self):
        """RED: Test that valid config creates manager."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        assert manager is not None
        assert manager.pool is None  # Not yet initialized


class TestDatabaseManagerConnectionPool:
    """Test connection pool management."""

    @pytest.mark.asyncio
    async def test_should_create_connection_pool_when_setup_called(self):
        """RED: Test connection pool creation."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()

        assert manager.pool is not None
        assert isinstance(manager.pool, asyncpg.Pool)

        await manager.close()

    @pytest.mark.asyncio
    async def test_should_raise_connection_error_when_invalid_credentials(self):
        """RED: Test connection error with invalid credentials."""
        from database_poc import DatabaseManager

        invalid_config = TEST_DB_CONFIG.copy()
        invalid_config["password"] = "wrong_password"

        manager = DatabaseManager(invalid_config)

        with pytest.raises(asyncpg.InvalidPasswordError):
            await manager.setup()

    @pytest.mark.asyncio
    async def test_should_close_pool_when_close_called(self):
        """RED: Test pool cleanup."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()
        await manager.close()

        assert manager.pool is None or manager.pool._closed


class TestDatabaseManagerSessionOperations:
    """Test session CRUD operations."""

    @pytest.mark.asyncio
    async def test_should_create_session_when_valid_uuid(self):
        """RED: Test session creation."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()

        session_id = uuid.uuid4()
        await manager.create_session(session_id)

        # Verify session exists
        async with manager.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT session_id FROM conversations WHERE session_id = $1",
                session_id,
            )
            assert row is not None
            assert row["session_id"] == session_id

        # Cleanup
        await manager.cleanup_session(session_id)
        await manager.close()

    @pytest.mark.asyncio
    async def test_should_raise_type_error_when_session_id_not_uuid(self):
        """RED: Test that non-UUID raises TypeError."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()

        with pytest.raises(TypeError, match="session_id must be UUID"):
            await manager.create_session("not-a-uuid")

        await manager.close()


class TestDatabaseManagerTurnOperations:
    """Test conversation turn CRUD operations."""

    @pytest.mark.asyncio
    async def test_should_save_turn_when_valid_data(self):
        """RED: Test saving conversation turn."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()

        session_id = uuid.uuid4()
        await manager.create_session(session_id)

        # Save turn
        await manager.save_turn(
            session_id=session_id,
            turn_number=1,
            user_query="What is dharma?",
            bot_response="Dharma refers to righteous duty...",
        )

        # Verify turn exists
        async with manager.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT user_query, bot_response FROM conversation_turns "
                "WHERE session_id = $1 AND turn_number = $2",
                session_id,
                1,
            )
            assert row is not None
            assert row["user_query"] == "What is dharma?"
            assert row["bot_response"] == "Dharma refers to righteous duty..."

        # Cleanup
        await manager.cleanup_session(session_id)
        await manager.close()

    @pytest.mark.asyncio
    async def test_should_raise_value_error_when_user_query_empty(self):
        """RED: Test that empty query raises ValueError."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()

        session_id = uuid.uuid4()
        await manager.create_session(session_id)

        with pytest.raises(ValueError, match="user_query cannot be empty"):
            await manager.save_turn(
                session_id=session_id,
                turn_number=1,
                user_query="",  # Empty query
                bot_response="Some response",
            )

        await manager.cleanup_session(session_id)
        await manager.close()

    @pytest.mark.asyncio
    async def test_should_raise_value_error_when_turn_number_invalid(self):
        """RED: Test that invalid turn number raises ValueError."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()

        session_id = uuid.uuid4()
        await manager.create_session(session_id)

        with pytest.raises(ValueError, match="turn_number must be positive"):
            await manager.save_turn(
                session_id=session_id,
                turn_number=0,  # Invalid: must be >= 1
                user_query="What is dharma?",
                bot_response="Dharma refers...",
            )

        await manager.cleanup_session(session_id)
        await manager.close()

    @pytest.mark.asyncio
    async def test_should_retrieve_turns_when_session_exists(self):
        """RED: Test retrieving conversation turns."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()

        session_id = uuid.uuid4()
        await manager.create_session(session_id)

        # Save multiple turns
        await manager.save_turn(session_id, 1, "Query 1", "Response 1")
        await manager.save_turn(session_id, 2, "Query 2", "Response 2")
        await manager.save_turn(session_id, 3, "Query 3", "Response 3")

        # Retrieve turns
        turns = await manager.retrieve_turns(session_id, limit=5)

        assert len(turns) == 3
        assert turns[0]["turn_number"] == 1
        assert turns[1]["turn_number"] == 2
        assert turns[2]["turn_number"] == 3

        # Cleanup
        await manager.cleanup_session(session_id)
        await manager.close()

    @pytest.mark.asyncio
    async def test_should_return_empty_list_when_session_has_no_turns(self):
        """RED: Test retrieving turns from empty session."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()

        session_id = uuid.uuid4()
        await manager.create_session(session_id)

        # Retrieve turns (should be empty)
        turns = await manager.retrieve_turns(session_id)

        assert turns == []

        # Cleanup
        await manager.cleanup_session(session_id)
        await manager.close()


class TestDatabaseManagerErrorHandling:
    """Test error handling and defensive coding."""

    @pytest.mark.asyncio
    async def test_should_raise_runtime_error_when_operation_before_setup(self):
        """RED: Test that operations before setup raise RuntimeError."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        # Don't call setup()

        session_id = uuid.uuid4()

        with pytest.raises(RuntimeError, match="Connection pool not initialized"):
            await manager.create_session(session_id)

    @pytest.mark.asyncio
    async def test_should_handle_duplicate_session_creation_gracefully(self):
        """RED: Test that duplicate session creation is idempotent."""
        from database_poc import DatabaseManager

        manager = DatabaseManager(TEST_DB_CONFIG)
        await manager.setup()

        session_id = uuid.uuid4()

        # Create session twice - should not raise error
        await manager.create_session(session_id)
        await manager.create_session(session_id)  # Should be idempotent

        # Verify only one session exists
        async with manager.pool.acquire() as conn:
            count = await conn.fetchval(
                "SELECT COUNT(*) FROM conversations WHERE session_id = $1",
                session_id,
            )
            assert count == 1

        # Cleanup
        await manager.cleanup_session(session_id)
        await manager.close()
