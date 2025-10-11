"""Vector database indexing for embedding ingestion."""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

from tqdm import tqdm

from bhagavad_gita_chatbot.vector_db.base import VectorStore

logger = logging.getLogger(__name__)


class VectorIndexer:
    """Handles batch ingestion of embeddings into vector database."""

    def __init__(
        self,
        vector_store: VectorStore,
        batch_size: int = 500,
        show_progress: bool = True,
    ):
        """Initialize the vector indexer.

        Args:
            vector_store: Vector database instance
            batch_size: Number of embeddings to ingest per batch
            show_progress: Show progress bar during indexing
        """
        self.vector_store = vector_store
        self.batch_size = batch_size
        self.show_progress = show_progress

    def load_embeddings_from_json(self, file_path: str) -> Dict:
        """Load embeddings from JSON file.

        Args:
            file_path: Path to embeddings JSON file

        Returns:
            Dictionary containing embeddings and metadata

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is invalid
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Embeddings file not found: {file_path}")

        logger.info(f"Loading embeddings from {file_path}")

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Validate format
        if "embeddings" not in data:
            raise ValueError(f"Invalid embeddings file format: missing 'embeddings' key")

        logger.info(f"Loaded {data.get('count', len(data['embeddings']))} embeddings")

        return data

    def index_embeddings(
        self,
        collection_name: str,
        embeddings_file: str,
        embedding_dimension: int = 1024,
    ) -> int:
        """Index embeddings from a JSON file into the vector database.

        Args:
            collection_name: Name of the collection to create/use
            embeddings_file: Path to embeddings JSON file
            embedding_dimension: Dimension of embedding vectors

        Returns:
            Number of embeddings indexed

        Raises:
            FileNotFoundError: If embeddings file doesn't exist
            ValueError: If file format is invalid
        """
        # Load embeddings
        data = self.load_embeddings_from_json(embeddings_file)
        embeddings_list = data["embeddings"]

        if not embeddings_list:
            logger.warning(f"No embeddings found in {embeddings_file}")
            return 0

        # Create collection if it doesn't exist
        if not self.vector_store.collection_exists(collection_name):
            logger.info(f"Creating collection: {collection_name}")
            self.vector_store.create_collection(collection_name, embedding_dimension)
        else:
            logger.info(f"Collection {collection_name} already exists")

        # Prepare for batch ingestion
        total_indexed = 0
        total_batches = (len(embeddings_list) + self.batch_size - 1) // self.batch_size

        logger.info(
            f"Indexing {len(embeddings_list)} embeddings in {total_batches} batches "
            f"(batch_size={self.batch_size})"
        )

        # Process in batches
        iterator = range(0, len(embeddings_list), self.batch_size)
        if self.show_progress:
            iterator = tqdm(
                iterator,
                total=total_batches,
                desc=f"Indexing {collection_name}",
                unit="batch",
            )

        for i in iterator:
            batch = embeddings_list[i : i + self.batch_size]

            # Extract data from batch
            ids = [emb["chunk_id"] for emb in batch]
            embeddings = [emb["embedding"] for emb in batch]
            metadatas = [emb.get("metadata", {}) for emb in batch]

            # Create documents from metadata (for full-text search if needed)
            documents = []
            for emb in batch:
                # Try to create a meaningful document text
                metadata = emb.get("metadata", {})
                if "text" in metadata:
                    documents.append(metadata["text"])
                elif "verse_id" in metadata:
                    documents.append(f"Verse {metadata['verse_id']}")
                else:
                    documents.append(emb["chunk_id"])

            # Add to vector store
            try:
                self.vector_store.add_embeddings(
                    collection_name=collection_name,
                    ids=ids,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    documents=documents,
                )
                total_indexed += len(batch)
            except Exception as e:
                logger.error(f"Error indexing batch {i // self.batch_size}: {e}")
                raise

        logger.info(f"Successfully indexed {total_indexed} embeddings into {collection_name}")

        return total_indexed

    def index_all_embeddings(
        self,
        embeddings_dir: str,
        embedding_dimension: int = 1024,
        collection_mapping: Optional[Dict[str, str]] = None,
    ) -> Dict[str, int]:
        """Index all embedding files in a directory.

        Args:
            embeddings_dir: Directory containing embedding JSON files
            embedding_dimension: Dimension of embedding vectors
            collection_mapping: Optional mapping of filename patterns to collection names
                               Default: {"verse": "gita_verses", "commentary": "gita_commentaries",
                                        "qa": "gita_qa"}

        Returns:
            Dictionary mapping collection names to number of embeddings indexed
        """
        embeddings_path = Path(embeddings_dir)
        if not embeddings_path.exists():
            raise FileNotFoundError(f"Embeddings directory not found: {embeddings_dir}")

        # Default collection mapping
        if collection_mapping is None:
            collection_mapping = {
                "verse": "gita_verses",
                "commentary": "gita_commentaries",
                "qa": "gita_qa",
            }

        results = {}

        # Find all JSON files
        json_files = list(embeddings_path.glob("*.json"))
        logger.info(f"Found {len(json_files)} JSON files in {embeddings_dir}")

        for json_file in json_files:
            # Determine collection name from filename
            collection_name = None
            for pattern, coll_name in collection_mapping.items():
                if pattern in json_file.stem:
                    collection_name = coll_name
                    break

            if collection_name is None:
                logger.warning(f"Skipping file {json_file.name}: no matching collection pattern")
                continue

            logger.info(f"\n{'=' * 80}")
            logger.info(f"Processing: {json_file.name} -> {collection_name}")
            logger.info(f"{'=' * 80}")

            try:
                count = self.index_embeddings(
                    collection_name=collection_name,
                    embeddings_file=str(json_file),
                    embedding_dimension=embedding_dimension,
                )
                results[collection_name] = count
            except Exception as e:
                logger.error(f"Failed to index {json_file.name}: {e}")
                raise

        return results

    def validate_index(self, collection_name: str, expected_count: Optional[int] = None) -> bool:
        """Validate that a collection was indexed correctly.

        Args:
            collection_name: Name of the collection to validate
            expected_count: Expected number of embeddings (optional)

        Returns:
            True if validation passes, False otherwise
        """
        if not self.vector_store.collection_exists(collection_name):
            logger.error(f"Collection {collection_name} does not exist")
            return False

        actual_count = self.vector_store.get_collection_count(collection_name)
        logger.info(f"Collection {collection_name}: {actual_count} embeddings")

        if expected_count is not None:
            if actual_count != expected_count:
                logger.error(
                    f"Count mismatch for {collection_name}: "
                    f"expected {expected_count}, got {actual_count}"
                )
                return False

        return True

    def get_index_statistics(self) -> Dict[str, int]:
        """Get statistics for all collections.

        Returns:
            Dictionary mapping collection names to counts
        """
        # Common collection names
        collections = ["gita_verses", "gita_commentaries", "gita_qa"]

        stats = {}
        for collection_name in collections:
            if self.vector_store.collection_exists(collection_name):
                count = self.vector_store.get_collection_count(collection_name)
                stats[collection_name] = count

        return stats
