"""Embedding model implementations for context-aware embedding generation."""

import logging
from abc import ABC, abstractmethod
from typing import List

from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class Embedder(ABC):
    """Abstract base class for embedding models."""

    @abstractmethod
    def embed(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts.

        Args:
            texts: List of text strings to embed

        Returns:
            List of embedding vectors (each vector is a list of floats)
        """
        pass

    @abstractmethod
    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embedding vectors.

        Returns:
            Embedding dimension (e.g., 1024 for multilingual-e5-large)
        """
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        """Get the name/identifier of the embedding model.

        Returns:
            Model name (e.g., 'intfloat/multilingual-e5-large')
        """
        pass


class SentenceTransformerEmbedder(Embedder):
    """Sentence Transformers embedding implementation.

    Uses multilingual-e5-large for cross-lingual retrieval with +129% accuracy improvement.
    Model supports English, Hindi, and Sanskrit (via transliteration).
    """

    def __init__(self, model_name: str = "intfloat/multilingual-e5-large", device: str = "cpu"):
        """Initialize the Sentence Transformer embedder.

        Args:
            model_name: HuggingFace model identifier
            device: Device to run model on ('cpu', 'cuda', 'mps')
        """
        self.model_name = model_name
        self.device = device

        logger.info(f"Loading embedding model: {model_name} on device: {device}")
        self.model = SentenceTransformer(model_name, device=device)
        logger.info(f"Model loaded successfully. Embedding dimension: {self.get_embedding_dimension()}")

    def embed(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts.

        Args:
            texts: List of text strings to embed

        Returns:
            List of embedding vectors
        """
        if not texts:
            return []

        logger.debug(f"Embedding {len(texts)} texts...")
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=False,
            normalize_embeddings=True,  # Normalize for cosine similarity
        )

        # Convert numpy array to list of lists
        return embeddings.tolist()

    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embedding vectors.

        Returns:
            Embedding dimension (1024 for multilingual-e5-large)
        """
        return self.model.get_sentence_embedding_dimension()

    def get_model_name(self) -> str:
        """Get the name/identifier of the embedding model.

        Returns:
            Model name
        """
        return self.model_name


class OpenAIEmbedder(Embedder):
    """OpenAI embedding implementation (alternative to multilingual-e5-large).

    Uses text-embedding-3-large for high-quality embeddings.
    Note: Requires English keyword enrichment for cross-lingual support.
    Cost: $0.13 per 1M tokens.
    """

    def __init__(self, model_name: str = "text-embedding-3-large", api_key: str = ""):
        """Initialize the OpenAI embedder.

        Args:
            model_name: OpenAI model identifier
            api_key: OpenAI API key
        """
        self.model_name = model_name
        self.api_key = api_key

        # Import here to avoid requiring openai for default use case
        try:
            from openai import OpenAI

            self.client = OpenAI(api_key=api_key)
            logger.info(f"OpenAI embedder initialized with model: {model_name}")
        except ImportError:
            raise ImportError("OpenAI package required for OpenAIEmbedder. Install with: pip install openai")

    def embed(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts using OpenAI API.

        Args:
            texts: List of text strings to embed

        Returns:
            List of embedding vectors
        """
        if not texts:
            return []

        logger.debug(f"Embedding {len(texts)} texts with OpenAI...")

        # OpenAI API supports batch embedding
        response = self.client.embeddings.create(input=texts, model=self.model_name)

        # Extract embeddings from response
        embeddings = [data.embedding for data in response.data]
        return embeddings

    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embedding vectors.

        Returns:
            Embedding dimension (3072 for text-embedding-3-large)
        """
        # text-embedding-3-large has 3072 dimensions
        return 3072

    def get_model_name(self) -> str:
        """Get the name/identifier of the embedding model.

        Returns:
            Model name
        """
        return self.model_name
