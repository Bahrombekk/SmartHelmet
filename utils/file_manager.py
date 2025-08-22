"""
Rasm saqlash, katalog yaratish, fayl nomi boshqaruvi
"""

import os
import cv2
import time
from datetime import datetime
from config.config import VIOLATIONS_DIR, IMAGES_DIR, JPEG_QUALITY
from utils.logger import get_logger, log_violation_saved

logger = get_logger(__name__)

class FileManager:
    def __init__(self):
        """File manager ni ishga tushirish"""
        self.violations_dir = VIOLATIONS_DIR
        self.images_dir = IMAGES_DIR
        self.jpeg_quality = JPEG_QUALITY
        
        # Kataloglarni yaratish
        self.create_directories()
    
    def create_directories(self):
        """Kerakli kataloglarni yaratish"""
        directories = [
            self.violations_dir,
            self.images_dir,
            "logs",
            "models"
        ]
        
        for directory in directories:
            try:
                os.makedirs(directory, exist_ok=True)
                logger.debug(f"📁 Katalog yaratildi/tekshirildi: {directory}")
            except Exception as e:
                logger.error(f"❌ Katalog yaratishda xatolik {directory}: {str(e)}")
    
    def save_violation_image(self, cropped_image, track_id, timestamp):
        """
        Buzilish rasmini saqlash
        
        Args:
            cropped_image: Crop qilingan rasm
            track_id: Track ID
            timestamp: Vaqt timestamp
            
        Returns:
            str: Saqlangan fayl yo'li yoki None
        """
        try:
            # Fayl nomini yaratish
            filename = self.generate_violation_filename(track_id, timestamp)
            filepath = os.path.join(self.violations_dir, filename)
            
            # Rasmni saqlash
            success = cv2.imwrite(filepath, cropped_image, [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality])
            
            if success:
                logger.info(f"📁 Buzilish rasmi saqlandi: {filepath}")
                log_violation_saved(track_id, timestamp, filepath)
                return filepath
            else:
                logger.error(f"❌ Rasmni saqlashda xatolik: {filepath}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Violation rasmini saqlashda xatolik: {str(e)}")
            return None
    
    def save_full_image_with_box(self, full_image, track_id, timestamp):
        """
        To'liq rasmni box bilan saqlash
        
        Args:
            full_image: To'liq rasm
            track_id: Track ID
            timestamp: Vaqt timestamp
            
        Returns:
            str: Saqlangan fayl yo'li yoki None
        """
        try:
            # Fayl nomini yaratish
            filename = self.generate_full_image_filename(track_id, timestamp)
            filepath = os.path.join(self.violations_dir, filename)
            
            # Rasmni saqlash
            success = cv2.imwrite(filepath, full_image, [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality])
            
            if success:
                logger.info(f"📁 To'liq rasm saqlandi: {filepath}")
                return filepath
            else:
                logger.error(f"❌ To'liq rasmni saqlashda xatolik: {filepath}")
                return None
                
        except Exception as e:
            logger.error(f"❌ To'liq rasmni saqlashda xatolik: {str(e)}")
            return None
    
    def generate_violation_filename(self, track_id, timestamp):
        """
        Buzilish fayli uchun nom yaratish
        
        Args:
            track_id: Track ID
            timestamp: Vaqt timestamp
            
        Returns:
            str: Fayl nomi
        """
        date_str = datetime.fromtimestamp(timestamp).strftime('%Y%m%d_%H%M%S')
        return f"violation_ID{track_id}_{date_str}.jpg"
    
    def generate_full_image_filename(self, track_id, timestamp):
        """
        To'liq rasm fayli uchun nom yaratish
        
        Args:
            track_id: Track ID
            timestamp: Vaqt timestamp
            
        Returns:
            str: Fayl nomi
        """
        date_str = datetime.fromtimestamp(timestamp).strftime('%Y%m%d_%H%M%S')
        return f"full_image_ID{track_id}_{date_str}.jpg"
    
    def save_processed_video(self, output_path, fps, width, height):
        """
        Processed video writer ni yaratish
        
        Args:
            output_path: Output fayl yo'li
            fps: FPS
            width: Kenglik
            height: Balandlik
            
        Returns:
            cv2.VideoWriter: Video writer yoki None
        """
        try:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            if out.isOpened():
                logger.info(f"📹 Video writer yaratildi: {output_path}")
                return out
            else:
                logger.error(f"❌ Video writer yaratishda xatolik: {output_path}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Video writer yaratishda xatolik: {str(e)}")
            return None
    
    def cleanup_old_files(self, days_to_keep=7):
        """
        Eski fayllarni tozalash
        
        Args:
            days_to_keep: Necha kun saqlash
        """
        try:
            current_time = time.time()
            cutoff_time = current_time - (days_to_keep * 24 * 60 * 60)
            
            deleted_count = 0
            
            # Violations katalogidagi eski fayllar
            for filename in os.listdir(self.violations_dir):
                filepath = os.path.join(self.violations_dir, filename)
                
                if os.path.isfile(filepath):
                    file_time = os.path.getmtime(filepath)
                    
                    if file_time < cutoff_time:
                        try:
                            os.remove(filepath)
                            deleted_count += 1
                            logger.debug(f"🗑️ Eski fayl o'chirildi: {filename}")
                        except Exception as e:
                            logger.error(f"❌ Faylni o'chirishda xatolik {filename}: {str(e)}")
            
            if deleted_count > 0:
                logger.info(f"🧹 {deleted_count} ta eski fayl tozalandi")
            else:
                logger.info("🧹 Tozalanishi kerak bo'lgan eski fayllar yo'q")
                
        except Exception as e:
            logger.error(f"❌ Fayllarni tozalashda xatolik: {str(e)}")
    
    def get_directory_size(self, directory):
        """
        Katalog hajmini hisoblash
        
        Args:
            directory: Katalog yo'li
            
        Returns:
            int: Hajm (bayt)
        """
        try:
            total_size = 0
            
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    if os.path.exists(filepath):
                        total_size += os.path.getsize(filepath)
            
            return total_size
            
        except Exception as e:
            logger.error(f"❌ Katalog hajmini hisoblashda xatolik: {str(e)}")
            return 0
    
    def get_storage_info(self):
        """
        Storage ma'lumotlarini olish
        
        Returns:
            dict: Storage statistikasi
        """
        try:
            violations_size = self.get_directory_size(self.violations_dir)
            images_size = self.get_directory_size(self.images_dir)
            logs_size = self.get_directory_size("logs") if os.path.exists("logs") else 0
            
            # Fayllar soni
            violations_count = len([f for f in os.listdir(self.violations_dir) 
                                  if os.path.isfile(os.path.join(self.violations_dir, f))])
            
            return {
                'violations_size_mb': violations_size / (1024 * 1024),
                'images_size_mb': images_size / (1024 * 1024),
                'logs_size_mb': logs_size / (1024 * 1024),
                'total_size_mb': (violations_size + images_size + logs_size) / (1024 * 1024),
                'violations_count': violations_count
            }
            
        except Exception as e:
            logger.error(f"❌ Storage ma'lumotlarini olishda xatolik: {str(e)}")
            return {}
    
    def create_daily_backup(self):
        """
        Kunlik backup yaratish
        """
        try:
            import shutil
            
            date_str = datetime.now().strftime('%Y-%m-%d')
            backup_dir = f"backups/backup_{date_str}"
            
            os.makedirs(backup_dir, exist_ok=True)
            
            # Violations katalogini nusxalash
            if os.path.exists(self.violations_dir):
                shutil.copytree(self.violations_dir, 
                               os.path.join(backup_dir, "violations"), 
                               dirs_exist_ok=True)
            
            # Logs fayllarini nusxalash
            if os.path.exists("logs"):
                shutil.copytree("logs", 
                               os.path.join(backup_dir, "logs"), 
                               dirs_exist_ok=True)
            
            logger.info(f"💾 Kunlik backup yaratildi: {backup_dir}")
            
        except Exception as e:
            logger.error(f"❌ Backup yaratishda xatolik: {str(e)}")