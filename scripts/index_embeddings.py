#!/usr/bin/env python3
"""Index embeddings into ChromaDB vector database.

Usage:
    python scripts/index_embeddings.py --embeddings-dir ./outputs/embeddings
    python scripts/index_embeddings.py --file ./outputs/embeddings/verse_embeddings.json --collection gita_verses
"""

import argparse
import logging
import sys
from pathlib import Path

from bhagavad_gita_chatbot.core.config import get_settings
from bhagavad_gita_chatbot.vector_db.chroma_store import ChromaVectorStore
from bhagavad_gita_chatbot.vector_db.indexer import VectorIndexer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    """Main indexing pipeline."""
    parser = argparse.ArgumentParser(description="Index embeddings into vector database")
    parser.add_argument(
        "--embeddings-dir",
        type=str,
        help="Directory containing embedding JSON files (indexes all files)",
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Single embedding file to index",
    )
    parser.add_argument(
        "--collection",
        type=str,
        help="Collection name (required when using --file)",
    )
    parser.add_argument(
        "--persist-dir",
        type=str,
        help="ChromaDB persist directory (default: from config)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=500,
        help="Batch size for indexing (default: 500)",
    )
    parser.add_argument(
        "--embedding-dim",
        type=int,
        default=1024,
        help="Embedding dimension (default: 1024 for multilingual-e5-large)",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate indexes after indexing",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show index statistics only (no indexing)",
    )

    args = parser.parse_args()

    # Validate arguments
    if not args.stats:
        if not args.embeddings_dir and not args.file:
            parser.error("Either --embeddings-dir or --file must be specified")

        if args.file and not args.collection:
            parser.error("--collection is required when using --file")

    # Get configuration
    settings = get_settings()
    persist_dir = args.persist_dir or settings.vector_db_persist_directory

    logger.info("=" * 80)
    logger.info("ChromaDB Embedding Indexer")
    logger.info("=" * 80)
    logger.info(f"Persist directory: {persist_dir}")
    logger.info(f"Batch size: {args.batch_size}")
    logger.info(f"Embedding dimension: {args.embedding_dim}")
    logger.info("=" * 80)

    # Initialize vector store and indexer
    vector_store = ChromaVectorStore(persist_directory=persist_dir)
    indexer = VectorIndexer(
        vector_store=vector_store,
        batch_size=args.batch_size,
        show_progress=True,
    )

    # Health check
    if not vector_store.health_check():
        logger.error("Vector database health check failed!")
        sys.exit(1)

    # Show statistics only
    if args.stats:
        stats = indexer.get_index_statistics()
        logger.info("\nIndex Statistics:")
        logger.info("=" * 80)
        for collection_name, count in stats.items():
            logger.info(f"  {collection_name}: {count:,} embeddings")
        logger.info("=" * 80)
        return

    # Index single file
    if args.file:
        logger.info(f"\nIndexing single file: {args.file}")
        logger.info(f"Collection: {args.collection}")

        count = indexer.index_embeddings(
            collection_name=args.collection,
            embeddings_file=args.file,
            embedding_dimension=args.embedding_dim,
        )

        logger.info(f"\nSuccessfully indexed {count:,} embeddings")

        if args.validate:
            valid = indexer.validate_index(args.collection, expected_count=count)
            if not valid:
                logger.error("Validation failed!")
                sys.exit(1)

        return

    # Index all files in directory
    if args.embeddings_dir:
        logger.info(f"\nIndexing all files in: {args.embeddings_dir}")

        results = indexer.index_all_embeddings(
            embeddings_dir=args.embeddings_dir,
            embedding_dimension=args.embedding_dim,
        )

        logger.info("\n" + "=" * 80)
        logger.info("Indexing Summary")
        logger.info("=" * 80)
        total = 0
        for collection_name, count in results.items():
            logger.info(f"  {collection_name}: {count:,} embeddings")
            total += count
        logger.info(f"\nTotal indexed: {total:,} embeddings")
        logger.info("=" * 80)

        if args.validate:
            logger.info("\nValidating indexes...")
            all_valid = True
            for collection_name, expected_count in results.items():
                valid = indexer.validate_index(collection_name, expected_count=expected_count)
                if not valid:
                    all_valid = False

            if not all_valid:
                logger.error("Validation failed for one or more collections!")
                sys.exit(1)
            else:
                logger.info("All indexes validated successfully!")


if __name__ == "__main__":
    main()
