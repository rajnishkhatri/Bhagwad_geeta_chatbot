#!/usr/bin/env python3
"""Build flattened commentary index from Bhagavad Gita dataset."""

import json
import logging
from pathlib import Path

from bhagavad_gita_chatbot.data.parser import GitaDataParser
from bhagavad_gita_chatbot.data.preprocessor import FlattenedIndex

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main() -> int:
    """Build and export flattened commentary index."""
    logger.info("Starting flattened index generation...")

    # Initialize parser
    data_path = Path("./Gita/Bhagwat-Gita-Infinity")
    if not data_path.exists():
        logger.error(f"Data directory not found: {data_path}")
        return 1

    parser = GitaDataParser(data_path=str(data_path))

    # Load all verses
    logger.info("Loading all verses...")
    verses = parser.load_all_verses()
    logger.info(f"Loaded {len(verses)} verses")

    if len(verses) == 0:
        logger.error("No verses loaded! Check data path.")
        return 1

    # Build flattened index
    logger.info("Building flattened index...")
    index = FlattenedIndex()
    index.build_from_verses(verses)

    # Get statistics
    stats = index.get_statistics()
    logger.info("\n" + "=" * 60)
    logger.info("FLATTENED INDEX STATISTICS")
    logger.info("=" * 60)
    logger.info(f"Total Chunks: {stats['total_chunks']}")
    logger.info(f"Unique Verses: {stats['verses_count']}")
    logger.info(f"Unique Authors: {stats['authors_count']}")
    logger.info("")
    logger.info("Languages:")
    for lang, count in stats['languages'].items():
        lang_name = {"en": "English", "hi": "Hindi", "sa": "Sanskrit"}.get(lang, lang)
        logger.info(f"  {lang_name}: {count} chunks")
    logger.info("")
    logger.info("Content Types:")
    for ctype, count in stats['content_types'].items():
        logger.info(f"  {ctype.capitalize()}: {count} chunks")
    logger.info("")
    logger.info("Authors:")
    for author in sorted(stats['authors']):
        author_chunks = index.filter_by_author(author)
        logger.info(f"  {author}: {len(author_chunks)} chunks")
    logger.info("=" * 60)

    # Export to JSON
    output_dir = Path("./outputs")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "flattened_commentary_index.json"

    logger.info(f"\nExporting index to {output_file}...")
    data = index.to_list()

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    logger.info(f"Exported {len(data)} chunks to {output_file}")
    logger.info(f"File size: {output_file.stat().st_size / 1024 / 1024:.2f} MB")

    # Sample some chunks for inspection
    logger.info("\n" + "=" * 60)
    logger.info("SAMPLE CHUNKS (First 3)")
    logger.info("=" * 60)

    for i, chunk_dict in enumerate(data[:3], 1):
        logger.info(f"\nChunk {i}:")
        logger.info(f"  Verse ID: {chunk_dict['verse_id']}")
        logger.info(f"  Author: {chunk_dict['author']}")
        logger.info(f"  Language: {chunk_dict['language']}")
        logger.info(f"  Type: {chunk_dict['content_type']}")
        logger.info(f"  Text (first 100 chars): {chunk_dict['text'][:100]}...")

    logger.info("\n" + "=" * 60)
    logger.info("INDEX GENERATION COMPLETE")
    logger.info("=" * 60)

    # Export statistics
    stats_file = output_dir / "index_statistics.json"
    with open(stats_file, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    logger.info(f"Statistics saved to {stats_file}")

    return 0


if __name__ == "__main__":
    exit(main())
