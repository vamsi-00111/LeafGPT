
from qdrant_client import QdrantClient

from config.CONFIG import settings
from database.qdrant import get_qdrant_client
from services.embedding_service import get_embedding_service
from helper.logs import logger


class Retriever:

    def __init__(
        self,
        qdrant: QdrantClient = None,
        embedding_service=None,
        collection_name: str = None
    ):

        self.qdrant = (
            qdrant
            if qdrant is not None
            else get_qdrant_client()
        )

        self.embedding_service = (
            embedding_service
            if embedding_service is not None
            else get_embedding_service()
        )

        self.collection_name = (
            collection_name
            if collection_name is not None
            else settings.qdrant_collection
        )

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        score_threshold: float = None
    ) -> list[dict]:

        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        # Generate query embedding
        query_vector = (
            self.embedding_service.generate_query_embedding(
                query.strip()
            )
        )

        # Search Qdrant
        results = self.qdrant.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
            score_threshold=score_threshold,
            with_payload=True,
            with_vectors=False
        )

        retrieved_chunks = []

        for point in results.points:

            payload = point.payload or {}

            retrieved_chunks.append({
                "id": str(point.id),
                "text": payload.get("text", ""),
                "filename": payload.get("filename", ""),
                "chunk_index": payload.get("chunk_index"),
                "score": point.score,
                "document_hash": payload.get("document_hash")
            })

        logger.info(
            "Retrieved %d chunks for query",
            len(retrieved_chunks)
        )

        return retrieved_chunks
