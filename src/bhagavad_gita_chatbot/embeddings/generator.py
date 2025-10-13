"""Embedding generation pipeline with batch processing, caching, and checkpointing.

This module coordinates:
- Context-aware text template generation
- Chunk size optimization
- Batch embedding generation
- Caching to avoid regeneration
- Progress tracking and checkpointing
"""

import json
import logging
from pathlib import Path
from typing import Optional

from tqdm import tqdm

from bhagavad_gita_chatbot.data.models import VerseData
from bhagavad_gita_chatbot.embeddings.cache import EmbeddingCache
from bhagavad_gita_chatbot.embeddings.embedder import Embedder
from bhagavad_gita_chatbot.embeddings.models import EmbeddingChunk, EmbeddingResult
from bhagavad_gita_chatbot.embeddings.optimizer import ChunkOptimizer
from bhagavad_gita_chatbot.embeddings.templates import (
    CommentaryEmbeddingTemplate,
    QAEmbeddingTemplate,
    VerseEmbeddingTemplate,
    extract_keywords_from_text,
    extract_keywords_from_verse,
)

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Main embedding generation pipeline for Bhagavad Gita content."""

    def __init__(
        self,
        embedder: Embedder,
        cache: Optional[EmbeddingCache] = None,
        optimizer: Optional[ChunkOptimizer] = None,
        batch_size: int = 32,
        checkpoint_frequency: int = 1000,
        checkpoint_dir: str = "./outputs/checkpoints",
    ):
        """Initialize embedding generator.

        Args:
            embedder: Embedding model (e.g., SentenceTransformerEmbedder)
            cache: Embedding cache (optional)
            optimizer: Chunk optimizer (optional)
            batch_size: Batch size for embedding generation
            checkpoint_frequency: Save checkpoint every N embeddings
            checkpoint_dir: Directory for checkpoint files
        """
        self.embedder = embedder
        self.cache = cache or EmbeddingCache()
        self.optimizer = optimizer or ChunkOptimizer()
        self.batch_size = batch_size
        self.checkpoint_frequency = checkpoint_frequency
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"EmbeddingGenerator initialized with model: {embedder.get_model_name()}")
        logger.info(f"Batch size: {batch_size}, Checkpoint frequency: {checkpoint_frequency}")

    def generate_verse_embeddings(
        self,
        verses: list[VerseData],
        show_progress: bool = True,
    ) -> list[EmbeddingResult]:
        """Generate embeddings for verses with multilingual content.

        Args:
            verses: List of verse data
            show_progress: Show progress bar

        Returns:
            List of embedding results

        Raises:
            ValueError: If verses list is empty
        """
        if not verses:
            raise ValueError("Cannot generate embeddings: verses list is empty")

        logger.info(f"Generating embeddings for {len(verses)} verses...")

        # Prepare embedding chunks
        chunks = []
        for verse in verses:
            # Create context-aware embedding text
            embedding_text = VerseEmbeddingTemplate.create(verse)

            # Extract keywords
            keywords = extract_keywords_from_verse(verse)

            chunk = EmbeddingChunk(
                chunk_id=f"verse_{verse.verse_id}",
                verse_id=verse.verse_id,
                embedding_text=embedding_text,
                original_text=verse.text_sanskrit,
                type="verse",
                chapter=verse.chapter_number,
                verse_number=verse.verse_number,
                language="sa",  # Sanskrit
                chapter_theme=self._get_chapter_theme(verse.chapter_number),
                verse_keywords=keywords,
                primary_concepts=keywords,
                chunk_size=len(embedding_text),
                chunk_quality=self.optimizer.assess_chunk_quality(len(embedding_text)),
                verse_sanskrit=verse.text_sanskrit,
                verse_translation=verse.translation_english,
            )
            chunks.append(chunk)

        # Generate embeddings
        results = self._generate_embeddings_batch(
            chunks=chunks,
            desc="Verses",
            show_progress=show_progress,
        )

        logger.info(f"Generated {len(results)} verse embeddings")
        return results

    def generate_commentary_embeddings(
        self,
        commentary_chunks: list[dict],
        verse_lookup: dict[str, VerseData],
        show_progress: bool = True,
    ) -> list[EmbeddingResult]:
        """Generate context-aware embeddings for commentary chunks.

        Args:
            commentary_chunks: List of commentary chunks from preprocessor
            verse_lookup: Dictionary mapping verse_id to VerseData
            show_progress: Show progress bar

        Returns:
            List of embedding results

        Raises:
            ValueError: If commentary_chunks is empty or verse_lookup is empty
        """
        if not commentary_chunks:
            raise ValueError("Cannot generate embeddings: commentary_chunks list is empty")
        if not verse_lookup:
            raise ValueError("Cannot generate embeddings: verse_lookup dictionary is empty")

        logger.info(f"Generating embeddings for {len(commentary_chunks)} commentary chunks...")

        # Prepare embedding chunks
        chunks = []
        chunk_index = 0

        for comm_chunk in tqdm(commentary_chunks, desc="Preparing chunks", disable=not show_progress):
            verse_id = comm_chunk["verse_id"]
            verse = verse_lookup.get(verse_id)

            if not verse:
                logger.warning(f"Verse {verse_id} not found, skipping chunk")
                continue

            # Optimize chunk size
            optimized_texts = self.optimizer.optimize_commentary_chunk(
                chunk_text=comm_chunk["text"],
                verse=verse,
                author=comm_chunk["author"],
            )

            # Create embedding chunk for each optimized text
            for opt_idx, opt_text in enumerate(optimized_texts):
                # Create context-aware embedding text
                keywords = extract_keywords_from_text(opt_text, comm_chunk["language"])
                embedding_text = CommentaryEmbeddingTemplate.create(
                    commentary_text=opt_text,
                    verse_id=verse_id,
                    chapter=comm_chunk["chapter"],
                    verse_number=comm_chunk["verse"],
                    author=comm_chunk["author"],
                    content_type=comm_chunk["content_type"],
                    verse_translation=verse.translation_english or "",
                    keywords=keywords,
                )

                chunk = EmbeddingChunk(
                    chunk_id=f"{verse_id}_{comm_chunk['author']}_{chunk_index}_{opt_idx}",
                    verse_id=verse_id,
                    embedding_text=embedding_text,
                    original_text=opt_text,
                    type="commentary",
                    chapter=comm_chunk["chapter"],
                    verse_number=comm_chunk["verse"],
                    author=comm_chunk["author"],
                    language=comm_chunk["language"],
                    content_type=comm_chunk["content_type"],
                    chapter_theme=self._get_chapter_theme(comm_chunk["chapter"]),
                    verse_keywords=extract_keywords_from_verse(verse),
                    primary_concepts=keywords,
                    chunk_size=len(opt_text),
                    chunk_quality=self.optimizer.assess_chunk_quality(len(opt_text)),
                    verse_sanskrit=verse.text_sanskrit,
                    verse_translation=verse.translation_english,
                )
                chunks.append(chunk)

            chunk_index += 1

        # Generate embeddings
        results = self._generate_embeddings_batch(
            chunks=chunks,
            desc="Commentary",
            show_progress=show_progress,
        )

        logger.info(f"Generated {len(results)} commentary embeddings")
        return results

    def generate_qa_embeddings(
        self,
        qa_pairs: list[dict],
        show_progress: bool = True,
    ) -> list[EmbeddingResult]:
        """Generate embeddings for Q&A pairs.

        Args:
            qa_pairs: List of Q&A pairs (question, answer, related_verses, keywords)
            show_progress: Show progress bar

        Returns:
            List of embedding results

        Raises:
            ValueError: If qa_pairs list is empty
        """
        if not qa_pairs:
            raise ValueError("Cannot generate embeddings: qa_pairs list is empty")

        logger.info(f"Generating embeddings for {len(qa_pairs)} Q&A pairs...")

        chunks = []
        for idx, qa in enumerate(qa_pairs):
            # Create embedding text
            embedding_text = QAEmbeddingTemplate.create(
                question=qa["question"],
                answer=qa.get("answer", ""),
                related_verses=qa.get("related_verses", []),
                keywords=qa.get("keywords", []),
            )

            # Parse chapter/verse from first related verse
            chapter = 1
            verse_number = 1
            if qa.get("related_verses"):
                first_verse = qa["related_verses"][0]
                # Parse "BG2.47" format
                if "." in first_verse:
                    parts = first_verse.replace("BG", "").split(".")
                    chapter = int(parts[0])
                    verse_number = int(parts[1])

            # Get verse_id, handle empty related_verses
            related_verses = qa.get("related_verses", [])
            verse_id = related_verses[0] if related_verses else "BG1.1"

            chunk = EmbeddingChunk(
                chunk_id=f"qa_{idx}",
                verse_id=verse_id,
                embedding_text=embedding_text,
                original_text=qa["question"],
                type="qa",
                chapter=chapter,
                verse_number=verse_number,
                language=qa.get("language", "en"),
                chapter_theme=self._get_chapter_theme(chapter),
                verse_keywords=qa.get("keywords", []),
                primary_concepts=qa.get("keywords", []),
                chunk_size=len(embedding_text),
                chunk_quality="optimal",
            )
            chunks.append(chunk)

        # Generate embeddings
        results = self._generate_embeddings_batch(
            chunks=chunks,
            desc="Q&A",
            show_progress=show_progress,
        )

        logger.info(f"Generated {len(results)} Q&A embeddings")
        return results

    def _generate_embeddings_batch(
        self,
        chunks: list[EmbeddingChunk],
        desc: str = "Embeddings",
        show_progress: bool = True,
    ) -> list[EmbeddingResult]:
        """Generate embeddings in batches with caching and checkpointing.

        Args:
            chunks: List of embedding chunks
            desc: Description for progress bar
            show_progress: Show progress bar

        Returns:
            List of embedding results
        """
        results = []
        model_name = self.embedder.get_model_name()

        # Process in batches
        for i in tqdm(
            range(0, len(chunks), self.batch_size),
            desc=f"Generating {desc}",
            disable=not show_progress,
        ):
            batch_chunks = chunks[i : i + self.batch_size]
            batch_texts = [chunk.embedding_text for chunk in batch_chunks]

            # Check cache
            cached_embeddings = self.cache.get_batch(batch_texts, model_name)

            # Identify texts that need embedding
            texts_to_embed = []
            texts_to_embed_indices = []
            for idx, text in enumerate(batch_texts):
                if idx not in cached_embeddings:
                    texts_to_embed.append(text)
                    texts_to_embed_indices.append(idx)

            # Generate embeddings for uncached texts
            if texts_to_embed:
                new_embeddings = self.embedder.embed(texts_to_embed)
                # Cache new embeddings
                self.cache.set_batch(texts_to_embed, new_embeddings, model_name)
            else:
                new_embeddings = []

            # Combine cached and new embeddings
            batch_embeddings = []
            new_emb_idx = 0
            for idx in range(len(batch_texts)):
                if idx in cached_embeddings:
                    batch_embeddings.append(cached_embeddings[idx])
                else:
                    batch_embeddings.append(new_embeddings[new_emb_idx])
                    new_emb_idx += 1

            # Create results
            for chunk, embedding in zip(batch_chunks, batch_embeddings):
                result = EmbeddingResult(
                    chunk_id=chunk.chunk_id,
                    embedding=embedding,
                    metadata={
                        "verse_id": chunk.verse_id,
                        "type": chunk.type,
                        "chapter": chunk.chapter,
                        "verse_number": chunk.verse_number,
                        "author": chunk.author,
                        "language": chunk.language,
                        "keywords": ", ".join(chunk.primary_concepts),
                    },
                    embedding_model=model_name,
                )
                results.append(result)

            # Checkpoint
            if len(results) % self.checkpoint_frequency == 0 and len(results) > 0:
                self._save_checkpoint(results, desc)

        return results

    def _save_checkpoint(self, results: list[EmbeddingResult], desc: str):
        """Save checkpoint of embeddings.

        Args:
            results: Embedding results to checkpoint
            desc: Description for checkpoint file
        """
        checkpoint_file = self.checkpoint_dir / f"checkpoint_{desc}_{len(results)}.json"

        data = {
            "count": len(results),
            "model": self.embedder.get_model_name(),
            "results": [
                {
                    "chunk_id": r.chunk_id,
                    "embedding": r.embedding,
                    "metadata": r.metadata,
                }
                for r in results
            ],
        }

        with open(checkpoint_file, "w") as f:
            json.dump(data, f)

        logger.info(f"Saved checkpoint: {checkpoint_file}")

    def _get_chapter_theme(self, chapter: int) -> str:
        """Get theme for a chapter.

        Args:
            chapter: Chapter number (1-18)

        Returns:
            Chapter theme
        """
        themes = {
            1: "Arjuna's Dilemma",
            2: "Sankhya Yoga - Knowledge",
            3: "Karma Yoga - Action",
            4: "Jnana Yoga - Wisdom",
            5: "Karma Sannyasa Yoga - Renunciation",
            6: "Dhyana Yoga - Meditation",
            7: "Jnana Vijnana Yoga - Knowledge & Wisdom",
            8: "Aksara Brahma Yoga - Imperishable",
            9: "Raja Vidya Raja Guhya Yoga - Royal Knowledge",
            10: "Vibhuti Yoga - Divine Manifestations",
            11: "Visvarupa Darshana Yoga - Universal Form",
            12: "Bhakti Yoga - Devotion",
            13: "Kshetra Kshetrajna Vibhaga Yoga - Field & Knower",
            14: "Gunatraya Vibhaga Yoga - Three Gunas",
            15: "Purushottama Yoga - Supreme Person",
            16: "Daivasura Sampad Vibhaga Yoga - Divine & Demoniac",
            17: "Shraddhatraya Vibhaga Yoga - Three Types of Faith",
            18: "Moksha Sannyasa Yoga - Liberation",
        }
        return themes.get(chapter, "Unknown")
