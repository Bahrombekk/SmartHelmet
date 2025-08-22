from ultralytics import YOLO

# Load the YOLO11 model
model = YOLO("/home/bahrombek/Desktop/SmartHelmet/models/best.pt")

# Export the model to ONNX format
model.export(format="onnx")  # creates 'yolo11n.onnx'

# Load the exported ONNX model
onnx_model = YOLO("/home/bahrombek/Desktop/SmartHelmet/models/best.onnx")

# Run inference
results = onnx_model("https://ultralytics.com/images/bus.jpg")