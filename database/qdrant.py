
from functools import lru_cache

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from config.CONFIG import settings
from helper.logs import logger


@lru_cache(maxsize=1)
def get_qdrant_client():

    client = QdrantClient(
        url=settings.qdrant_endpoint,
        api_key=settings.qdrant_api_key,
        timeout=60
    )

    # Verify cloud connection
    client.get_collections()

    logger.info("Connected to Qdrant Cloud")

    return client


def initialize_collection(client):

    collection_name = settings.qdrant_collection

    if not client.collection_exists(collection_name):

        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=settings.embedding_dimension,
                distance=Distance.COSINE
            )
        )

        logger.info(
            "Created Qdrant collection: %s",
            collection_name
        )

    return collection_name
