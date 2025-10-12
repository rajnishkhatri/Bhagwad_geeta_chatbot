"""Tests for configuration management."""

import pytest
from pydantic import ValidationError

from src.bhagavad_gita_chatbot.core.config import Settings


class TestSettings:
    """Test cases for Settings configuration."""

    def test_default_settings(self) -> None:
        """Test that default settings are loaded correctly."""
        settings = Settings()
        
        # Test default values
        assert settings.llm_provider == "anthropic"
        assert settings.anthropic_model == "claude-3-5-sonnet-20241022"
        assert settings.openai_model == "gpt-4-turbo-preview"
        assert settings.vector_db_provider == "chroma"
        assert settings.embedding_model == "intfloat/multilingual-e5-large"
        assert settings.embedding_dimensions == 1024
        assert settings.debug is True
        assert settings.log_level == "INFO"
        assert settings.max_response_time == 10
        assert settings.cache_enabled is True
        assert settings.cache_ttl == 3600
        assert settings.api_host == "0.0.0.0"
        assert settings.api_port == 8000
        assert settings.api_workers == 1
        assert settings.gita_data_path == "./Gita"
        assert settings.output_dir == "./outputs"
        assert settings.log_dir == "./logs"
        assert settings.evaluation_dataset_path == "./Gita/Bhagavad-Gita-QA"
        assert settings.test_questions_count == 500
        assert settings.evaluation_batch_size == 10

    def test_llm_provider_validation(self) -> None:
        """Test LLM provider validation."""
        # Valid providers
        settings = Settings(llm_provider="anthropic")
        assert settings.llm_provider == "anthropic"
        
        settings = Settings(llm_provider="openai")
        assert settings.llm_provider == "openai"
        
        # Invalid provider should raise ValidationError
        with pytest.raises(ValidationError):
            Settings(llm_provider="invalid_provider")

    def test_vector_db_provider_validation(self) -> None:
        """Test vector database provider validation."""
        # Valid providers
        for provider in ["chroma", "pinecone", "qdrant"]:
            settings = Settings(vector_db_provider=provider)
            assert settings.vector_db_provider == provider
        
        # Invalid provider should raise ValidationError
        with pytest.raises(ValidationError):
            Settings(vector_db_provider="invalid_provider")

    def test_positive_integer_fields(self) -> None:
        """Test that integer fields accept positive values."""
        settings = Settings(
            api_port=9000,
            max_response_time=15,
            cache_ttl=7200,
            test_questions_count=1000,
            evaluation_batch_size=20,
            embedding_dimensions=1024
        )
        
        assert settings.api_port == 9000
        assert settings.max_response_time == 15
        assert settings.cache_ttl == 7200
        assert settings.test_questions_count == 1000
        assert settings.evaluation_batch_size == 20
        assert settings.embedding_dimensions == 1024

    def test_boolean_fields(self) -> None:
        """Test boolean field validation."""
        settings = Settings(
            debug=False,
            cache_enabled=False,
            langchain_tracing_v2=False
        )
        
        assert settings.debug is False
        assert settings.cache_enabled is False
        assert settings.langchain_tracing_v2 is False

    def test_string_fields(self) -> None:
        """Test string field validation."""
        custom_settings = Settings(
            anthropic_model="claude-3-haiku-20240307",
            openai_model="gpt-3.5-turbo",
            log_level="DEBUG",
            api_host="127.0.0.1",
            gita_data_path="/custom/path/to/gita",
            output_dir="/custom/output",
            log_dir="/custom/logs"
        )
        
        assert custom_settings.anthropic_model == "claude-3-haiku-20240307"
        assert custom_settings.openai_model == "gpt-3.5-turbo"
        assert custom_settings.log_level == "DEBUG"
        assert custom_settings.api_host == "127.0.0.1"
        assert custom_settings.gita_data_path == "/custom/path/to/gita"
        assert custom_settings.output_dir == "/custom/output"
        assert custom_settings.log_dir == "/custom/logs"
