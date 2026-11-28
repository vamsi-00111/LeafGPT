
import torch
import cv2
import numpy as np

from config.CONFIG import settings
from helper.logs import logger


class PredictionService:

    def __init__(self):
        self.device = torch.device("cpu")

        logger.info("Loading Faster R-CNN model...")

        self.model = torch.load(
            settings.model_path,
            map_location=self.device,
            weights_only=False
        )

        self.model.to(self.device)
        self.model.eval()

        self.classes = settings.classes
        self.confidence = settings.prediction_confidence

        logger.info("Faster R-CNN model loaded successfully")

    @torch.inference_mode()
    def predict(self, image: np.ndarray) -> list[dict]:

        if image is None or image.size == 0:
            raise ValueError("Invalid image")

        # Convert RGB image into a PyTorch tensor
        tensor = (
            torch.from_numpy(image.copy())
            .permute(2, 0, 1)
            .float()
            / 255.0
        )

        tensor = tensor.to(self.device)

        predictions = self.model([tensor])[0]

        detections = []

        for box, label, score in zip(
            predictions["boxes"],
            predictions["labels"],
            predictions["scores"]
        ):

            confidence = float(score.item())

            if confidence < self.confidence:
                continue

            class_id = int(label.item())

            disease_name = self.classes.get(class_id)

            if disease_name is None:
                logger.warning("Unknown predicted class ID: %s", class_id)
                continue

            detections.append({
                "disease": disease_name,
                "class_id": class_id,
                "confidence": round(confidence, 4),
                "bbox": box.cpu().tolist()
            })

        return detections


