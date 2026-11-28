
from sqlalchemy.orm import Session

from app.chat_model import AgroDoctorChat
from database.crud_operations import DiagnosisRepository
from helper.predicter import PredictionService
from helper.logs import logger


class DiagnosisService:

    def __init__(
        self,
        prediction_service: PredictionService,
        chat_service: AgroDoctorChat,
        db: Session
    ):
        self.prediction_service = prediction_service
        self.chat_service = chat_service
        self.repository = DiagnosisRepository(db)

    def analyze(
        self,
        image,
        user_id: str,
        username: str,
        plant_name: str,
        session_id: str
    ):

        # 1. Detect diseases
        detections = self.prediction_service.predict(image)

        if not detections:
            return {
                "diagnosis_saved": False,
                "message": "No disease was detected with sufficient confidence.",
                "detections": [],
                "recommendation": None,
                "sources": []
            }

        # 2. Prepare disease information for the AI assistant
        detected_diseases = [
            detection["disease"]
            for detection in detections
        ]

        disease_context = ", ".join(set(detected_diseases))

        question = (
            f"The plant is {plant_name}. "
            f"Our image detection model identified: {disease_context}. "
            "Explain the relevant symptoms and provide treatment and "
            "prevention guidance using only verified retrieved information. "
            "Mention uncertainty and avoid unsupported medication or dosage advice."
        )

        # 3. Retrieve agricultural knowledge and generate guidance
        chat_result = self.chat_service.chat(
            question=question,
            session_id=session_id
        )

        recommendation = chat_result["answer"]

        # 4. Save the completed diagnosis
        record = self.repository.upsert_record(
            user_id=user_id,
            username=username,
            plant_name=plant_name,
            disease_name=disease_context,
            prescribed_medication=recommendation
        )

        if record is None:
            raise RuntimeError("Failed to save diagnosis")

        logger.info(
            "Diagnosis saved successfully. Record ID: %s",
            record.id
        )

        # 5. Return the complete result
        return {
            "diagnosis_saved": True,
            "diagnosis_id": record.id,
            "detections": detections,
            "recommendation": recommendation,
            "sources": chat_result["sources"]
        }
