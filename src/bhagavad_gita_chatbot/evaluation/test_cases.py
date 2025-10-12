"""Curated test cases for LangSmith evaluation datasets.

This module extracts representative test cases from the existing test suite
for Tasks 2.1-2.4 and formats them as TaskTestCase objects for LangSmith datasets.

Structure:
- Each task gets 50 curated examples
- Examples cover: happy path, edge cases, error conditions
- Inputs/outputs match actual test behavior
"""

from bhagavad_gita_chatbot.evaluation.langsmith_datasets import TaskTestCase


def curate_task_2_1_test_cases() -> list[TaskTestCase]:
    """Curate test cases for Task 2.1: Data Parsing & Validation.

    Returns:
        List of 50 TaskTestCase objects covering:
        - Verse parsing (individual and batch)
        - Chapter parsing
        - Commentary extraction
        - Data validation
        - Error handling
    """
    test_cases = []

    # Category 1: Basic verse parsing (10 tests)
    verse_ids = ["BG2.47", "BG3.35", "BG6.5", "BG18.78", "BG1.1", "BG4.7", "BG7.14", "BG9.22", "BG11.50", "BG15.1"]
    for verse_id in verse_ids:
        chapter, verse = verse_id.replace("BG", "").split(".")
        test_cases.append(
            TaskTestCase(
                task_id="2.1",
                test_name=f"test_parse_verse_{verse_id}",
                inputs={"verse_id": verse_id},
                expected_output={
                    "verse_id": verse_id,
                    "chapter": int(chapter),
                    "verse": int(verse),
                    "has_sanskrit": True,
                    "has_transliteration": True,
                },
                metadata={"category": "verse_parsing", "test_type": "unit"},
            )
        )

    # Category 2: Chapter parsing (10 tests)
    for chapter_num in range(1, 11):
        test_cases.append(
            TaskTestCase(
                task_id="2.1",
                test_name=f"test_parse_chapter_{chapter_num}",
                inputs={"chapter": chapter_num},
                expected_output={
                    "chapter": chapter_num,
                    "has_sanskrit_name": True,
                    "has_english_name": True,
                    "has_summary": True,
                    "verse_count_valid": True,
                },
                metadata={"category": "chapter_parsing", "test_type": "unit"},
            )
        )

    # Category 3: Commentary extraction (10 tests)
    scholars = [
        "MS",  # Madhvacharya
        "Siva",  # Sivananda
        "Prabhu",  # Purushottam
        "Chinmay",  # Chinmayananda
        "Jaya",  # Jayadayal
        "Vallabh",  # Vallabhacharya
        "Ramanuja",  # Ramanuja
        "Abhinav",  # Abhinavgupta
        "Shankara",  # Shankaracharya
        "Anand",  # Anandgiri
    ]
    for scholar_code in scholars:
        test_cases.append(
            TaskTestCase(
                task_id="2.1",
                test_name=f"test_extract_commentary_{scholar_code}",
                inputs={"verse_id": "BG2.47", "scholar_code": scholar_code},
                expected_output={
                    "has_commentary": True,
                    "scholar": scholar_code,
                    "has_english_translation": True,
                    "has_english_commentary": True,
                },
                metadata={"category": "commentary_extraction", "test_type": "unit"},
            )
        )

    # Category 4: Data validation (10 tests)
    validation_scenarios = [
        ("verse_count", {"total_verses": 719}, {"is_valid": True}),
        ("chapter_count", {"total_chapters": 18}, {"is_valid": True}),
        ("verse_structure", {"verse_id": "BG2.47"}, {"has_required_fields": True}),
        ("commentary_structure", {"scholar": "MS"}, {"has_required_fields": True}),
        ("verse_id_format", {"verse_id": "BG2.47"}, {"format_valid": True}),
        ("chapter_range", {"chapter": 1}, {"in_range": True}),
        ("chapter_range", {"chapter": 18}, {"in_range": True}),
        ("sanskrit_text_present", {"verse_id": "BG2.47"}, {"has_sanskrit": True}),
        ("transliteration_present", {"verse_id": "BG3.35"}, {"has_iast": True}),
        ("multilingual_content", {"verse_id": "BG6.5"}, {"has_english": True, "has_hindi": True}),
    ]
    for scenario_name, inputs, expected in validation_scenarios:
        test_cases.append(
            TaskTestCase(
                task_id="2.1",
                test_name=f"test_validate_{scenario_name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "validation", "test_type": "integration"},
            )
        )

    # Category 5: Error handling (10 tests)
    error_scenarios = [
        ("invalid_verse_id", {"verse_id": "BG99.99"}, {"error": "VerseNotFound"}),
        ("invalid_chapter", {"chapter": 99}, {"error": "ChapterNotFound"}),
        ("malformed_verse_id", {"verse_id": "INVALID"}, {"error": "InvalidFormat"}),
        ("missing_verse_file", {"verse_id": "BG1.999"}, {"error": "FileNotFound"}),
        ("missing_commentary", {"verse_id": "BG1.1", "scholar": "INVALID"}, {"error": "CommentaryNotFound"}),
        ("negative_chapter", {"chapter": -1}, {"error": "InvalidChapter"}),
        ("zero_chapter", {"chapter": 0}, {"error": "InvalidChapter"}),
        ("negative_verse", {"verse_id": "BG2.-1"}, {"error": "InvalidVerse"}),
        ("empty_verse_id", {"verse_id": ""}, {"error": "EmptyInput"}),
        ("null_inputs", {"verse_id": None}, {"error": "NullInput"}),
    ]
    for scenario_name, inputs, expected in error_scenarios:
        test_cases.append(
            TaskTestCase(
                task_id="2.1",
                test_name=f"test_error_{scenario_name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "error_handling", "test_type": "unit"},
            )
        )

    return test_cases


