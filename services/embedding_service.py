
from langchain_huggingface import HuggingFaceEmbeddings

from config.CONFIG import settings
from helper.logs import logger
from functools import lru_cache


class EmbeddingService:

    def __init__(self):
        self.model_name = settings.embedding_model_name

        logger.info(
            "Loading embedding model: %s",
            self.model_name
        )

        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.model_name,
            model_kwargs={
                "device": "cpu"
            },
            encode_kwargs={
                "normalize_embeddings": True,
                "batch_size": 4
            }
        )

        logger.info("Embedding model loaded successfully")

    def generate_document_embeddings(
        self,
        chunks: list[str]
    ) -> list[list[float]]:

        if not chunks:
            return []

        if any(not chunk.strip() for chunk in chunks):
            raise ValueError("Document chunks cannot be empty")

        vectors = self.embeddings.embed_documents(chunks)

        logger.info(
            "Generated embeddings for %d document chunks",
            len(vectors)
        )

        return vectors

    def generate_query_embedding(
        self,
        query: str
    ) -> list[float]:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        vector = self.embeddings.embed_query(query)

        logger.info("Generated query embedding")

        return vector




@lru_cache(maxsize=1)
def get_embedding_service():
    return EmbeddingService()
