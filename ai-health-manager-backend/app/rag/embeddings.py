"""Embedding model for vectorizing text."""

import logging
from typing import List, Optional, Union

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """Embedding model for text vectorization.

    This class provides an interface for generating text embeddings.
    In production, it would use models like BGE-M3, E5, or OpenAI embeddings.
    For development, it provides mock embeddings.

    Attributes:
        model_name: Name of the embedding model
        dimension: Embedding vector dimension
        batch_size: Batch size for embedding generation
    """

    # Model configurations
    MODELS = {
        "bge-m3": {"dimension": 1024, "max_length": 8192},
        "bge-large-zh": {"dimension": 1024, "max_length": 512},
        "bge-base-zh": {"dimension": 768, "max_length": 512},
        "e5-large": {"dimension": 1024, "max_length": 512},
        "mock": {"dimension": 768, "max_length": 512},
    }

    def __init__(
        self,
        model_name: str = "mock",
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
        batch_size: int = 32,
    ):
        """Initialize the embedding model.

        Args:
            model_name: Name of the model to use
            api_key: API key for external embedding services
            api_base: Base URL for API
            batch_size: Batch size for embedding generation
        """
        self.model_name = model_name
        self.api_key = api_key
        self.api_base = api_base
        self.batch_size = batch_size

        # Get model config
        config = self.MODELS.get(model_name, self.MODELS["mock"])
        self.dimension = config["dimension"]
        self.max_length = config["max_length"]

        # Initialize model (in production, load actual model)
        self._model = None
        self._initialize_model()

        logger.info(f"Initialized EmbeddingModel: {model_name} (dim={self.dimension})")

    def _initialize_model(self):
        """Initialize the embedding model."""
        if self.model_name == "mock":
            # Mock model - no initialization needed
            return

        # In production, load actual model here
        # For example:
        # if self.model_name.startswith("bge"):
        #     from FlagEmbedding import BGEM3FlagModel
        #     self._model = BGEM3FlagModel(f"BAAI/{self.model_name}")
        # elif self.model_name.startswith("openai"):
        #     import openai
        #     self._model = openai.Embedding

        logger.info(f"Model {self.model_name} would be loaded here in production")

    def encode(
        self,
        texts: Union[str, List[str]],
        normalize: bool = True,
        show_progress: bool = False,
    ) -> List[List[float]]:
        """Encode texts to embedding vectors.

        Args:
            texts: Single text or list of texts to encode
            normalize: Whether to normalize vectors
            show_progress: Whether to show progress bar

        Returns:
            List of embedding vectors
        """
        # Handle single text input
        if isinstance(texts, str):
            texts = [texts]

        # Truncate texts to max length
        texts = [t[: self.max_length] for t in texts]

        # Generate embeddings
        if self.model_name == "mock":
            embeddings = self._mock_encode(texts)
        else:
            # In production, use actual model
            embeddings = self._model_encode(texts, show_progress)

        # Normalize if requested
        if normalize:
            embeddings = self._normalize(embeddings)

        return embeddings

    def _mock_encode(self, texts: List[str]) -> List[List[float]]:
        """Generate mock embeddings for testing."""
        import hashlib
        import random

        embeddings = []
        for text in texts:
            # Use hash to generate consistent but unique vectors
            hash_obj = hashlib.md5(text.encode())
            hash_int = int(hash_obj.hexdigest(), 16)

            # Generate pseudo-random vector based on hash
            random.seed(hash_int)
            vector = [random.uniform(-1, 1) for _ in range(self.dimension)]

            # Normalize
            magnitude = sum(x**2 for x in vector) ** 0.5
            if magnitude > 0:
                vector = [x / magnitude for x in vector]

            embeddings.append(vector)

        return embeddings

    def _model_encode(
        self, texts: List[str], show_progress: bool = False
    ) -> List[List[float]]:
        """Encode using actual model (placeholder for production)."""
        # In production, this would use the actual model
        logger.warning("Using mock encoding - model not loaded in production mode")
        return self._mock_encode(texts)

    def _normalize(self, embeddings: List[List[float]]) -> List[List[float]]:
        """Normalize embedding vectors to unit length."""
        normalized = []
        for vector in embeddings:
            magnitude = sum(x**2 for x in vector) ** 0.5
            if magnitude > 0:
                normalized.append([x / magnitude for x in vector])
            else:
                normalized.append(vector)
        return normalized

    def similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Calculate cosine similarity between two embeddings.

        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector

        Returns:
            Cosine similarity score (0-1)
        """
        if len(embedding1) != len(embedding2):
            raise ValueError("Embeddings must have same dimension")

        dot_product = sum(a * b for a, b in zip(embedding1, embedding2))
        magnitude1 = sum(x**2 for x in embedding1) ** 0.5
        magnitude2 = sum(x**2 for x in embedding2) ** 0.5

        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        return dot_product / (magnitude1 * magnitude2)