def curate_task_2_2_test_cases() -> list[TaskTestCase]:
    """Curate test cases for Task 2.2: Commentary Preprocessing.

    Returns:
        List of 50 TaskTestCase objects covering:
        - Text normalization (Devanagari, IAST, English)
        - Flattened index creation
        - Chunk extraction
        - Language detection
        - Multi-scholar processing
    """
    test_cases = []

    # Category 1: Text normalization - Devanagari (10 tests)
    devanagari_samples = [
        ("simple", "कर्म", "कर्म"),
        ("with_virama", "श्रीभगवान्", "श्रीभगवान्"),
        ("with_numbers", "अध्याय २", "अध्याय २"),
        ("with_punctuation", "।।गीता।।", "।।गीता।।"),
        ("mixed_whitespace", "धर्म    क्षेत्रे", "धर्म क्षेत्रे"),
        ("newlines", "कर्म\n\nयोग", "कर्म योग"),
        ("tabs", "भक्ति\t\tयोग", "भक्ति योग"),
        ("unicode_nfc", "प्रेम", "प्रेम"),  # NFC normalization
        ("extra_spaces", "  गीता  ", "गीता"),
        ("mixed_content", "श्रीमद् भगवद् गीता", "श्रीमद् भगवद् गीता"),
    ]
    for name, input_text, expected_output in devanagari_samples:
        test_cases.append(
            TaskTestCase(
                task_id="2.2",
                test_name=f"test_normalize_devanagari_{name}",
                inputs={"text": input_text, "language": "hi"},
                expected_output={"normalized_text": expected_output},
                metadata={"category": "text_normalization", "language": "devanagari"},
            )
        )

    # Category 2: Text normalization - IAST transliteration (10 tests)
    iast_samples = [
        ("simple", "karma", "karma"),
        ("with_diacritics", "kārma", "kārma"),
        ("long_vowels", "yogaḥ", "yogaḥ"),
        ("retroflex", "ṭīkā", "ṭīkā"),
        ("nasals", "śaṅkara", "śaṅkara"),
        ("mixed", "bhagavad-gītā", "bhagavad-gītā"),
        ("uppercase", "KARMA", "KARMA"),
        ("mixed_case", "Kṛṣṇa", "Kṛṣṇa"),
        ("with_spaces", "  karma  yoga  ", "karma yoga"),
        ("with_numbers", "adhyāya 2", "adhyāya 2"),
    ]
    for name, input_text, expected_output in iast_samples:
        test_cases.append(
            TaskTestCase(
                task_id="2.2",
                test_name=f"test_normalize_iast_{name}",
                inputs={"text": input_text, "language": "sa"},
                expected_output={"normalized_text": expected_output},
                metadata={"category": "text_normalization", "language": "iast"},
            )
        )

    # Category 3: Flattened index creation (10 tests)
    for i in range(1, 11):
        test_cases.append(
            TaskTestCase(
                task_id="2.2",
                test_name=f"test_flatten_commentary_chapter_{i}",
                inputs={"chapter": i, "verse_range": "all"},
                expected_output={
                    "chunk_count": ">0",  # String to indicate it should be greater than 0
                    "has_verse_context": True,
                    "has_author_field": True,
                    "has_language_field": True,
                },
                metadata={"category": "flattened_index", "chapter": i},
            )
        )

    # Category 4: Chunk quality (10 tests)
    chunk_scenarios = [
        (
            "short_chunk",
            {"text": "Karma is action.", "verse_id": "BG2.47"},
            {"quality": "short", "needs_enrichment": True},
        ),
        ("optimal_chunk", {"text": "A" * 500, "verse_id": "BG3.35"}, {"quality": "optimal", "needs_enrichment": False}),
        ("long_chunk", {"text": "A" * 1500, "verse_id": "BG6.5"}, {"quality": "long", "needs_splitting": True}),
        ("very_short", {"text": "Action.", "verse_id": "BG7.14"}, {"quality": "very_short", "needs_enrichment": True}),
        ("empty_chunk", {"text": "", "verse_id": "BG9.22"}, {"quality": "empty", "is_valid": False}),
        ("whitespace_only", {"text": "   ", "verse_id": "BG11.50"}, {"quality": "empty", "is_valid": False}),
        ("multilingual", {"text": "Karma कर्म", "verse_id": "BG15.1"}, {"quality": "mixed", "has_devanagari": True}),
        (
            "transliteration",
            {"text": "kārma yoga", "verse_id": "BG4.7"},
            {"quality": "transliteration", "has_diacritics": True},
        ),
        (
            "english_only",
            {"text": "Action without attachment", "verse_id": "BG18.78"},
            {"quality": "english", "language": "en"},
        ),
        ("sanskrit_only", {"text": "कर्मण्येवाधिकारस्ते", "verse_id": "BG2.47"}, {"quality": "sanskrit", "language": "sa"}),
    ]
    for name, inputs, expected in chunk_scenarios:
        test_cases.append(
            TaskTestCase(
                task_id="2.2",
                test_name=f"test_chunk_quality_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "chunk_quality"},
            )
        )

    # Category 5: Multi-scholar processing (10 tests)
    for scholar in ["MS", "Siva", "Prabhu", "Chinmay", "Jaya", "Vallabh", "Ramanuja", "Abhinav", "Shankara", "Anand"]:
        test_cases.append(
            TaskTestCase(
                task_id="2.2",
                test_name=f"test_scholar_chunks_{scholar}",
                inputs={"scholar": scholar, "verse_id": "BG2.47"},
                expected_output={
                    "has_chunks": True,
                    "author_field": scholar,
                    "chunk_count": ">0",
                },
                metadata={"category": "multi_scholar", "scholar": scholar},
            )
        )

    return test_cases


