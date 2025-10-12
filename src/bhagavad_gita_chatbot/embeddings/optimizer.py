"""Chunk size optimization for embedding generation.

Handles three chunk size categories:
- Short chunks (<100 chars, ~2,490): Enrich with verse context
- Optimal chunks (100-1,200 chars, ~14,428): Minimal processing
- Long chunks (>1,200 chars, ~3,895): Semantic splitting with overlap
"""

import logging
import re
from typing import List

from bhagavad_gita_chatbot.data.models import VerseData

logger = logging.getLogger(__name__)


class ChunkOptimizer:
    """Optimizes chunk sizes for better embedding quality."""

    def __init__(
        self,
        min_chunk_size: int = 100,
        max_chunk_size: int = 1200,
        chunk_overlap: int = 100,
    ):
        """Initialize chunk optimizer.

        Args:
            min_chunk_size: Minimum chunk size (default: 100)
            max_chunk_size: Maximum chunk size (default: 1200)
            chunk_overlap: Overlap for split chunks (default: 100)
        """
        self.min_chunk_size = min_chunk_size
        self.max_chunk_size = max_chunk_size
        self.chunk_overlap = chunk_overlap

    def optimize_commentary_chunk(
        self,
        chunk_text: str,
        verse: VerseData,
        author: str,
    ) -> List[str]:
        """Optimize a commentary chunk for embedding generation.

        Args:
            chunk_text: Original commentary text
            verse: Associated verse data for context
            author: Commentary author

        Returns:
            List of optimized chunks (usually 1, but multiple if split)
        """
        chunk_len = len(chunk_text)

        # Case 1: Short chunk - enrich with verse context
        if chunk_len < self.min_chunk_size:
            logger.debug(f"Short chunk ({chunk_len} chars) - enriching with verse context")
            enriched = self._enrich_short_chunk(chunk_text, verse)
            return [enriched]

        # Case 2: Optimal chunk - use as-is with minimal context
        elif chunk_len <= self.max_chunk_size:
            logger.debug(f"Optimal chunk ({chunk_len} chars) - using as-is")
            return [chunk_text]

        # Case 3: Long chunk - split semantically with overlap
        else:
            logger.debug(f"Long chunk ({chunk_len} chars) - splitting semantically")
            split_chunks = self._split_long_chunk(chunk_text, verse)
            return split_chunks

    def _enrich_short_chunk(self, chunk_text: str, verse: VerseData) -> str:
        """Enrich short chunk with verse context.

        Args:
            chunk_text: Short commentary text
            verse: Verse for context

        Returns:
            Enriched chunk text
        """
        # Add verse translation as context
        context = f"{verse.translation_english}\n\n{chunk_text}"
        return context

    def _split_long_chunk(self, chunk_text: str, verse: VerseData) -> List[str]:
        """Split long chunk semantically with overlap.

        Args:
            chunk_text: Long commentary text
            verse: Verse for anchoring sub-chunks

        Returns:
            List of split chunks with verse context
        """
        # Split into sentences (language-aware)
        sentences = self._split_into_sentences(chunk_text)

        chunks = []
        current_chunk = ""
        verse_anchor = f"Chapter {verse.chapter_number} Verse {verse.verse_number}:\n\n"

        for sentence in sentences:
            # Check if adding this sentence would exceed max size
            if len(current_chunk) + len(sentence) > self.max_chunk_size and current_chunk:
                # Save current chunk
                chunks.append(verse_anchor + current_chunk.strip())

                # Start new chunk with overlap (last few sentences)
                overlap_text = self._get_overlap_text(current_chunk)
                current_chunk = overlap_text + sentence + " "
            else:
                current_chunk += sentence + " "

        # Add remaining chunk
        if current_chunk:
            chunks.append(verse_anchor + current_chunk.strip())

        logger.debug(f"Split long chunk into {len(chunks)} sub-chunks")
        return chunks

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences (language-aware).

        Args:
            text: Text to split

        Returns:
            List of sentences
        """
        # Simple sentence splitter (works for English and transliterated Sanskrit)
        # Splits on periods, question marks, exclamation marks followed by space or newline
        sentences = re.split(r"[.!?]+\s+|\n+", text)

        # Filter empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]

        return sentences

    def _get_overlap_text(self, text: str) -> str:
        """Get overlap text for continuity between split chunks.

        Args:
            text: Current chunk text

        Returns:
            Overlap text (last few sentences up to chunk_overlap length)
        """
        # Get last N characters for overlap
        if len(text) <= self.chunk_overlap:
            return text

        # Try to break at sentence boundary
        overlap_text = text[-self.chunk_overlap :]

        # Find first sentence boundary
        first_period = overlap_text.find(". ")
        if first_period > 0:
            overlap_text = overlap_text[first_period + 2 :]

        return overlap_text

    def assess_chunk_quality(self, chunk_size: int) -> str:
        """Assess chunk quality based on size.

        Args:
            chunk_size: Size of chunk in characters

        Returns:
            Quality category: 'brief', 'optimal', or 'detailed'
        """
        if chunk_size < self.min_chunk_size:
            return "brief"
        elif chunk_size <= self.max_chunk_size:
            return "optimal"
        else:
            return "detailed"
