"""
Buzilishlarni backend API ga jo'natish
"""

import requests
import json
import time
import base64
import cv2
from config.config import BACKEND_API_URL, USE_BACKEND_API
from utils.logger import get_logger

logger = get_logger(__name__)

class BackendClient:
    def send_violation(self, camera_name, company_name, crop_img, full_img):
        """
        Buzilish ma'lumotlarini backend API ga base64 va JSON orqali yuborish
        Args:
            camera_name (str): Kamera nomi
            company_name (str): Korxona nomi
            cropped_image_path (str): Crop rasm fayl yo'li
            full_image_path (str): To'liq rasm fayl yo'li
        Returns:
            bool: Yuborish muvaffaqiyatli bo'lsa True
        """
        if not self.use_backend:
            logger.info("ℹ️ Backend API ishlatilmaydi (send_violation chaqirildi)")
            return False
        try:
            # Crop rasmni base64 ga o'girish
            #crop_img = cv2.imread(cropped_image_path)
            _, crop_buffer = cv2.imencode('.jpg', crop_img)
            crop_base64 = base64.b64encode(crop_buffer).decode('utf-8')

            # Full rasmni base64 ga o'girish
            #full_img = cv2.imread(full_image_path)
            # (ixtiyoriy) o'lchamini kichraytirish
            full_img = cv2.resize(full_img, (640, 480))
            _, full_buffer = cv2.imencode('.jpg', full_img)
            full_base64 = base64.b64encode(full_buffer).decode('utf-8')

            payload = {
                "companyName": company_name,
                "cameraName": camera_name,
                "definedImageBase64": crop_base64,
                "fullPictureBase64": full_base64
            }
            headers = {'Content-Type': 'application/json'}
            response = requests.post(self.api_url, json=payload, headers=headers)
            if response.status_code == 200:
                logger.info(f"✅ Backend ga buzilish yuborildi: Kamera={camera_name}, Korxona={company_name}")
                return True
            else:
                logger.error(f"❌ Backend xatolik: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            logger.error(f"❌ Backendga yuborishda xatolik: {str(e)}")
            return False
    def __init__(self):
        """Backend client ni ishga tushirish"""
        self.api_url = BACKEND_API_URL
        self.use_backend = USE_BACKEND_API
        self.timeout = 30
        
        if self.use_backend:
            logger.info(f"✅ Backend API faollashtirildi: {self.api_url}")
        else:
            logger.info("ℹ️ Backend API ishlatilmaydi")
    
#    def test_connection(self):
#        """
#        Backend API connection ni tekshirish
#        
#        Returns:
#            bool: True agar API ishlasa
#        """
#        if not self.use_backend:
#            return True
#        
#        try:
#            # Health check endpoint
#            url = f"{self.api_url}/health"
#            response = requests.get(url, timeout=10)
#            
#            if response.status_code == 200:
#                logger.info("✅ Backend API ulanish muvaffaqiyatli")
#                return True
#            else:
#                logger.error(f"❌ Backend API xatolik: {response.status_code}")
#                return False
#                
#        except Exception as e:
#            logger.error(f"❌ Backend API test xatolik: {str((e))}")
#            return False