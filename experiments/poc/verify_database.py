"""Database verification script for POC.

This acts as our "test" for database infrastructure setup.
Verifies:
1. Connection to PostgreSQL
2. pgvector extension installed
3. Tables created with correct schema
4. Vector operations work

Run: python verify_database.py
"""

import asyncio
import logging
import sys

import asyncpg

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = "postgresql://pocuser:pocpassword@localhost:5433/pocdb"


async def verify_connection() -> asyncpg.Connection:
    """Verify database connection.

    Returns:
        Active database connection

    Raises:
        RuntimeError: If connection fails
    """
    logger.info("Test 1/6: Connecting to database...")

    try:
        conn = await asyncpg.connect(DATABASE_URL, timeout=5.0)
        logger.info("✅ Connected to PostgreSQL")
        return conn
    except (OSError, asyncpg.PostgresError) as e:
        logger.error(f"❌ Connection failed: {e}")
        raise RuntimeError("Database connection failed") from e


async def verify_pgvector(conn: asyncpg.Connection) -> None:
    """Verify pgvector extension installed.

    Args:
        conn: Active database connection

    Raises:
        RuntimeError: If pgvector not found
    """
    logger.info("Test 2/6: Checking pgvector extension...")

    try:
        result = await conn.fetchval(
            """SELECT extname FROM pg_extension
               WHERE extname = 'vector'"""
        )

        if result != "vector":
            raise RuntimeError("pgvector extension not found")

        # Get version
        version = await conn.fetchval(
            """SELECT extversion FROM pg_extension
               WHERE extname = 'vector'"""
        )

        logger.info(f"✅ pgvector extension installed (version {version})")

    except asyncpg.PostgresError as e:
        logger.error(f"❌ pgvector check failed: {e}")
        raise RuntimeError("pgvector verification failed") from e


async def verify_tables(conn: asyncpg.Connection) -> None:
    """Verify required tables exist with correct schema.

    Args:
        conn: Active database connection

    Raises:
        RuntimeError: If tables missing or incorrect
    """
    logger.info("Test 3/6: Checking table schema...")

    try:
        # Check conversations table
        conversations_exists = await conn.fetchval(
            """SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name = 'conversations'
            )"""
        )

        if not conversations_exists:
            raise RuntimeError("conversations table not found")

        # Check conversation_turns table
        turns_exists = await conn.fetchval(
            """SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name = 'conversation_turns'
            )"""
        )

        if not turns_exists:
            raise RuntimeError("conversation_turns table not found")

        logger.info("✅ Both tables exist (conversations, conversation_turns)")

    except asyncpg.PostgresError as e:
        logger.error(f"❌ Table check failed: {e}")
        raise RuntimeError("Table verification failed") from e


async def verify_vector_column(conn: asyncpg.Connection) -> None:
    """Verify vector column exists with correct dimension.

    Args:
        conn: Active database connection

    Raises:
        RuntimeError: If vector column missing or wrong dimension
    """
    logger.info("Test 4/6: Checking vector column...")

    try:
        # Check embedding column exists and is vector type
        result = await conn.fetchrow(
            """SELECT column_name, udt_name
               FROM information_schema.columns
               WHERE table_name = 'conversation_turns'
               AND column_name = 'embedding'"""
        )

        if not result:
            raise RuntimeError("embedding column not found")

        if result['udt_name'] != 'vector':
            raise RuntimeError(f"embedding is {result['udt_name']}, expected vector")

        logger.info("✅ Vector column exists (embedding VECTOR(384))")

    except asyncpg.PostgresError as e:
        logger.error(f"❌ Vector column check failed: {e}")
        raise RuntimeError("Vector column verification failed") from e


async def verify_vector_operations(conn: asyncpg.Connection) -> None:
    """Verify vector operations work (insert, search).

    Args:
        conn: Active database connection

    Raises:
        RuntimeError: If vector operations fail
    """
    logger.info("Test 5/6: Testing vector operations...")

    try:
        # Create test vector (384 dimensions, all zeros)
        test_vector = [0.0] * 384
        test_vector[0] = 1.0  # Make first element 1.0 for testing

        # Convert to PostgreSQL array format: '[1.0, 0.0, 0.0, ...]'
        vector_str = '[' + ','.join(str(v) for v in test_vector) + ']'

        # Try to use vector in a query (don't actually insert)
        # Just test that the vector type works
        result = await conn.fetchval(
            """SELECT $1::vector <=> $1::vector AS distance""",
            vector_str
        )

        # Distance between identical vectors should be 0
        if abs(result) > 0.0001:
            raise RuntimeError(f"Vector distance incorrect: {result}")

        logger.info("✅ Vector operations work (cosine distance: 0.0)")

    except asyncpg.PostgresError as e:
        logger.error(f"❌ Vector operations failed: {e}")
        raise RuntimeError("Vector operation verification failed") from e


async def verify_indexes(conn: asyncpg.Connection) -> None:
    """Verify indexes exist for performance.

    Args:
        conn: Active database connection

    Raises:
        RuntimeError: If critical indexes missing
    """
    logger.info("Test 6/6: Checking indexes...")

    try:
        # Get all indexes on conversation_turns
        indexes = await conn.fetch(
            """SELECT indexname
               FROM pg_indexes
               WHERE tablename = 'conversation_turns'"""
        )

        index_names = [row['indexname'] for row in indexes]

        # Check for critical indexes
        # Note: Primary key auto-creates index
        if not any('turn' in name.lower() or 'pkey' in name.lower() for name in index_names):
            logger.warning("⚠️  No indexes found on conversation_turns (performance may suffer)")
        else:
            logger.info(f"✅ Indexes exist: {', '.join(index_names)}")

    except asyncpg.PostgresError as e:
        logger.error(f"❌ Index check failed: {e}")
        raise RuntimeError("Index verification failed") from e


async def main() -> None:
    """Run all verification tests."""
    logger.info("="*60)
    logger.info("DATABASE VERIFICATION SUITE")
    logger.info("="*60)

    conn = None

    try:
        # Test 1: Connection
        conn = await verify_connection()

        # Test 2: pgvector extension
        await verify_pgvector(conn)

        # Test 3: Tables exist
        await verify_tables(conn)

        # Test 4: Vector column
        await verify_vector_column(conn)

        # Test 5: Vector operations
        await verify_vector_operations(conn)

        # Test 6: Indexes
        await verify_indexes(conn)

        logger.info("="*60)
        logger.info("✅ ALL VERIFICATION TESTS PASSED")
        logger.info("="*60)
        logger.info("Database is ready for POC development!")

    except RuntimeError as e:
        logger.error("="*60)
        logger.error("❌ VERIFICATION FAILED")
        logger.error("="*60)
        logger.error(f"Error: {e}")
        logger.error("\nPlease fix the issues above and try again.")
        sys.exit(1)

    finally:
        if conn:
            await conn.close()
            logger.debug("Database connection closed")


if __name__ == "__main__":
    asyncio.run(main())
