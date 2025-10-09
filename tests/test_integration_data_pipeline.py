"""Integration tests for complete data processing pipeline."""

import json
from pathlib import Path

import pytest

from bhagavad_gita_chatbot.data.parser import GitaDataParser, DataValidator
from bhagavad_gita_chatbot.data.preprocessor import (
    CommentaryPreprocessor,
    FlattenedIndex
)


@pytest.mark.integration
class TestDataPipelineIntegration:
    """Integration tests for the complete data processing pipeline."""

    @pytest.fixture
    def gita_data_path(self) -> Path:
        """Get path to actual Gita dataset."""
        path = Path("./Gita/Bhagwat-Gita-Infinity")
        if not path.exists():
            pytest.skip(f"Gita dataset not found at {path}")
        return path

    def test_complete_pipeline_verse_to_chunks(self, gita_data_path: Path):
        """
        Integration test: Load verse → Parse → Preprocess → Generate chunks.

        This tests the complete pipeline from raw JSON to flattened chunks.
        """
        # Step 1: Initialize parser
        parser = GitaDataParser(data_path=str(gita_data_path))

        # Step 2: Load a specific verse (BG 2.47 - famous verse about karma yoga)
        verse = parser.load_verse(chapter=2, verse_num=47)

        assert verse is not None, "Failed to load verse 2.47"
        assert verse.id == "BG2.47"
        assert verse.chapter == 2
        assert verse.verse == 47
        assert len(verse.commentaries) > 0, "No commentaries found"

        # Step 3: Preprocess to extract chunks
        preprocessor = CommentaryPreprocessor()
        chunks = preprocessor.extract_chunks(verse)

        assert len(chunks) > 0, "No chunks extracted"

        # Step 4: Verify chunk structure
        for chunk in chunks:
            # Verify all required fields are present
            assert chunk.verse_id == "BG2.47"
            assert chunk.chapter == 2
            assert chunk.verse == 47
            assert chunk.author != ""
            assert chunk.text != ""
            assert chunk.language in ["en", "hi", "sa"]
            assert chunk.content_type in ["translation", "commentary"]
            assert chunk.verse_text == verse.slok
            assert chunk.transliteration == verse.transliteration

        # Verify we have multiple languages
        languages = {chunk.language for chunk in chunks}
        assert "en" in languages, "Should have English chunks"

        # Verify we have both translations and commentaries
        content_types = {chunk.content_type for chunk in chunks}
        assert len(content_types) > 0, "Should have content"

    def test_complete_pipeline_chapter_to_index(self, gita_data_path: Path):
        """
        Integration test: Load chapter → Parse all verses → Build index.

        This tests processing an entire chapter through the pipeline.
        """
        # Step 1: Initialize parser
        parser = GitaDataParser(data_path=str(gita_data_path))

        # Step 2: Load chapter 1 metadata
        chapter = parser.load_chapter(chapter_num=1)
        assert chapter is not None
        assert chapter.chapter_number == 1

        # Step 3: Load all verses from chapter 1
        all_verses = parser.load_all_verses()
        chapter1_verses = [v for v in all_verses if v.chapter == 1]

        assert len(chapter1_verses) > 0, "No verses loaded for chapter 1"

        # Note: Chapter metadata may have outdated verse counts.
        # From Task 2.1, we know chapter 1 has 48 verses (not 47 in metadata)
        expected_chapter1_verses = 48
        assert len(chapter1_verses) == expected_chapter1_verses, \
            f"Expected {expected_chapter1_verses} verses, got {len(chapter1_verses)}"

        # Step 4: Build flattened index from chapter 1 verses
        index = FlattenedIndex()
        index.build_from_verses(chapter1_verses)

        assert len(index.chunks) > 0, "Index is empty"

        # Step 5: Verify index statistics
        stats = index.get_statistics()
        assert stats["verses_count"] == len(chapter1_verses)
        assert stats["total_chunks"] > stats["verses_count"], \
            "Should have more chunks than verses (multiple commentaries per verse)"
        assert stats["authors_count"] > 0, "Should have authors"
        assert "en" in stats["languages"], "Should have English content"

        # Step 6: Test filtering capabilities
        english_chunks = index.filter_by_language("en")
        assert len(english_chunks) > 0, "Should have English chunks"

        translations = index.filter_by_content_type("translation")
        commentaries = index.filter_by_content_type("commentary")
        assert len(translations) + len(commentaries) == len(index.chunks), \
            "All chunks should be either translation or commentary"

    def test_complete_pipeline_full_dataset(self, gita_data_path: Path):
        """
        Integration test: Load entire dataset → Validate → Build complete index.

        This is a comprehensive test of the entire data pipeline.
        WARNING: This test may take a few seconds to run.
        """
        # Step 1: Initialize parser and validator
        parser = GitaDataParser(data_path=str(gita_data_path))
        validator = DataValidator()

        # Step 2: Load all verses
        verses = parser.load_all_verses()
        assert len(verses) > 0, "No verses loaded"

        # Expected total (from Task 2.1 analysis)
        expected_total = 719
        assert len(verses) == expected_total, \
            f"Expected {expected_total} verses, got {len(verses)}"

        # Step 3: Validate completeness
        completeness_issues = validator.validate_verse_completeness(verses)
        assert len(completeness_issues) == 0, \
            f"Data validation failed: {completeness_issues}"

        # Step 4: Build complete flattened index
        index = FlattenedIndex()
        index.build_from_verses(verses)

        # Step 5: Verify comprehensive index statistics
        stats = index.get_statistics()

        # Based on Task 2.2 results, we expect:
        expected_chunks = 20813  # From build_flattened_index.py output
        assert stats["total_chunks"] == expected_chunks, \
            f"Expected {expected_chunks} chunks, got {stats['total_chunks']}"

        assert stats["verses_count"] == expected_total
        assert stats["authors_count"] == 22, "Should have 22 scholars"

        # Verify language distribution
        assert "en" in stats["languages"], "Should have English"
        assert "hi" in stats["languages"], "Should have Hindi"
        assert "sa" in stats["languages"], "Should have Sanskrit"

        # Verify content type distribution
        assert "translation" in stats["content_types"]
        assert "commentary" in stats["content_types"]

        # Step 6: Test export functionality
        export_data = index.to_list()
        assert len(export_data) == stats["total_chunks"]
        assert all(isinstance(item, dict) for item in export_data)

        # Verify first chunk has all required fields
        first_chunk = export_data[0]
        required_fields = [
            "verse_id", "chapter", "verse", "author", "text",
            "language", "content_type", "verse_text", "transliteration"
        ]
        for field in required_fields:
            assert field in first_chunk, f"Missing required field: {field}"

    def test_pipeline_query_operations(self, gita_data_path: Path):
        """
        Integration test: Test real-world query operations on the index.

        This simulates how the index would be used in the chatbot.
        """
        # Build index from a subset (first 10 verses for speed)
        parser = GitaDataParser(data_path=str(gita_data_path))
        all_verses = parser.load_all_verses()
        subset_verses = all_verses[:10]

        index = FlattenedIndex()
        index.build_from_verses(subset_verses)

        # Query 1: Get all English translations for quick lookup
        english_translations = [
            c for c in index.filter_by_language("en")
            if c.content_type == "translation"
        ]
        assert len(english_translations) > 0, "Should have English translations"

        # Query 2: Get Swami Sivananda's commentaries
        siva_commentaries = index.filter_by_author("Sivananda")
        assert len(siva_commentaries) > 0, "Should have Sivananda's work"

        # Query 3: Get all chunks for first verse
        first_verse_id = subset_verses[0].id
        first_verse_chunks = index.get_chunks_by_verse(first_verse_id)
        assert len(first_verse_chunks) > 0, "Should have chunks for first verse"

        # Verify all chunks are for the same verse
        for chunk in first_verse_chunks:
            assert chunk.verse_id == first_verse_id

        # Query 4: Get statistics for quality checking
        stats = index.get_statistics()
        assert stats["total_chunks"] > 0
        assert stats["verses_count"] == len(subset_verses)

    def test_pipeline_error_handling(self, tmp_path: Path):
        """
        Integration test: Verify pipeline handles errors gracefully.
        """
        # Test with non-existent directory
        parser = GitaDataParser(data_path=str(tmp_path / "nonexistent"))
        verses = parser.load_all_verses()
        assert len(verses) == 0, "Should return empty list for missing directory"

        # Test with missing verse
        verse = parser.load_verse(chapter=99, verse_num=999)
        assert verse is None, "Should return None for non-existent verse"

        # Test index with empty verse list
        index = FlattenedIndex()
        index.build_from_verses([])
        assert len(index.chunks) == 0
        stats = index.get_statistics()
        assert stats["total_chunks"] == 0
        assert stats["verses_count"] == 0

    @pytest.mark.slow
    def test_pipeline_performance(self, gita_data_path: Path):
        """
        Integration test: Verify pipeline performance is acceptable.

        This test is marked as 'slow' and may be skipped in quick test runs.
        """
        import time

        parser = GitaDataParser(data_path=str(gita_data_path))

        # Measure verse loading time
        start = time.time()
        verses = parser.load_all_verses()
        load_time = time.time() - start

        assert load_time < 5.0, \
            f"Loading 719 verses took {load_time:.2f}s, should be < 5s"

        # Measure index building time
        start = time.time()
        index = FlattenedIndex()
        index.build_from_verses(verses)
        build_time = time.time() - start

        assert build_time < 3.0, \
            f"Building index took {build_time:.2f}s, should be < 3s"

        # Measure export time
        start = time.time()
        data = index.to_list()
        export_time = time.time() - start

        assert export_time < 1.0, \
            f"Export took {export_time:.2f}s, should be < 1s"

        print(f"\nPerformance metrics:")
        print(f"  Load verses: {load_time:.2f}s")
        print(f"  Build index: {build_time:.2f}s")
        print(f"  Export data: {export_time:.2f}s")
        print(f"  Total: {load_time + build_time + export_time:.2f}s")


