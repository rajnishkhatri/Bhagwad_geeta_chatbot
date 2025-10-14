#!/usr/bin/env python3
"""Generate embeddings for Bhagavad Gita content.

This script generates ~26K embeddings:
- 719 verse embeddings (multilingual)
- ~22K commentary embeddings (context-enriched)
- 3.5K Q&A embeddings

Usage:
    python scripts/generate_embeddings.py [--batch-size 32] [--device cpu]

Options:
    --batch-size: Batch size for embedding generation (default: 32)
    --device: Device for embeddings (cpu/cuda/mps) (default: cpu)
    --cache-path: Path to embedding cache (default: ./outputs/embedding_cache.db)
    --output-dir: Output directory for embeddings (default: ./outputs/embeddings)
"""

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, List

from bhagavad_gita_chatbot.core.config import Settings
from bhagavad_gita_chatbot.data.parser import GitaDataParser
from bhagavad_gita_chatbot.data.models import VerseData
from bhagavad_gita_chatbot.embeddings.cache import EmbeddingCache
from bhagavad_gita_chatbot.embeddings.embedder import SentenceTransformerEmbedder
from bhagavad_gita_chatbot.embeddings.generator import EmbeddingGenerator
from bhagavad_gita_chatbot.embeddings.optimizer import ChunkOptimizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def load_commentary_chunks(flattened_index_path: str) -> List[Dict]:
    """Load commentary chunks from flattened index.

    Args:
        flattened_index_path: Path to flattened commentary index JSON

    Returns:
        List of commentary chunk dictionaries
    """
    logger.info(f"Loading commentary chunks from {flattened_index_path}")

    with open(flattened_index_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Handle both list and dict formats
    if isinstance(data, list):
        chunks = data
    else:
        chunks = data.get("chunks", [])

    logger.info(f"Loaded {len(chunks)} commentary chunks")

    return chunks


def load_qa_pairs(qa_dir: str) -> List[Dict]:
    """Load Q&A pairs from dataset.

    Args:
        qa_dir: Directory containing Q&A CSV/JSON files

    Returns:
        List of Q&A pair dictionaries
    """
    import csv

    logger.info(f"Loading Q&A pairs from {qa_dir}")

    qa_path = Path(qa_dir)
    if not qa_path.exists():
        logger.warning(f"Q&A directory not found: {qa_dir}")
        return []

    # Load from Bhagavad-Gita-QA dataset
    qa_pairs = []

    # Check for CSV file in English directory
    english_csv = qa_path / "English" / "english.csv"
    if english_csv.exists():
        logger.info(f"Loading Q&A from CSV: {english_csv}")
        with open(english_csv, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Convert CSV row to Q&A format
                qa_pairs.append({
                    "question": row.get("question", ""),
                    "answer": row.get("answer", ""),
                    "related_verses": [],  # Will extract from question if available
                    "keywords": [],  # Will extract from question/answer
                    "language": "en",
                })

    # Check for JSON file
    qa_file = qa_path / "qa_pairs.json"
    if qa_file.exists():
        with open(qa_file, "r", encoding="utf-8") as f:
            qa_data = json.load(f)
            if isinstance(qa_data, list):
                qa_pairs.extend(qa_data)
            elif isinstance(qa_data, dict) and "qa_pairs" in qa_data:
                qa_pairs.extend(qa_data["qa_pairs"])

    logger.info(f"Loaded {len(qa_pairs)} Q&A pairs")
    return qa_pairs


def save_embeddings(embeddings: List, output_path: Path, embedding_type: str):
    """Save embeddings to JSON file.

    Args:
        embeddings: List of EmbeddingResult objects
        output_path: Path to output directory
        embedding_type: Type of embeddings (verse/commentary/qa)
    """
    output_file = output_path / f"{embedding_type}_embeddings.json"

    # Convert to serializable format
    data = {
        "count": len(embeddings),
        "embedding_type": embedding_type,
        "embeddings": [
            {
                "chunk_id": emb.chunk_id,
                "embedding": emb.embedding,
                "metadata": emb.metadata,
                "model": emb.embedding_model,
                "created_at": emb.created_at,
            }
            for emb in embeddings
        ],
    }

    logger.info(f"Saving {len(embeddings)} {embedding_type} embeddings to {output_file}")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    logger.info(f"Saved {len(embeddings)} embeddings to {output_file}")


def main():
    """Main embedding generation pipeline."""
    parser = argparse.ArgumentParser(description="Generate embeddings for Bhagavad Gita content")
    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Batch size for embedding generation (default: 32)",
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cpu",
        choices=["cpu", "cuda", "mps"],
        help="Device for embeddings (default: cpu)",
    )
    parser.add_argument(
        "--cache-path",
        type=str,
        default="./outputs/embedding_cache.db",
        help="Path to embedding cache (default: ./outputs/embedding_cache.db)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./outputs/embeddings",
        help="Output directory for embeddings (default: ./outputs/embeddings)",
    )
    parser.add_argument(
        "--commentary-index",
        type=str,
        default="./outputs/flattened_commentary_index.json",
        help="Path to flattened commentary index (default: ./outputs/flattened_commentary_index.json)",
    )
    parser.add_argument(
        "--verses-dir",
        type=str,
        default="./Gita/Bhagwat-Gita-Infinity",
        help="Directory containing verse JSON files (default: ./Gita/Bhagwat-Gita-Infinity)",
    )
    parser.add_argument(
        "--qa-dir",
        type=str,
        default="./Gita/Bhagavad-Gita-QA",
        help="Directory containing Q&A files (default: ./Gita/Bhagavad-Gita-QA)",
    )

    args = parser.parse_args()

    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    logger.info("=" * 80)
    logger.info("Bhagavad Gita Embedding Generation Pipeline")
    logger.info("=" * 80)
    logger.info(f"Model: intfloat/multilingual-e5-large")
    logger.info(f"Device: {args.device}")
    logger.info(f"Batch size: {args.batch_size}")
    logger.info(f"Cache: {args.cache_path}")
    logger.info(f"Output: {args.output_dir}")
    logger.info("=" * 80)

    # Initialize components
    logger.info("Initializing embedding components...")

    embedder = SentenceTransformerEmbedder(
        model_name="intfloat/multilingual-e5-large",
        device=args.device,
    )

    cache = EmbeddingCache(cache_path=args.cache_path)

    optimizer = ChunkOptimizer(
        min_chunk_size=100,
        max_chunk_size=1200,
        chunk_overlap=100,
    )

    generator = EmbeddingGenerator(
        embedder=embedder,
        cache=cache,
        optimizer=optimizer,
        batch_size=args.batch_size,
        checkpoint_frequency=1000,
        checkpoint_dir=str(output_dir / "checkpoints"),
    )

    # Load data
    logger.info("\n" + "=" * 80)
    logger.info("Loading data...")
    logger.info("=" * 80)

    # Load verses
    parser = GitaDataParser(data_path=args.verses_dir)
    verses = parser.load_all_verses()
    logger.info(f"Loaded {len(verses)} verses")

    # Create verse lookup
    verse_lookup = {verse.verse_id: verse for verse in verses}

    # Load commentary chunks
    commentary_chunks = []
    if Path(args.commentary_index).exists():
        commentary_chunks = load_commentary_chunks(args.commentary_index)
    else:
        logger.warning(f"Commentary index not found: {args.commentary_index}")

    # Load Q&A pairs
    qa_pairs = load_qa_pairs(args.qa_dir)

    # Generate embeddings
    logger.info("\n" + "=" * 80)
    logger.info("Generating embeddings...")
    logger.info("=" * 80)

    # 1. Verse embeddings
    logger.info("\n[1/3] Generating verse embeddings...")
    verse_embeddings = generator.generate_verse_embeddings(
        verses=verses,
        show_progress=True,
    )
    save_embeddings(verse_embeddings, output_dir, "verse")

    # 2. Commentary embeddings
    if commentary_chunks:
        logger.info("\n[2/3] Generating commentary embeddings...")
        commentary_embeddings = generator.generate_commentary_embeddings(
            commentary_chunks=commentary_chunks,
            verse_lookup=verse_lookup,
            show_progress=True,
        )
        save_embeddings(commentary_embeddings, output_dir, "commentary")
    else:
        logger.warning("Skipping commentary embeddings - no chunks found")

    # 3. Q&A embeddings
    if qa_pairs:
        logger.info("\n[3/3] Generating Q&A embeddings...")
        qa_embeddings = generator.generate_qa_embeddings(
            qa_pairs=qa_pairs,
            show_progress=True,
        )
        save_embeddings(qa_embeddings, output_dir, "qa")
    else:
        logger.warning("Skipping Q&A embeddings - no pairs found")

    # Summary
    logger.info("\n" + "=" * 80)
    logger.info("Embedding Generation Complete!")
    logger.info("=" * 80)
    logger.info(f"Verse embeddings: {len(verse_embeddings)}")
    if commentary_chunks:
        logger.info(f"Commentary embeddings: {len(commentary_embeddings)}")
    if qa_pairs:
        logger.info(f"Q&A embeddings: {len(qa_embeddings)}")

    total_embeddings = len(verse_embeddings)
    if commentary_chunks:
        total_embeddings += len(commentary_embeddings)
    if qa_pairs:
        total_embeddings += len(qa_embeddings)

    logger.info(f"Total embeddings: {total_embeddings}")

    # Cache stats
    stats = cache.get_stats()
    logger.info(f"\nCache stats:")
    logger.info(f"  Total cached: {stats['total_entries']}")
    logger.info(f"  Cache size: {stats['cache_size_mb']:.2f} MB")

    # Close cache
    cache.close()

    logger.info("\nAll embeddings saved to: " + str(output_dir))
    logger.info("=" * 80)


if __name__ == "__main__":
    main()
