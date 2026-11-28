
import json
from pathlib import Path

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict






PROJECT_ROOT = Path(__file__).resolve().parent.parent

annotation_path = PROJECT_ROOT / "plant-disease-1" / "train" / "_annotations.coco.json"

with open(annotation_path,"r") as f:
    data=json.load(f)


CLASSES = {
    category["id"]: category["name"]
    for category in data["categories"]
}





# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):

    # Application
    app_name: str ="AgroDoctor AI"

    model_path: Path = BASE_DIR / "best_model.pth"
    prediction_confidence: float = 0.5
   

    # AWS
    aws_region: str 
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None
  

    # S3
    s3_bucket_name: str

    groq_api_key: str
    chat_model_name: str = "openai/gpt-oss-120b"

    hugging_face_api_key: str
    embedding_model_name: str = "BAAI/bge-m3"
    embedding_dimension: int = 1024

   

    # Database
    render_database_url: str

    qdrant_endpoint: str
    qdrant_api_key: str
    qdrant_collection: str = "agrodoctor_knowledge"

    classes: dict = Field(default_factory=lambda: CLASSES)

    


   

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load configuration once and reuse it."""
    return Settings()


# Global settings instance
settings = get_settings()


            
            
