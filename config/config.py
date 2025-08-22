"""
Barcha sozlamalar - Telegram, API, polygon, thresholds
"""

# Telegram bot sozlamalari
TELEGRAM_BOT_ENABLED = True  # True bo'lsa, Telegramga yuboradi, False bo'lsa yubormaydi
TELEGRAM_BOT_TOKEN = "7688030501:AAH-vPO2a7FIu0oDGUzHpJa3Je7LASi505M"
TELEGRAM_CHAT_ID = "6036366867"

# YOLO model sozlamalari
MODEL_PATH = "/home/bahrombek/Desktop/SmartHelmet/models/best.pt"
CONFIDENCE_THRESHOLD = 0.6
TRACKER_TYPE = "botsort.yaml"

# Class ID lar
CLASS_IDS = {
    'PERSON': 0,
    'HEAD': 1,
    'NO_HEAD': 2
}

# Video sozlamalari
VIDEO_PATH = "rtsp://admin:1q2w3e4r5t@10.21.10.169:554/stream1"
OUTPUT_VIDEO_PATH = "processed_video1.mp4"
SAVE_VIDEO = False

# Fayl yo'llari
IMAGES_DIR = "images"
VIOLATIONS_DIR = "runs/violations"
MODELS_DIR = "models"

# Polygon koordinatalari (agar kerak bo'lsa - hozircha bo'sh)
POLYGON_POINTS = []  # [(x1,y1), (x2,y2), (x3,y3), (x4,y4)]
USE_POLYGON_FILTER = False

# Backend API sozlamalari (agar kerak bo'lsa)
BACKEND_API_URL = "https://api-vision.das-uty.uz/api/v1/camera/create"
CAMERA_NAME = "CAM_001"
COMPANY_NAME = "DAS-UTY"
USE_BACKEND_API = False

# Threshold sozlamalari
HELMET_DETECTION_THRESHOLD = 0.6
JPEG_QUALITY = 95

# Telegram timeout sozlamalari
TELEGRAM_TIMEOUT = 30
MESSAGE_DELAY = 1  # sekund

# Logging sozlamalari
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"