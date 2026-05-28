# YOLOv8 Training Script
# To train custom YOLOv8 on your dataset, run this script.
# Make sure you have annotated images in dataset/train/images (labels in dataset/train/labels)

from ultralytics import YOLO

def main():
    # Load a pretrained model (YOLOv8 Nano is lightweight and fast)
    model = YOLO("yolov8n.pt")

    # Train the model using our dataset.yaml
    print("Starting YOLOv8 training...")
    results = model.train(
        data="dataset/dataset.yaml", 
        epochs=50, 
        imgsz=640, 
        batch=8, 
        device="cpu" # Change to 0 if CUDA GPU is available
    )
    
    # Export the trained model to ONNX format
    model.export(format="onnx")
    print("YOLOv8 training complete. Model weights saved in runs/detect/train/weights/best.pt")

if __name__ == "__main__":
    main()
