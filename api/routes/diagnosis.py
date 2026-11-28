
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from database.dependencies import get_db
from database.crud_operations import DiagnosisRepository
from helper.logs import logger

import cv2
import numpy as np

from fastapi import File, Form, Request, UploadFile

from app.chat_model import AgroDoctorChat
from helper.predicter import PredictionService
from services.diagnosis_service import DiagnosisService
from api.routes.chat import get_chat_service


router = APIRouter(
    prefix="/api/diagnoses",
    tags=["Diagnosis History"]
)

def get_prediction_service(request: Request) -> PredictionService:
    return request.app.state.prediction_service


class DiagnosisCreate(BaseModel):
    # Temporary identity fields for development.
    # Authentication will supply these in production.
    user_id: str = Field(min_length=1, max_length=255)
    username: str = Field(min_length=1, max_length=255)

    plant_name: str = Field(min_length=1, max_length=150)
    disease_name: str = Field(min_length=1, max_length=255)
    prescribed_medication: str = Field(min_length=1)


class DiagnosisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: str
    username: str
    plant_name: str
    disease_name: str
    prescribed_medication: str
    created_at: datetime


@router.post("/", response_model=DiagnosisResponse, status_code=201)
def save_diagnosis(
    payload: DiagnosisCreate,
    db: Session = Depends(get_db)
):
    try:
        repository = DiagnosisRepository(db)

        record = repository.upsert_record(
            user_id=payload.user_id,
            username=payload.username,
            plant_name=payload.plant_name,
            disease_name=payload.disease_name,
            prescribed_medication=payload.prescribed_medication
        )

        if record is None:
            raise HTTPException(
                status_code=500,
                detail="Unable to save diagnosis"
            )

        db.refresh(record)

        return record

    except HTTPException:
        raise

    except Exception:
        logger.exception("Failed to save diagnosis")

        raise HTTPException(
            status_code=500,
            detail="Unable to save diagnosis"
        )
    
MAX_IMAGE_SIZE = 10 * 1024 * 1024


@router.post("/analyze")
def analyze_plant(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    username: str = Form(...),
    plant_name: str = Form(...),
    session_id: str = Form(...),
    prediction_service: PredictionService = Depends(
        get_prediction_service
    ),
    chat_service: AgroDoctorChat = Depends(get_chat_service),
    db: Session = Depends(get_db),
):
    try:
        image_bytes = file.file.read(MAX_IMAGE_SIZE + 1)

        if not image_bytes:
            raise HTTPException(400, detail="Uploaded image is empty")

        if len(image_bytes) > MAX_IMAGE_SIZE:
            raise HTTPException(413, detail="Image exceeds 10 MB")

        image_array = np.frombuffer(image_bytes, dtype=np.uint8)

        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if image is None:
            raise HTTPException(400, detail="Invalid image file")

        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        diagnosis_service = DiagnosisService(
            prediction_service=prediction_service,
            chat_service=chat_service,
            db=db
        )

        return diagnosis_service.analyze(
            image=image,
            user_id=user_id,
            username=username,
            plant_name=plant_name,
            session_id=session_id
        )

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(400, detail=str(exc))

    except Exception:
        logger.exception("Complete plant diagnosis failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to complete plant diagnosis"
        )

    finally:
        file.file.close()

@router.get("/history", response_model=list[DiagnosisResponse])
def get_diagnosis_history(
    user_id: str,
    db: Session = Depends(get_db)
):
    try:
        repository = DiagnosisRepository(db)

        records = repository.get_user_records(
            user_id=user_id
        )

        return records

    except Exception:
        logger.exception("Failed to retrieve diagnosis history")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve diagnosis history"
        )

