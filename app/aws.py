
import hashlib
import mimetypes
from pathlib import Path


import boto3
from botocore.exceptions import ClientError

from config.CONFIG import settings


class S3DocumentStorage:


    def __init__(self):
        self.bucket_name = settings.s3_bucket_name

        # Use explicit credentials only when both are configured.
        # Otherwise, Boto3 uses its default credential chain,
        # including the EC2 instance IAM role.

        aws_credentials = {}

        if settings.aws_access_key_id and settings.aws_secret_access_key:
            aws_credentials = {
                "aws_access_key_id": settings.aws_access_key_id,
                "aws_secret_access_key": settings.aws_secret_access_key,
            }

        self.s3 = boto3.client(
            "s3",
            region_name=settings.aws_region,
            **aws_credentials
        )



    @staticmethod
    def calculate_sha256(file_path: str) -> str:
        """Calculate SHA-256 hash without loading the entire file."""

        sha256 = hashlib.sha256()

        with open(file_path, "rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                sha256.update(chunk)

        return sha256.hexdigest()


    def upload_document(
        self,
        document_bytes: bytes,
        filename: str
    ) -> dict:
        """Upload document bytes directly to S3 using content hash."""

        if not document_bytes:
            raise ValueError("Document is empty")

        document_hash = hashlib.sha256(document_bytes).hexdigest()

        s3_key = f"documents/sha256/{document_hash}"

        content_type, _ = mimetypes.guess_type(filename)

        if content_type is None:
            content_type = "application/octet-stream"

        try:
            self.s3.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=document_bytes,
                ContentLength=len(document_bytes),
                ContentType=content_type,
                Metadata={
                    "sha256": document_hash,
                    "original-filename": filename
                },
                ServerSideEncryption="AES256",
                IfNoneMatch="*"
            )

            status = "uploaded"
            message = "Document uploaded successfully."

        except ClientError as error:

            error_code = error.response.get(
                "Error", {}
            ).get("Code")

            if error_code == "PreconditionFailed":
                status = "duplicate"
                message = "Document already exists in S3."
            else:
                raise

        return {
            "status": status,
            "message": message,
            "document_hash": document_hash,
            "s3_bucket": self.bucket_name,
            "s3_key": s3_key,
            "original_filename": filename
        }


    def delete_document(self, s3_key: str):
        """Delete a document from S3."""

        self.s3.delete_object(
            Bucket=self.bucket_name,
            Key=s3_key
        )

        return {
            "status": "deleted",
            "s3_key": s3_key
        }


