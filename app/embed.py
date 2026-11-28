
import io
import hashlib
import uuid

from pathlib import Path

from helper.logs import logger
from docx import Document
from pypdf import PdfReader

from services.embedding_service import get_embedding_service
from qdrant_client import models
from database.qdrant import get_qdrant_client,initialize_collection


POINT_NAMESPACE = uuid.UUID(
    "f53d8b1e-3e65-4e1c-a8e8-4fbc54b1c9a0"
)


class DocumentIngestion:

    def __init__(
        self,
        qdrant=None,
        collection_name=None,
        embedding_service=None
    ):
        self.qdrant = qdrant if qdrant is not None else get_qdrant_client()
        self.collection_name = collection_name if collection_name is not None else initialize_collection(self.qdrant)

        self.embedding_service = (
            embedding_service
            if embedding_service is not None
            else get_embedding_service()
        )

    @staticmethod
    def calculate_hash(document_bytes: bytes) -> str:
        return hashlib.sha256(document_bytes).hexdigest()

    @staticmethod
    def extract_text(document_bytes: bytes, filename: str) -> str:

        extension = filename.lower().rsplit(".", 1)[-1]

        if extension == "pdf":
            reader = PdfReader(io.BytesIO(document_bytes))

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        elif extension == "docx":
            doc = Document(io.BytesIO(document_bytes))

            text = "\n".join(
                paragraph.text for paragraph in doc.paragraphs
            )

        elif extension == "txt":
            text = document_bytes.decode(
                "utf-8",
                errors="replace"
            )

        else:
            raise ValueError("Unsupported document format")

        if not text.strip():
            raise ValueError("No extractable text found")

        return text

    @staticmethod
    def split_into_chunks(
        text: str,
        chunk_size: int = 1000,
        overlap: int = 150
    ) -> list[str]:

        if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
            raise ValueError("Invalid chunk configuration")

        text = " ".join(text.split())
        chunks = []

        start = 0

        while start < len(text):

            chunk = text[start:start + chunk_size].strip()

            if chunk:
                chunks.append(chunk)

            start += chunk_size - overlap

        return chunks

    
    def create_embeddings(
        self,
        document_bytes: bytes,
        filename: str,
        document_hash: str | None = None,
        s3_bucket: str | None = None,
        s3_key: str | None = None
    ) -> int:

        # 1. Calculate document hash
        calculated_hash = self.calculate_hash(document_bytes)

        if document_hash and document_hash != calculated_hash:
            raise ValueError("Document hash mismatch")

        document_hash = calculated_hash

        # 2. Extract text
        text = self.extract_text(
            document_bytes,
            filename
        )

        # 3. Split into chunks
        chunks = self.split_into_chunks(text)

        # 4. Generate embeddings
        embeddings = self.embedding_service.generate_document_embeddings(
            chunks
        )

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Chunk and embedding counts do not match"
            )

        # 5. Prepare Qdrant points
        points = []

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):

            point_id = str(
                uuid.uuid5(
                    POINT_NAMESPACE,
                    f"{document_hash}:{index}"
                )
            )

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload={
                        "document_hash": document_hash,
                        "filename": filename,
                        "chunk_index": index,
                        "text": chunk,
                        "s3_bucket": s3_bucket,
                        "s3_key": s3_key
                    }
                )
            )

        # 6. Store vectors in Qdrant
        self.qdrant.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True
        )

        logger.info(
            "Embedded %s: %d chunks",
            filename,
            len(points)
        )

        return len(points)

