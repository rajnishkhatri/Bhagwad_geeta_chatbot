"""Tests for LangSmith traceable evaluators.

Following TDD principles: Write tests first (RED phase).
"""

from unittest.mock import Mock, patch

from bhagavad_gita_chatbot.evaluation.evaluators import (
    evaluate_backup_operation,
    evaluate_commentary_preprocessing,
    evaluate_embedding_generation,
    evaluate_vector_search,
    evaluate_verse_parsing,
)


class TestVerseParsingEvaluator:
    """Test verse parsing evaluation with LangSmith tracing."""

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.GitaDataParser")
    @patch("bhagavad_gita_chatbot.evaluation.evaluators.traceable")
    def test_evaluate_verse_parsing_basic(self, mock_traceable, mock_parser_class):
        """Test basic verse parsing evaluation."""
        # Mock parser
        mock_parser = Mock()
        mock_verse = Mock()
        mock_verse.verse_id = "BG2.47"
        mock_verse.chapter = 2
        mock_verse.verse = 47
        mock_verse.slok = "कर्मण्येवाधिकारस्ते"
        mock_verse.transliteration = "karmaṇy evādhikāras te"
        mock_verse.model_dump.return_value = {
            "verse_id": "BG2.47",
            "chapter": 2,
            "verse": 47,
            "slok": "कर्मण्येवाधिकारस्ते",
            "transliteration": "karmaṇy evādhikāras te",
        }
        mock_parser.load_verse.return_value = mock_verse
        mock_parser_class.return_value = mock_parser

        # Execute
        result = evaluate_verse_parsing("BG2.47")

        # Verify
        assert result["verse_id"] == "BG2.47"
        assert result["chapter"] == 2
        assert result["verse"] == 47
        mock_parser.load_verse.assert_called_once_with("BG2.47")

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.GitaDataParser")
    def test_evaluate_verse_parsing_with_commentaries(self, mock_parser_class):
        """Test verse parsing with commentary extraction."""
        mock_parser = Mock()
        mock_verse = Mock()
        mock_verse.commentaries = {"MS": Mock(), "Shankara": Mock()}
        mock_verse.model_dump.return_value = {"verse_id": "BG2.47", "commentaries": {"MS": {}, "Shankara": {}}}
        mock_parser.load_verse.return_value = mock_verse
        mock_parser_class.return_value = mock_parser

        result = evaluate_verse_parsing("BG2.47")

        assert "commentaries" in result
        assert len(result["commentaries"]) == 2

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.GitaDataParser")
    def test_evaluate_verse_parsing_not_found(self, mock_parser_class):
        """Test verse parsing with verse not found error."""
        mock_parser = Mock()
        mock_parser.load_verse.side_effect = FileNotFoundError("Verse not found")
        mock_parser_class.return_value = mock_parser

        result = evaluate_verse_parsing("BG99.99")

        assert "error" in result
        assert "not found" in result["error"].lower()


class TestCommentaryPreprocessingEvaluator:
    """Test commentary preprocessing evaluation."""

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.TextNormalizer")
    def test_evaluate_text_normalization(self, mock_normalizer_class):
        """Test text normalization evaluation."""
        mock_normalizer = Mock()
        mock_normalizer.clean_text.return_value = "normalized text"
        mock_normalizer_class.return_value = mock_normalizer

        result = evaluate_commentary_preprocessing(
            text="  unnormalized  text  ", operation="normalize", language="en"
        )

        assert result["operation"] == "normalize"
        assert result["normalized_text"] == "normalized text"
        mock_normalizer.clean_text.assert_called_once()

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.CommentaryPreprocessor")
    def test_evaluate_chunk_extraction(self, mock_preprocessor_class):
        """Test commentary chunk extraction evaluation."""
        mock_preprocessor = Mock()
        mock_verse = Mock()
        mock_chunks = [Mock(chunk_id="chunk1"), Mock(chunk_id="chunk2")]
        mock_preprocessor.extract_commentary_chunks.return_value = mock_chunks
        mock_preprocessor_class.return_value = mock_preprocessor

        result = evaluate_commentary_preprocessing(verse=mock_verse, operation="extract_chunks")

        assert result["operation"] == "extract_chunks"
        assert result["chunk_count"] == 2
        mock_preprocessor.extract_commentary_chunks.assert_called_once_with(mock_verse)

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.FlattenedIndex")
    def test_evaluate_flattened_index_creation(self, mock_index_class):
        """Test flattened index creation evaluation."""
        mock_index = Mock()
        mock_index.chunk_count = 20813
        mock_index.model_dump.return_value = {"chunk_count": 20813, "languages": ["en", "hi", "sa"]}
        mock_index_class.return_value = mock_index

        result = evaluate_commentary_preprocessing(verses=[], operation="create_index")

        assert result["operation"] == "create_index"
        assert result["chunk_count"] == 20813
        assert "languages" in result