def curate_task_2_3_test_cases() -> list[TaskTestCase]:
    """Curate test cases for Task 2.3: Embedding Generation.

    Returns:
        List of 50 TaskTestCase objects covering:
        - Cross-lingual retrieval
        - Author-specific search
        - Chunk size optimization
        - Embedding quality
        - Template generation
    """
    test_cases = []

    # Category 1: Cross-lingual retrieval (10 tests)
    cross_lingual_queries = [
        (
            "hindi_to_english",
            {"query": "कर्म योग क्या है?", "target_language": "en"},
            {"retrieval_accuracy": ">=0.85", "top_match_language": "en"},
        ),
        (
            "english_to_hindi",
            {"query": "What is karma yoga?", "target_language": "hi"},
            {"retrieval_accuracy": ">=0.85", "top_match_language": "hi"},
        ),
        (
            "sanskrit_to_english",
            {"query": "कर्मण्येवाधिकारस्ते", "target_language": "en"},
            {"retrieval_accuracy": ">=0.90", "verse_id": "BG2.47"},
        ),
        (
            "transliteration_search",
            {"query": "karmanyevadhikaraste", "target_language": "sa"},
            {"retrieval_accuracy": ">=0.85", "verse_id": "BG2.47"},
        ),
        ("mixed_language", {"query": "karma कर्म action", "target_language": "any"}, {"retrieval_accuracy": ">=0.80"}),
        (
            "english_concept",
            {"query": "selfless action", "target_language": "hi"},
            {"retrieval_accuracy": ">=0.85", "concept": "nishkama_karma"},
        ),
        (
            "hindi_concept",
            {"query": "निष्काम कर्म", "target_language": "en"},
            {"retrieval_accuracy": ">=0.85", "concept": "nishkama_karma"},
        ),
        (
            "philosophical_term_hi",
            {"query": "आत्मा", "target_language": "en"},
            {"retrieval_accuracy": ">=0.85", "concept": "atman"},
        ),
        (
            "philosophical_term_en",
            {"query": "self", "target_language": "hi"},
            {"retrieval_accuracy": ">=0.85", "concept": "atman"},
        ),
        (
            "verse_reference",
            {"query": "chapter 2 verse 47", "target_language": "any"},
            {"retrieval_accuracy": ">=0.90", "verse_id": "BG2.47"},
        ),
    ]
    for name, inputs, expected in cross_lingual_queries:
        test_cases.append(
            TaskTestCase(
                task_id="2.3",
                test_name=f"test_cross_lingual_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "cross_lingual_retrieval"},
            )
        )

    # Category 2: Author-specific search (10 tests)
    author_queries = [
        (
            "shankaracharya",
            {"query": "Shankaracharya on karma", "author": "Shankara"},
            {"retrieval_accuracy": ">=0.90", "author_match": "Shankara"},
        ),
        (
            "madhvacharya",
            {"query": "Madhva's interpretation", "author": "MS"},
            {"retrieval_accuracy": ">=0.90", "author_match": "MS"},
        ),
        (
            "ramanuja",
            {"query": "Ramanuja's commentary on devotion", "author": "Ramanuja"},
            {"retrieval_accuracy": ">=0.90", "author_match": "Ramanuja"},
        ),
        (
            "sivananda",
            {"query": "Sivananda on yoga", "author": "Siva"},
            {"retrieval_accuracy": ">=0.90", "author_match": "Siva"},
        ),
        (
            "chinmayananda",
            {"query": "Chinmayananda's explanation", "author": "Chinmay"},
            {"retrieval_accuracy": ">=0.90", "author_match": "Chinmay"},
        ),
        (
            "author_comparison",
            {"query": "Shankara vs Madhva on karma", "authors": ["Shankara", "MS"]},
            {"retrieval_count": ">=2", "distinct_authors": True},
        ),
        (
            "author_style",
            {"query": "vedantic interpretation", "expected_author": "Shankara"},
            {"author_match": "Shankara", "confidence": ">=0.85"},
        ),
        (
            "author_implicit",
            {"query": "non-dualistic view", "expected_author": "Shankara"},
            {"author_match": "Shankara", "confidence": ">=0.80"},
        ),
        (
            "devotional_commentary",
            {"query": "bhakti path", "expected_author": "Ramanuja"},
            {"author_match": "Ramanuja", "confidence": ">=0.80"},
        ),
        (
            "practical_yoga",
            {"query": "practical yoga techniques", "expected_author": "Siva"},
            {"author_match": "Siva", "confidence": ">=0.80"},
        ),
    ]
    for name, inputs, expected in author_queries:
        test_cases.append(
            TaskTestCase(
                task_id="2.3",
                test_name=f"test_author_search_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "author_specific_search"},
            )
        )

    # Category 3: Chunk size optimization (10 tests)
    chunk_optimization_cases = [
        (
            "short_22_chars",
            {"text": "Action is superior.", "length": 22},
            {"quality_score": ">=0.80", "enriched": True},
        ),
        ("short_50_chars", {"text": "A" * 50, "length": 50}, {"quality_score": ">=0.80", "enriched": True}),
        ("short_99_chars", {"text": "A" * 99, "length": 99}, {"quality_score": ">=0.80", "enriched": True}),
        ("optimal_100_chars", {"text": "A" * 100, "length": 100}, {"quality_score": ">=0.85", "enriched": False}),
        ("optimal_500_chars", {"text": "A" * 500, "length": 500}, {"quality_score": ">=0.90", "enriched": False}),
        ("optimal_1200_chars", {"text": "A" * 1200, "length": 1200}, {"quality_score": ">=0.85", "enriched": False}),
        ("long_1300_chars", {"text": "A" * 1300, "length": 1300}, {"quality_score": ">=0.80", "split_required": True}),
        ("long_2000_chars", {"text": "A" * 2000, "length": 2000}, {"quality_score": ">=0.75", "split_count": ">=2"}),
        (
            "very_long_5000_chars",
            {"text": "A" * 5000, "length": 5000},
            {"quality_score": ">=0.70", "split_count": ">=4"},
        ),
        (
            "context_enrichment",
            {"text": "Karma.", "verse_id": "BG2.47"},
            {"enriched": True, "quality_improvement": ">=0.30"},
        ),
    ]
    for name, inputs, expected in chunk_optimization_cases:
        test_cases.append(
            TaskTestCase(
                task_id="2.3",
                test_name=f"test_chunk_optimization_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "chunk_optimization"},
            )
        )

    # Category 4: Embedding quality metrics (10 tests)
    quality_metrics = [
        (
            "verse_completeness",
            {"verse_id": "BG2.47"},
            {"has_sanskrit": True, "has_transliteration": True, "has_translations": True},
        ),
        (
            "commentary_richness",
            {"commentary_chunk": "sample", "author": "Shankara"},
            {"has_author": True, "has_verse_context": True, "has_keywords": True},
        ),
        ("embedding_dimensions", {"text": "sample"}, {"dimension": 1024, "model": "multilingual-e5-large"}),
        ("normalization", {"text": "sample", "normalize": True}, {"normalized": True, "vector_norm": "~1.0"}),
        (
            "batch_consistency",
            {"texts": ["A", "B", "C"], "batch_size": 3},
            {"embedding_count": 3, "consistent_dimensions": True},
        ),
        (
            "multilingual_space",
            {"texts": ["karma", "कर्म"], "languages": ["en", "hi"]},
            {"same_embedding_space": True, "cosine_similarity": ">=0.70"},
        ),
        (
            "semantic_similarity",
            {"text1": "karma yoga", "text2": "path of action"},
            {"similarity": ">=0.85", "semantically_related": True},
        ),
        (
            "keyword_extraction",
            {"text": "karma yoga selfless action"},
            {"keywords": ["karma", "yoga", "action"], "count": ">=3"},
        ),
        ("cache_hit_rate", {"texts": ["A", "A", "B"], "use_cache": True}, {"cache_hits": 1, "cache_misses": 2}),
        (
            "embedding_speed",
            {"texts": ["A"] * 32, "batch_size": 32},
            {"time_per_text": "<=0.5s", "batch_processed": True},
        ),
    ]
    for name, inputs, expected in quality_metrics:
        test_cases.append(
            TaskTestCase(
                task_id="2.3",
                test_name=f"test_embedding_quality_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "embedding_quality"},
            )
        )

    # Category 5: Template generation (10 tests)
    template_tests = [
        (
            "verse_template",
            {"verse_id": "BG2.47"},
            {"includes_chapter": True, "includes_verse_number": True, "includes_sanskrit": True},
        ),
        (
            "commentary_template",
            {"verse_id": "BG2.47", "author": "Shankara"},
            {"includes_verse_context": True, "includes_author": True, "includes_commentary": True},
        ),
        (
            "qa_template",
            {"question": "What is karma?", "answer": "Action..."},
            {"includes_question": True, "includes_answer": True, "includes_related_verses": True},
        ),
        (
            "multilingual_verse",
            {"verse_id": "BG2.47"},
            {
                "includes_sanskrit": True,
                "includes_transliteration": True,
                "includes_english": True,
                "includes_hindi": True,
            },
        ),
        (
            "keyword_inclusion",
            {"text": "karma yoga", "keywords": ["karma", "yoga"]},
            {"keywords_in_template": True, "keyword_count": 2},
        ),
        (
            "verse_anchor",
            {"commentary_chunk": "sample", "verse_id": "BG2.47"},
            {"verse_reference_included": True, "verse_translation_included": True},
        ),
        (
            "author_prominence",
            {"author": "Shankaracharya", "commentary": "sample"},
            {"author_in_template": True, "author_position": "early"},
        ),
        (
            "content_type_label",
            {"content": "translation", "type": "translation"},
            {"type_labeled": True, "label": "translation"},
        ),
        ("chapter_verse_format", {"chapter": 2, "verse": 47}, {"format": "BG2.47", "formatted_correctly": True}),
        (
            "concept_tagging",
            {"text": "selfless action", "concepts": ["nishkama_karma"]},
            {"concepts_tagged": True, "concept_count": ">=1"},
        ),
    ]
    for name, inputs, expected in template_tests:
        test_cases.append(
            TaskTestCase(
                task_id="2.3",
                test_name=f"test_template_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "template_generation"},
            )
        )

    return test_cases


