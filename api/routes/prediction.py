
import cv2
import numpy as np

from fastapi import APIRouter, HTTPException, Request, UploadFile, File

from helper.logs import logger


router = APIRouter(
    prefix="/api/prediction",
    tags=["Plant Disease Prediction"]
)

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/predict")
def predict_disease(
    request: Request,
    file: UploadFile = File(...)
):

    try:
        # Read uploaded image
        image_bytes = file.file.read(MAX_IMAGE_SIZE + 1)

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded image is empty"
            )

        if len(image_bytes) > MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Image size cannot exceed 10 MB"
            )

        # Decode image
        image_array = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        image = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR
        )

        if image is None:
            raise HTTPException(
                status_code=400,
                detail="Invalid image file"
            )

        # OpenCV BGR -> RGB
        image = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB
        )

        # Reuse the already loaded prediction model
        prediction_service = request.app.state.prediction_service

        detections = prediction_service.predict(image)

        return {
            "filename": file.filename,
            "total_detections": len(detections),
            "detections": detections
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("Plant disease prediction failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the image"
        )

    finally:
        file.file.close()
