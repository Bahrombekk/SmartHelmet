import torch
from ultralytics import YOLO


def train_model():
    model = YOLO("yolov8n.pt")  # Load a pretrained YOLOv8 model
    # model = YOLO("yolov8n.pt")
    if torch.cuda.is_available():
        model = model.to("cuda")
        model.train(data="/home/bahrombek/Desktop/SmartHelmet/datasets/data.yaml", save_period=1, epochs=150,mosaic=0.2, patience=70, batch=28, imgsz=800,lr0=0.001)
        # model.train(data="/home/bahrombek/Desktop/head/augment/augment/Datasets_aug/data.yaml", save_period=1, epochs=150,mosaic=0.2, patience=70, batch=28, imgsz=800,lr0=0.001)
        
    else:
        print("Cuda is not Available")


if __name__ == "__main__":
    torch.multiprocessing.set_start_method("spawn", force=True)
    train_model()