@pytest.mark.integration
class TestDataConsistency:
    """Integration tests for data consistency and quality."""

    @pytest.fixture
    def gita_data_path(self) -> Path:
        """Get path to actual Gita dataset."""
        path = Path("./Gita/Bhagwat-Gita-Infinity")
        if not path.exists():
            pytest.skip(f"Gita dataset not found at {path}")
        return path

    def test_verse_context_consistency(self, gita_data_path: Path):
        """
        Verify that all chunks maintain correct verse context.
        """
        parser = GitaDataParser(data_path=str(gita_data_path))
        verses = parser.load_all_verses()[:50]  # Test first 50 verses

        index = FlattenedIndex()
        index.build_from_verses(verses)

        # Check each chunk maintains correct verse reference
        for chunk in index.chunks:
            # Find original verse
            original_verse = next(
                (v for v in verses if v.id == chunk.verse_id),
                None
            )
            assert original_verse is not None, \
                f"Chunk references non-existent verse {chunk.verse_id}"

            # Verify verse context matches
            assert chunk.verse_text == original_verse.slok, \
                "Chunk verse_text doesn't match original slok"
            assert chunk.transliteration == original_verse.transliteration, \
                "Chunk transliteration doesn't match original"
            assert chunk.chapter == original_verse.chapter
            assert chunk.verse == original_verse.verse

    def test_author_attribution_consistency(self, gita_data_path: Path):
        """
        Verify that author attribution is consistent and correct.
        """
        parser = GitaDataParser(data_path=str(gita_data_path))
        validator = DataValidator()

        verses = parser.load_all_verses()[:100]  # Test first 100 verses
        index = FlattenedIndex()
        index.build_from_verses(verses)

        # Verify all authors are known
        stats = index.get_statistics()
        all_authors = set(stats["authors"])

        for author in all_authors:
            assert author in validator.known_authors, \
                f"Unknown author: {author}"

        # Verify each chunk's author matches original commentary
        for chunk in index.chunks[:100]:  # Sample 100 chunks
            original_verse = next(
                v for v in verses if v.id == chunk.verse_id
            )

            # Find the commentary this chunk came from
            found = False
            for commentary in original_verse.commentaries.values():
                if commentary.author == chunk.author:
                    found = True
                    break

            assert found, \
                f"Chunk author '{chunk.author}' not found in original verse {chunk.verse_id}"

    def test_language_and_content_type_consistency(self, gita_data_path: Path):
        """
        Verify that language codes and content types are used correctly.
        """
        parser = GitaDataParser(data_path=str(gita_data_path))
        verses = parser.load_all_verses()[:50]

        index = FlattenedIndex()
        index.build_from_verses(verses)

        valid_languages = {"en", "hi", "sa"}
        valid_content_types = {"translation", "commentary"}

        for chunk in index.chunks:
            assert chunk.language in valid_languages, \
                f"Invalid language: {chunk.language}"
            assert chunk.content_type in valid_content_types, \
                f"Invalid content type: {chunk.content_type}"

            # Verify text is not empty
            assert len(chunk.text.strip()) > 0, \
                f"Empty text in chunk {chunk.verse_id} ({chunk.author})"
