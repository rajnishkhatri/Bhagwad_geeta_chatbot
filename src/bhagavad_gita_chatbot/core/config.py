"""Configuration management for the Bhagavad Gita chatbot."""

from typing import Literal

from pydantic import ConfigDict, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Workflow Configuration
    workflow_mode: Literal["mock", "real"] = Field(
        default="mock",
        description="Workflow execution mode: 'mock' for UI testing with mock agents, 'real' for production LangGraph workflow"
    )

    # LLM Provider Configuration
    llm_provider: Literal["anthropic", "openai"] = Field(default="openai")

    # Anthropic Configuration
    anthropic_api_key: str = Field(default="")
    anthropic_model: str = Field(default="claude-3-opus-20240229")

    # OpenAI Configuration
    openai_api_key: str = Field(default="")
    openai_model: str = Field(default="gpt-4-turbo-preview")

    # LangSmith Configuration
    langchain_tracing_v2: bool = Field(default=True)
    langchain_endpoint: str = Field(default="https://api.smith.langchain.com")
    langchain_api_key: str = Field(default="")
    langchain_project: str = Field(default="bhagavad-gita-chatbot")

    # Vector Database Configuration
    vector_db_provider: Literal["chroma", "pinecone", "qdrant"] = Field(default="chroma")
    vector_db_persist_directory: str = Field(default="./data/chroma_db")

    # Pinecone Configuration
    pinecone_api_key: str = Field(default="")
    pinecone_environment: str = Field(default="")
    pinecone_index_name: str = Field(default="bhagavad-gita-index")

    # Qdrant Configuration
    qdrant_url: str = Field(default="http://localhost:6333")
    qdrant_api_key: str = Field(default="")
    qdrant_collection_name: str = Field(default="bhagavad_gita")

    # Embedding Configuration
    embedding_provider: Literal["sentence-transformers", "openai"] = Field(default="sentence-transformers")
    embedding_model: str = Field(default="intfloat/multilingual-e5-large")
    embedding_dimensions: int = Field(default=1024)
    embedding_batch_size: int = Field(default=32)
    embedding_cache_enabled: bool = Field(default=True)
    embedding_cache_path: str = Field(default="./outputs/embedding_cache.db")

    # Chunk Size Optimization
    min_chunk_size: int = Field(default=100)
    max_chunk_size: int = Field(default=1200)
    chunk_overlap: int = Field(default=100)

    # Application Configuration
    debug: bool = Field(default=True)
    log_level: str = Field(default="INFO")
    max_response_time: int = Field(default=10)
    cache_enabled: bool = Field(default=True)
    cache_ttl: int = Field(default=3600)

    # API Configuration
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)
    api_workers: int = Field(default=1)

    # Data Paths
    gita_data_path: str = Field(default="./Gita")
    output_dir: str = Field(default="./outputs")
    log_dir: str = Field(default="./logs")

    # Evaluation Configuration
    evaluation_dataset_path: str = Field(default="./Gita/Bhagavad-Gita-QA")
    test_questions_count: int = Field(default=500)
    evaluation_batch_size: int = Field(default=10)

    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # Ignore extra fields in .env file
    )


def get_settings() -> Settings:
    """
    Get a settings instance.

    This function creates a new Settings instance each time it's called,
    allowing for configuration updates and testing.

    Returns:
        Settings instance
    """
    return Settings()