class TestEmbeddingGenerationEvaluator:
    """Test embedding generation evaluation."""

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.SentenceTransformerEmbedder")
    def test_evaluate_embedding_basic(self, mock_embedder_class):
        """Test basic embedding generation evaluation."""
        mock_embedder = Mock()
        mock_embedding = [0.1] * 1024
        mock_embedder.embed.return_value = [mock_embedding]
        mock_embedder.dimension = 1024
        mock_embedder.model_name = "multilingual-e5-large"
        mock_embedder_class.return_value = mock_embedder

        result = evaluate_embedding_generation(text="karma yoga", language="en")

        assert result["text"] == "karma yoga"
        assert result["dimension"] == 1024
        assert result["model"] == "multilingual-e5-large"
        assert len(result["embedding"]) == 1024
        mock_embedder.embed.assert_called_once()

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.SentenceTransformerEmbedder")
    def test_evaluate_embedding_multilingual(self, mock_embedder_class):
        """Test multilingual embedding generation."""
        mock_embedder = Mock()
        mock_embedding = [0.2] * 1024
        mock_embedder.embed.return_value = [mock_embedding]
        mock_embedder.dimension = 1024
        mock_embedder_class.return_value = mock_embedder

        result = evaluate_embedding_generation(text="कर्म योग", language="hi")

        assert result["text"] == "कर्म योग"
        assert result["language"] == "hi"
        assert len(result["embedding"]) == 1024

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.EmbeddingGenerator")
    def test_evaluate_verse_embedding_template(self, mock_generator_class):
        """Test verse embedding with context-aware template."""
        mock_generator = Mock()
        mock_verse = Mock(verse_id="BG2.47", chapter=2, verse=47)
        mock_result = Mock(chunk_id="verse_BG2.47", embedding=[0.1] * 1024)
        mock_generator.generate_verse_embeddings.return_value = [mock_result]
        mock_generator_class.return_value = mock_generator

        result = evaluate_embedding_generation(
            verse=mock_verse, operation="generate_verse_embedding", template="context_aware"
        )

        assert result["verse_id"] == "BG2.47"
        assert result["template_used"] == "context_aware"
        assert "embedding" in result


class TestVectorSearchEvaluator:
    """Test vector search evaluation."""

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.ChromaVectorStore")
    def test_evaluate_vector_search_basic(self, mock_db_class):
        """Test basic vector search evaluation."""
        mock_db = Mock()
        mock_results = [
            Mock(chunk_id="BG2.47", similarity_score=0.95, text="karma yoga"),
            Mock(chunk_id="BG3.35", similarity_score=0.88, text="selfless action"),
        ]
        mock_db.search.return_value = mock_results
        mock_db_class.return_value = mock_db

        result = evaluate_vector_search(query="karma yoga", top_k=5)

        assert result["query"] == "karma yoga"
        assert result["result_count"] == 2
        assert result["top_score"] == 0.95
        assert result["top_result_id"] == "BG2.47"
        mock_db.search.assert_called_once()

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.ChromaVectorStore")
    def test_evaluate_search_with_filters(self, mock_db_class):
        """Test search with metadata filters."""
        mock_db = Mock()
        mock_results = [Mock(chunk_id="BG2.47", similarity_score=0.92, metadata={"chapter": 2})]
        mock_db.search.return_value = mock_results
        mock_db_class.return_value = mock_db

        result = evaluate_vector_search(query="duty", filters={"chapter": 2}, top_k=5)

        assert result["filters_applied"] == {"chapter": 2}
        assert result["result_count"] == 1

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.ChromaVectorStore")
    def test_evaluate_cross_lingual_search(self, mock_db_class):
        """Test cross-lingual search evaluation."""
        mock_db = Mock()
        mock_results = [
            Mock(chunk_id="BG2.47", similarity_score=0.87, text="karma yoga", metadata={"language": "en"}),
        ]
        mock_db.search.return_value = mock_results
        mock_db_class.return_value = mock_db

        result = evaluate_vector_search(query="कर्म योग", target_language="en", cross_lingual=True)

        assert result["cross_lingual"] is True
        assert result["query_language"] == "hi"
        assert result["target_language"] == "en"


