
import os

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException
)

from app.aws import S3DocumentStorage
from app.embed import DocumentIngestion

from helper.logs import logger


router = APIRouter(
    prefix="/api/documents",
    tags=["Document Management"]
)


MAX_FILE_SIZE = 20 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt"
}


@router.post("/upload")
def upload_document(
    file: UploadFile = File(...)
):

    try:

        # 1. Validate filename
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is required"
            )

        filename = os.path.basename(file.filename)

        extension = os.path.splitext(filename)[1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only PDF, DOCX and TXT files are supported"
            )

        # 2. Read uploaded document
        document_bytes = file.file.read(
            MAX_FILE_SIZE + 1
        )

        if not document_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded document is empty"
            )

        if len(document_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Maximum file size is 20 MB"
            )

        # 3. Upload document to AWS S3
        aws_storage = S3DocumentStorage()

        s3_result = aws_storage.upload_document(
            document_bytes=document_bytes,
            filename=filename
        )

        # 4. Generate embeddings and store in Qdrant
        ingestion = DocumentIngestion()

        chunk_count = ingestion.create_embeddings(
            document_bytes=document_bytes,
            filename=filename,
            document_hash=s3_result["document_hash"],
            s3_bucket=s3_result["s3_bucket"],
            s3_key=s3_result["s3_key"]
        )

        logger.info(
            "Document uploaded and indexed: %s",
            filename
        )

        # 5. Return response
        return {
            "status": "success",
            "message": "Document uploaded and indexed successfully",
            "document": {
                "filename": filename,
                "document_hash": s3_result["document_hash"],
                "s3_status": s3_result["status"],
                "s3_bucket": s3_result["s3_bucket"],
                "s3_key": s3_result["s3_key"],
                "qdrant_status": "indexed",
                "total_chunks": chunk_count
            }
        }

    except HTTPException:
        raise

    except ValueError as error:

        logger.warning(
            "Document validation failed: %s",
            str(error)
        )

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception:

        logger.exception(
            "Document ingestion failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed. Check server logs."
        )

    finally:
        file.file.close()
