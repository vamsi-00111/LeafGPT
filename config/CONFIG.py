
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


CLASSES = {
    0: "Plants",
    1: "ALS",
    2: "Angular Leafspot",
    3: "Anthracnose Fruit Rot",
    4: "Bean Rust",
    5: "Blossom Blight",
    6: "Gray Mold",
    7: "Leaf Spot",
    8: "Powdery Mildew Fruit",
    9: "Powdery Mildew Leaf",
    10: "disease",
    11: "leaf mold",
    12: "spider mites",
}


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):

    # Application
    app_name: str = "AgroDoctor AI"
    model_path: Path = BASE_DIR / "best_model.pth"
    prediction_confidence: float = 0.5

    # AWS
    aws_region: str
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None

    # S3
    s3_bucket_name: str

    # Groq
    groq_api_key: str
    chat_model_name: str = "openai/gpt-oss-120b"

    # Hugging Face embeddings
    hugging_face_api_key: str
    embedding_model_name: str = "BAAI/bge-m3"
    embedding_dimension: int = 1024

    # Database
    render_database_url: str

    # Qdrant
    qdrant_endpoint: str
    qdrant_api_key: str
    qdrant_collection: str = "agrodoctor_knowledge"

    # Model classes
    classes: dict = Field(default_factory=lambda: CLASSES)

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load configuration once and reuse it."""
    return Settings()


# Global settings instance
settings = get_settings()
