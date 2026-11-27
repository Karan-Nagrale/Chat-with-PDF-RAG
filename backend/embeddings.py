import ollama

from config import Config


class EmbeddingService:

    def __init__(self):

        self.client = ollama.Client(
            host=Config.OLLAMA_BASE_URL
        )

        self.model = Config.EMBEDDING_MODEL

    def generate_embedding(self, text: str) -> list[float]:
        """
        Generate embedding for a single text.
        """

        if not text.strip():
            raise ValueError("Text cannot be empty.")

        try:

            response = self.client.embed(
                model=self.model,
                input=text
            )

            return response["embeddings"][0]

        except Exception as error:

            raise RuntimeError(
                f"Embedding generation failed: {error}"
            ) from error

    def generate_embeddings(
        self,
        texts: list[str]
    ) -> list[list[float]]:
        """
        Generate embeddings for multiple texts.
        """

        if not texts:
            return []

        try:

            response = self.client.embed(
                model=self.model,
                input=texts
            )

            return response["embeddings"]

        except Exception as error:

            raise RuntimeError(
                f"Batch embedding generation failed: {error}"
            ) from error