def curate_task_2_4_test_cases() -> list[TaskTestCase]:
    """Curate test cases for Task 2.4: Vector Database Indexing & Backup.

    Returns:
        List of 50 TaskTestCase objects covering:
        - Vector indexing
        - Semantic search
        - Metadata filtering
        - Backup creation
        - Backup restoration
    """
    test_cases = []

    # Category 1: Vector indexing (10 tests)
    indexing_scenarios = [
        (
            "index_single_verse",
            {"verse_id": "BG2.47", "embedding": [0.1] * 1024},
            {"indexed": True, "collection": "verses"},
        ),
        (
            "index_batch_verses",
            {"verse_ids": [f"BG2.{i}" for i in range(1, 11)], "batch_size": 10},
            {"indexed_count": 10, "failed_count": 0},
        ),
        (
            "index_commentary",
            {"commentary_chunk": "sample", "embedding": [0.1] * 1024},
            {"indexed": True, "collection": "commentaries"},
        ),
        (
            "index_qa_pair",
            {"question": "What is karma?", "answer": "Action", "embedding": [0.1] * 1024},
            {"indexed": True, "collection": "qa"},
        ),
        (
            "index_with_metadata",
            {"text": "sample", "metadata": {"chapter": 2, "author": "Shankara"}},
            {"indexed": True, "metadata_preserved": True},
        ),
        (
            "index_duplicate_handling",
            {"verse_id": "BG2.47", "reindex": True},
            {"updated": True, "duplicate_handled": True},
        ),
        (
            "index_validation",
            {"verse_id": "BG2.47", "embedding_dim": 1024},
            {"dimension_valid": True, "metadata_valid": True},
        ),
        (
            "index_large_batch",
            {"batch_size": 1000, "embedding_count": 1000},
            {"indexed_count": 1000, "batch_processing": True},
        ),
        (
            "index_multilingual",
            {"verse_id": "BG2.47", "languages": ["en", "hi", "sa"]},
            {"indexed": True, "multilingual": True},
        ),
        (
            "index_with_checkpointing",
            {"batch_size": 100, "checkpoint_every": 1000},
            {"checkpoint_created": True, "resumable": True},
        ),
    ]
    for name, inputs, expected in indexing_scenarios:
        test_cases.append(
            TaskTestCase(
                task_id="2.4",
                test_name=f"test_indexing_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "vector_indexing"},
            )
        )

    # Category 2: Semantic search (10 tests)
    search_scenarios = [
        ("search_verse", {"query": "karma yoga", "top_k": 5}, {"result_count": 5, "relevance_score": ">=0.70"}),
        (
            "search_with_threshold",
            {"query": "selfless action", "threshold": 0.85},
            {"all_results_above_threshold": True},
        ),
        (
            "search_author_filter",
            {"query": "karma", "author": "Shankara"},
            {"author_matches": True, "result_count": ">=1"},
        ),
        ("search_chapter_filter", {"query": "duty", "chapter": 2}, {"chapter_matches": True, "result_count": ">=1"}),
        (
            "search_multilingual",
            {"query": "कर्म योग", "language": "hi"},
            {"cross_lingual_retrieval": True, "result_count": ">=1"},
        ),
        ("search_exact_verse", {"verse_id": "BG2.47", "exact": True}, {"exact_match": True, "verse_id": "BG2.47"}),
        ("search_similarity_range", {"query": "action", "min_score": 0.70, "max_score": 0.90}, {"all_in_range": True}),
        (
            "search_empty_results",
            {"query": "nonexistent_term_xyz", "threshold": 0.99},
            {"result_count": 0, "no_errors": True},
        ),
        (
            "search_with_reranking",
            {"query": "karma", "rerank": True, "top_k": 10},
            {"reranked": True, "top_result_confidence": ">=0.85"},
        ),
        (
            "search_hybrid",
            {"query": "karma", "metadata_filters": {"chapter": 2}, "semantic": True},
            {"hybrid_results": True, "filtered": True},
        ),
    ]
    for name, inputs, expected in search_scenarios:
        test_cases.append(
            TaskTestCase(
                task_id="2.4",
                test_name=f"test_search_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "semantic_search"},
            )
        )

    # Category 3: Metadata filtering (10 tests)
    filter_scenarios = [
        ("filter_by_chapter", {"chapter": 2}, {"result_count": ">=1", "all_chapter_2": True}),
        ("filter_by_author", {"author": "Shankara"}, {"result_count": ">=1", "all_author_shankara": True}),
        ("filter_by_language", {"language": "hi"}, {"result_count": ">=1", "all_language_hindi": True}),
        ("filter_by_content_type", {"content_type": "commentary"}, {"result_count": ">=1", "all_commentary": True}),
        ("filter_chapter_range", {"chapter_min": 1, "chapter_max": 5}, {"result_count": ">=1", "all_in_range": True}),
        (
            "filter_multiple_authors",
            {"authors": ["Shankara", "Ramanuja"]},
            {"result_count": ">=2", "distinct_authors": True},
        ),
        (
            "filter_and_search",
            {"query": "karma", "chapter": 2, "author": "Shankara"},
            {"filtered_and_searched": True, "result_count": ">=1"},
        ),
        (
            "filter_by_verse_range",
            {"verse_min": "BG2.1", "verse_max": "BG2.10"},
            {"result_count": ">=1", "all_in_verse_range": True},
        ),
        ("filter_no_results", {"chapter": 99}, {"result_count": 0, "no_errors": True}),
        (
            "filter_complex_query",
            {"chapter": 2, "author": "Shankara", "language": "en", "content_type": "commentary"},
            {"all_conditions_met": True},
        ),
    ]
    for name, inputs, expected in filter_scenarios:
        test_cases.append(
            TaskTestCase(
                task_id="2.4",
                test_name=f"test_filter_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "metadata_filtering"},
            )
        )

    # Category 4: Backup creation (10 tests)
    backup_scenarios = [
        (
            "create_basic_backup",
            {"db_path": "./data/chroma", "backup_dir": "./data/backups"},
            {"backup_created": True, "has_timestamp": True},
        ),
        (
            "backup_with_compression",
            {"db_path": "./data/chroma", "compression": "gz"},
            {"compressed": True, "compression_ratio": ">=0.5"},
        ),
        (
            "backup_validation",
            {"backup_path": "backup.tar.gz"},
            {"valid": True, "has_sqlite": True, "has_hnsw_index": True},
        ),
        (
            "backup_metadata",
            {"backup_path": "backup.tar.gz"},
            {"has_metadata": True, "has_size_mb": True, "has_created_at": True},
        ),
        ("backup_large_db", {"db_path": "./data/chroma", "size_mb": 100}, {"backup_created": True, "time": "<=5s"}),
        ("backup_empty_db", {"db_path": "./data/chroma_empty"}, {"backup_created": True, "size_mb": "~0"}),
        ("backup_with_error", {"db_path": "./nonexistent"}, {"error": "DBNotFound", "backup_created": False}),
        (
            "backup_filename_format",
            {"db_path": "./data/chroma"},
            {"filename_format": "chroma_backup_YYYYMMDD_HHMMSS.tar.gz", "valid": True},
        ),
        (
            "backup_incremental",
            {"db_path": "./data/chroma", "incremental": True},
            {"backup_created": True, "incremental": True},
        ),
        ("backup_checksum", {"backup_path": "backup.tar.gz"}, {"has_checksum": True, "checksum_valid": True}),
    ]
    for name, inputs, expected in backup_scenarios:
        test_cases.append(
            TaskTestCase(
                task_id="2.4",
                test_name=f"test_backup_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "backup_creation"},
            )
        )

    # Category 5: Backup restoration (10 tests)
    restore_scenarios = [
        (
            "restore_basic",
            {"backup_path": "backup.tar.gz", "restore_dir": "./data/restored"},
            {"restored": True, "db_functional": True},
        ),
        (
            "restore_validation_before",
            {"backup_path": "backup.tar.gz", "validate": True},
            {"valid": True, "restore_safe": True},
        ),
        (
            "restore_with_cleanup",
            {"backup_path": "backup.tar.gz", "cleanup_before": True},
            {"restored": True, "cleanup_performed": True},
        ),
        (
            "restore_verify_integrity",
            {"backup_path": "backup.tar.gz", "verify": True},
            {"restored": True, "integrity_verified": True},
        ),
        (
            "restore_corrupted_backup",
            {"backup_path": "corrupted.tar.gz"},
            {"error": "CorruptedArchive", "restored": False},
        ),
        ("restore_missing_sqlite", {"backup_path": "incomplete.tar.gz"}, {"error": "MissingSQLite", "restored": False}),
        (
            "restore_large_backup",
            {"backup_path": "large_backup.tar.gz", "size_mb": 100},
            {"restored": True, "time": "<=10s"},
        ),
        (
            "restore_overwrite",
            {"backup_path": "backup.tar.gz", "restore_dir": "./data/chroma", "overwrite": True},
            {"restored": True, "overwritten": True},
        ),
        (
            "restore_to_new_location",
            {"backup_path": "backup.tar.gz", "restore_dir": "./data/new_location"},
            {"restored": True, "new_location": True},
        ),
        (
            "restore_and_search",
            {"backup_path": "backup.tar.gz", "test_query": "karma"},
            {"restored": True, "search_works": True, "result_count": ">=1"},
        ),
    ]
    for name, inputs, expected in restore_scenarios:
        test_cases.append(
            TaskTestCase(
                task_id="2.4",
                test_name=f"test_restore_{name}",
                inputs=inputs,
                expected_output=expected,
                metadata={"category": "backup_restoration"},
            )
        )

    return test_cases
