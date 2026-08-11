
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

annotation_path = PROJECT_ROOT / "plant-disease-1" / "train" / "_annotations.coco.json"

with open(annotation_path,"r") as f:
    data=json.load(f)

CLASSES={}
for i,disease in enumerate(data["categories"]):
            CLASSES[i]=disease["name"]
            
            
