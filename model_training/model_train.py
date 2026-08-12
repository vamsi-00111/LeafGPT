import torchvision
from torchvision.models.detection import( fasterrcnn_resnet50_fpn,
                                         FasterRCNN_ResNet50_FPN_Weights)
import torch
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from pathlib import Path



import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))
from config.CONFIG import CLASSES




def train_data(train_data_loader,num_epochs,classes=CLASSES):
        '''This function used to train the dataset'''
    

        model=fasterrcnn_resnet50_fpn(weights=FasterRCNN_ResNet50_FPN_Weights.DEFAULT)
        device="cuda" if torch.cuda.is_available() else "cpu"



        in_features = model.roi_heads.box_predictor.cls_score.in_features
        num_classes=len(classes)+1 

        model.roi_heads.box_predictor = FastRCNNPredictor(
            in_features,
            num_classes
            
        )

        model.to(device=device)

        optimizer = torch.optim.SGD(
            model.parameters(),
            lr=0.005,
            momentum=0.9,
            weight_decay=0.0005
        )

        
        best_trian_loss = float("inf")

        model.train()

        for epoch in range(num_epochs):

            running_loss = 0

            for i,(images, targets )in enumerate(train_data_loader):

                images = [img.to(device) for img in images]

                targets = [
                    {k: v.to(device) for k, v in t.items()}
                    for t in targets
                ]
                
                optimizer.zero_grad()

                losses= model(images, targets)
           
            

                loss=sum(v for v in losses.values())
                


               

                loss.backward()

                optimizer.step()

                running_loss += loss.item()

            avg_train_loss = running_loss / len(train_data_loader)

            print(
                    f"Epoch [{epoch+1}/{num_epochs}] |"
                    f"Train Loss: {avg_train_loss:.4f} |")
                    
            #  For validating the model we can add the code here but I think its not necessary for me 
            # If you want u can validate the model accuracy here
            
            # model.eval()

            # for images, targets in valid_data_loader:

            #     images = [img.to(device) for img in images]

            #     with torch.no_grad():
            #         predictions = model(images)
            #         losses= model(images, targets)
                                
                        

            
            if avg_train_loss < best_train_loss:

                    best_train_loss = avg_train_loss

                    torch.save(model, "best_model.pth")

                    print("Best model saved!")