class TestBackupOperationEvaluator:
    """Test backup operation evaluation."""

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.VectorDBBackup")
    def test_evaluate_backup_creation(self, mock_backup_class):
        """Test backup creation evaluation."""
        mock_backup = Mock()
        mock_backup.create_backup.return_value = "/path/to/backup.tar.gz"
        mock_backup_class.return_value = mock_backup

        result = evaluate_backup_operation(
            operation="create", db_path="./data/chroma", backup_dir="./data/backups"
        )

        assert result["operation"] == "create"
        assert result["backup_path"] == "/path/to/backup.tar.gz"
        assert result["success"] is True
        mock_backup.create_backup.assert_called_once()

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.VectorDBBackup")
    def test_evaluate_backup_restoration(self, mock_backup_class):
        """Test backup restoration evaluation."""
        mock_backup = Mock()
        mock_backup.restore_backup.return_value = True
        mock_backup_class.return_value = mock_backup

        result = evaluate_backup_operation(
            operation="restore", backup_path="/path/to/backup.tar.gz", restore_dir="./data/restored"
        )

        assert result["operation"] == "restore"
        assert result["success"] is True
        mock_backup.restore_backup.assert_called_once()

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.VectorDBBackup")
    def test_evaluate_backup_validation(self, mock_backup_class):
        """Test backup validation evaluation."""
        mock_backup = Mock()
        mock_backup.validate_backup.return_value = True
        mock_backup_class.return_value = mock_backup

        result = evaluate_backup_operation(operation="validate", backup_path="/path/to/backup.tar.gz")

        assert result["operation"] == "validate"
        assert result["is_valid"] is True
        mock_backup.validate_backup.assert_called_once()

    @patch("bhagavad_gita_chatbot.evaluation.evaluators.VectorDBBackup")
    def test_evaluate_backup_list(self, mock_backup_class):
        """Test backup listing evaluation."""
        mock_backup = Mock()
        mock_backups = [
            Mock(path="backup1.tar.gz", size_mb=100),
            Mock(path="backup2.tar.gz", size_mb=120),
        ]
        mock_backup.list_backups.return_value = mock_backups
        mock_backup_class.return_value = mock_backup

        result = evaluate_backup_operation(operation="list", backup_dir="./data/backups")

        assert result["operation"] == "list"
        assert result["backup_count"] == 2
        assert result["total_size_mb"] == 220


class TestTraceableDecorator:
    """Test that evaluators are properly decorated with @traceable."""

    def test_verse_parsing_has_traceable(self):
        """Test that evaluate_verse_parsing has @traceable decorator."""
        # Check if function has traceable attributes
        assert hasattr(evaluate_verse_parsing, "__wrapped__") or hasattr(
            evaluate_verse_parsing, "_langsmith_traceable"
        )

    def test_commentary_preprocessing_has_traceable(self):
        """Test that evaluate_commentary_preprocessing has @traceable decorator."""
        assert hasattr(evaluate_commentary_preprocessing, "__wrapped__") or hasattr(
            evaluate_commentary_preprocessing, "_langsmith_traceable"
        )

    def test_embedding_generation_has_traceable(self):
        """Test that evaluate_embedding_generation has @traceable decorator."""
        assert hasattr(evaluate_embedding_generation, "__wrapped__") or hasattr(
            evaluate_embedding_generation, "_langsmith_traceable"
        )

    def test_vector_search_has_traceable(self):
        """Test that evaluate_vector_search has @traceable decorator."""
        assert hasattr(evaluate_vector_search, "__wrapped__") or hasattr(
            evaluate_vector_search, "_langsmith_traceable"
        )

    def test_backup_operation_has_traceable(self):
        """Test that evaluate_backup_operation has @traceable decorator."""
        assert hasattr(evaluate_backup_operation, "__wrapped__") or hasattr(
            evaluate_backup_operation, "_langsmith_traceable"
        )
