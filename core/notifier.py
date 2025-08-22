"""
Telegram botga xabar yuborish va rasm jo'natish
"""

import requests
import cv2
import time
from config.config import (
    TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, 
    TELEGRAM_TIMEOUT, MESSAGE_DELAY, JPEG_QUALITY
)
from utils.logger import get_logger

logger = get_logger(__name__)

class TelegramNotifier:
    def __init__(self):
        """Telegram notifier ni ishga tushirish"""
        self.bot_token = TELEGRAM_BOT_TOKEN
        self.chat_id = TELEGRAM_CHAT_ID
        self.timeout = TELEGRAM_TIMEOUT
        self.message_delay = MESSAGE_DELAY
        
    def test_connection(self):
        """
        Bot connection ni tekshirish
        
        Returns:
            bool: True agar bot ishlasa
        """
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/getMe"
            response = requests.get(url, timeout=10)
            logger.info(f"🤖 Bot status: {response.status_code}")
            
            if response.status_code == 200:
                bot_info = response.json()
                logger.info(f"✅ Bot ismi: {bot_info['result']['first_name']}")
                logger.info(f"✅ Bot username: @{bot_info['result']['username']}")
                return True
            else:
                logger.error(f"❌ Bot xatolik: {response.text}")
                return False
        except Exception as e:
            logger.error(f"❌ Bot test xatolik: {str(e)}")
            return False
    
    def send_test_message(self):
        """
        Test habar jo'natish
        
        Returns:
            bool: True agar habar jo'natilsa
        """
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': '🧪 TEST: Smart Helmet Detection Bot ishlayapti!'
            }
            response = requests.post(url, data=data, timeout=10)
            logger.info(f"📨 Test habar status: {response.status_code}")
            
            if response.status_code == 200:
                logger.info("✅ Test habar jo'natildi")
                return True
            else:
                logger.error(f"❌ Test habar xatolik: {response.text}")
                return False
        except Exception as e:
            logger.error(f"❌ Test habar jo'natishda xatolik: {str(e)}")
            return False
    
    def send_violation_photos(self, cropped_image, full_image_with_box, track_id, timestamp):
        from config.config import TELEGRAM_BOT_ENABLED
        if not TELEGRAM_BOT_ENABLED:
            logger.info("ℹ️ Telegramga yuborish o'chirilgan (TELEGRAM_BOT_ENABLED=False)")
            return False
        """
        Telegram orqali 2 ta rasmni bir vaqtda jo'natish
        
        Args:
            cropped_image: Crop qilingan rasm
            full_image_with_box: To'liq rasm box bilan
            track_id: Track ID
            timestamp: Vaqt timestamp
            
        Returns:
            bool: True agar muvaffaqiyatli jo'natilsa
        """
        try:
            logger.info(f"📤 Telegram ga jo'natish boshlanmoqda - ID: {track_id}")
            
            url = f"https://api.telegram.org/bot{self.bot_token}/sendPhoto"
            
            # Crop rasmni jo'natish
            success_crop = self._send_single_photo(
                url, cropped_image, track_id, timestamp, "crop"
            )
            
            if not success_crop:
                return False
            
            # Kutish
            time.sleep(self.message_delay)
            
            # To'liq rasmni jo'natish
            success_full = self._send_single_photo(
                url, full_image_with_box, track_id, timestamp, "full"
            )
            
            if success_crop and success_full:
                logger.info(f"✅ Har ikkala rasm ham muvaffaqiyatli jo'natildi - ID: {track_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Telegram jo'natishda xatolik: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def _send_single_photo(self, url, image, track_id, timestamp, image_type):
        """
        Bitta rasmni jo'natish
        
        Args:
            url: Telegram API URL
            image: Rasm (numpy array)
            track_id: Track ID
            timestamp: Vaqt timestamp
            image_type: "crop" yoki "full"
            
        Returns:
            bool: True agar muvaffaqiyatli jo'natilsa
        """
        try:
            # Rasm encode qilish
            _, encoded_img = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
            img_bytes = encoded_img.tobytes()
            
            files = {
                'photo': (f'{image_type}.jpg', img_bytes, 'image/jpeg')
            }
            
            # Caption yaratish
            if image_type == "crop":
                caption = (f"🚨 BUZILISH ANIQLANDI!\n"
                          f"👤 ID: {track_id}\n"
                          f"⏰ Vaqt: {time.strftime('%H:%M:%S', time.localtime(timestamp))}\n"
                          f"📷 Crop qilingan rasm")
            else:
                caption = (f"📸 To'liq rasm (qizil box bilan)\n"
                          f"👤 ID: {track_id}")
            
            data = {
                'chat_id': self.chat_id,
                'caption': caption
            }
            
            logger.info(f"📷 {image_type.capitalize()} rasm jo'natilmoqda...")
            response = requests.post(url, data=data, files=files, timeout=self.timeout)
            logger.info(f"{image_type.capitalize()} rasm status: {response.status_code}")
            
            if response.status_code == 200:
                return True
            else:
                logger.error(f"❌ {image_type.capitalize()} rasm xatolik: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ {image_type.capitalize()} rasm jo'natishda xatolik: {str(e)}")
            return False
    
    def send_daily_report(self, statistics):
        """
        Kunlik hisobot jo'natish
        
        Args:
            statistics: Statistika ma'lumotlari
            
        Returns:
            bool: True agar muvaffaqiyatli jo'natilsa
        """
        try:
            message = (f"📊 KUNLIK HISOBOT\n"
                      f"📅 Sana: {time.strftime('%d.%m.%Y')}\n"
                      f"👥 Jami track qilinganlar: {statistics['total_tracked']}\n"
                      f"✅ Shlyapa kiyganlari: {statistics['helmet_count']}\n"
                      f"❌ Shlyapa kiymaganlari: {statistics['no_helmet_count']}\n"
                      f"❓ Aniqlanmaganlari: {statistics['unknown_count']}\n"
                      f"📱 Jo'natilgan buzilishlar: {statistics['total_violations_saved']}")
            
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': message
            }
            
            response = requests.post(url, data=data, timeout=self.timeout)
            
            if response.status_code == 200:
                logger.info("✅ Kunlik hisobot jo'natildi")
                return True
            else:
                logger.error(f"❌ Kunlik hisobot xatolik: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Kunlik hisobot jo'natishda xatolik: {str(e)}")
            return False
    
    def send_system_status(self, status_message):
        """
        Tizim holati haqida xabar jo'natish
        
        Args:
            status_message: Status xabari
            
        Returns:
            bool: True agar muvaffaqiyatli jo'natilsa
        """
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': f"⚙️ TIZIM: {status_message}"
            }
            
            response = requests.post(url, data=data, timeout=self.timeout)
            
            if response.status_code == 200:
                logger.info(f"✅ Status xabari jo'natildi: {status_message}")
                return True
            else:
                logger.error(f"❌ Status xabari xatolik: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Status xabari jo'natishda xatolik: {str(e)}")
            return False