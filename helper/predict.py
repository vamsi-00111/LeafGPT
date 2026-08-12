import cv2
import torch
import matplotlib.pyplot as plt

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from config.CONFIG import CLASSES


class Predict:

    def __init__(
        self,
        model_path,
        image_path=None,
        img_array=None,
        device="cpu",
        classes=CLASSES
    ):

        self.model_path = model_path
        self.image_path = image_path
        self.device = torch.device(device)
        self.classes = classes
        self.img_array=img_array

        
        self.model = torch.load(
            model_path,
            weights_only=False
        )

        self.model.to(self.device)
        self.model.eval()
        
        if image_path is not None :
        
            image = cv2.imread(str(image_path))

            if image is None:
                raise FileNotFoundError(
                    f"Image not found: {image_path}"
                )

            image = cv2.cvtColor(
                image,
                cv2.COLOR_BGR2RGB
            )

        
            self.original = image.copy()

        
            self.tensored_image = (
                torch.from_numpy(image)
                .permute(2, 0, 1)
                .float()
                / 255.0
            )

            self.tensored_image = self.tensored_image.to(
                self.device
            )
            
        elif img_array is not None:
            
            
            self.original = img_array.copy()
            self.tensored_image = (
                        torch.from_numpy(img_array)
                        .permute(2, 0, 1)
                        .float()
                        / 255.0
                    )
        
            self.tensored_image = self.tensored_image.to(
                        self.device
                    )
        else:
            raise ValueError("You should provide either image_path or img_array")
    

      
        self.predicted_results = self.predict()


    def predict(self):

        with torch.no_grad():

            
            pred = self.model(
                [self.tensored_image]
            )

        return pred


    def draw_boxes(self, pred=None, confidence=0.5):

        if pred is None:
            pred = self.predicted_results

        image = self.original.copy()

        for box, label, score in zip(
            pred[0]["boxes"],
            pred[0]["labels"],
            pred[0]["scores"]
        ):

            score_value = score.item()

            if score_value < confidence:
                continue

            x1, y1, x2, y2 = box.int().cpu().tolist()

            label_id = label.item()

            cv2.rectangle(
                image,
                (x1, y1),
                (x2, y2),
                (255, 0, 0),
                2
            )

            text = (
                f"{self.classes[label_id]} "
                f"{score_value:.2f}"
            )

            cv2.putText(
                image,
                text,
                (x1, max(y1 - 5, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 0),
                2,
                cv2.LINE_AA
            )

        return image
    
    def visualise(self):
        
        
            
        img_array=self.draw_boxes()
            

        
        plt.figure(figsize=(10, 10))
        plt.imshow(img_array)
        plt.axis("off")
        plt.show()


pred = Predict(
    f"{PROJECT_ROOT}/best_model.pth",
    f"{PROJECT_ROOT}/plant-disease-1/valid/gray_mold275_jpg.rf.6c6877e3015ab62d467878749fd0d51c.jpg"
)

pred.visualise()

