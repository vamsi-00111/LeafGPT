import torch
from torch.utils.data import Dataset
import os
import json
import cv2




class PlantDiseaseDataset(Dataset):
    def __init__(self,folder_path,transform=None):
        self.folder_path=folder_path
        self.images=[]
        self.bbox=[]
        self.category_id=[]
        self.area=[]
        self.crowd=[]
        
        self.transform=transform
        
        
        with open (os.path.join(self.folder_path,"_annotations.coco.json"),"r" ) as file:
            data=json.load(file)
        self.data=data
        
        for i,image_path in enumerate(data["images"]):
            image_id=image_path["id"]
            Boxes=[]
            labels=[]
            area=[]
            crowd=[]
            for annotation in data["annotations"]:
                if image_id==annotation["image_id"]:
                    Boxes.append(annotation["bbox"])
                    labels.append(annotation["category_id"])
                    area.append(annotation["area"])
                    crowd.append(annotation["iscrowd"])
                    
            
            self.bbox.append(Boxes)
                    
                     
            self.category_id.append(labels)
            self.area.append(area)
            self.crowd.append(crowd)
            
            
        
            
            self.images.append(image_path["file_name"])
            
    
    def __len__(self):
        return len(self.images)
    
    def __getitem__(self, idx):
        
        bbox=self.bbox[idx]
        bbox = torch.tensor(self.bbox[idx], dtype=torch.float32)
        category_id=self.category_id[idx]
        category_id = torch.tensor(category_id, dtype=torch.int64)
        
        area=self.area[idx]
        area = torch.tensor(area, dtype=torch.float32)
        
        is_crowd=self.crowd[idx]
        is_crowd = torch.tensor(is_crowd, dtype=torch.long)
        
        boxes=[]
        for box in bbox:
           x,y,w,h=box
           boxes.append([x,y,x+w,y+h])
           
        boxes=torch.tensor(boxes,dtype=torch.float32)
           
                
                
            
        
        target = {
            "boxes": boxes,
            "labels": category_id,
            "image_id": torch.tensor([idx]),
            "area": area,
            "iscrowd": is_crowd
        }
        
        

        image_path=os.path.join(self.folder_path,self.images[idx])
        image=cv2.imread(image_path)
        image=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
        
        if self.transform:
           image= self.transform(image)
           
        else:
            tensor=torch.from_numpy(image)
            
        
        tensor=tensor.permute(2,0,1).float()/255.0
        
        
        return tensor,target

def collate_fn(batch):
    return tuple(zip(*batch))
        
        
        


