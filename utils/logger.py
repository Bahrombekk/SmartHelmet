"""
Loglarni boshqarish (info, error, warning)
"""

import logging
import os
from datetime import datetime
from config.config import LOG_LEVEL, LOG_FORMAT

def setup_logger():
    """Logger sozlamalarini o'rnatish"""
    
    # Logs katalogini yaratish
    logs_dir = "logs"
    os.makedirs(logs_dir, exist_ok=True)
    
    # Log fayl nomi (sana bilan)
    log_filename = f"{logs_dir}/helmet_detection_{datetime.now().strftime('%Y-%m-%d')}.log"
    
    # Logger konfiguratsiyasi
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper()),
        format=LOG_FORMAT,
        handlers=[
            # Faylga yozish
            logging.FileHandler(log_filename, encoding='utf-8'),
            # Konsolga chiqarish
            logging.StreamHandler()
        ]
    )
    
    # Root logger ni olish
    logger = logging.getLogger()
    
    # Custom formatter qo'shish
    class ColoredFormatter(logging.Formatter):
        """Rangli log formatter"""
        
        COLORS = {
            'DEBUG': '\033[36m',    # Cyan
            'INFO': '\033[32m',     # Green
            'WARNING': '\033[33m',  # Yellow
            'ERROR': '\033[31m',    # Red
            'CRITICAL': '\033[35m', # Magenta
        }
        RESET = '\033[0m'
        
        def format(self, record):
            # Konsol handleri uchun rangli format
            if hasattr(record, 'stream') and record.stream:
                log_message = super().format(record)
                return f"{self.COLORS.get(record.levelname, '')}{log_message}{self.RESET}"
            else:
                # Fayl handleri uchun oddiy format
                return super().format(record)
    
    # Handlerlarga formatter qo'llash
    colored_formatter = ColoredFormatter(LOG_FORMAT)
    
    for handler in logger.handlers:
        if isinstance(handler, logging.StreamHandler) and not isinstance(handler, logging.FileHandler):
            handler.setFormatter(colored_formatter)
    
    return logger

def get_logger(name=None):
    """
    Logger instance ni olish
    
    Args:
        name: Logger nomi (odatda __name__)
        
    Returns:
        logging.Logger: Logger instance
    """
    return logging.getLogger(name)

# Logger ni ishga tushirish
setup_logger()

def log_system_info():
    """Tizim ma'lumotlarini loglash"""
    logger = get_logger(__name__)
    
    logger.info("="*60)
    logger.info("🤖 SMART HELMET DETECTION SYSTEM")
    logger.info("="*60)
    logger.info(f"⏰ Ishga tushirildi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Python va kutubxonalar versiyasi
    import sys
    logger.info(f"🐍 Python versiyasi: {sys.version}")
    
    try:
        import cv2
        logger.info(f"📷 OpenCV versiyasi: {cv2.__version__}")
    except ImportError:
        logger.warning("❌ OpenCV topilmadi")
    
    try:
        from ultralytics import __version__ as ultralytics_version
        logger.info(f"🎯 Ultralytics versiyasi: {ultralytics_version}")
    except ImportError:
        logger.warning("❌ Ultralytics topilmadi")
    
    logger.info("="*60)

def log_performance_metrics(fps, detection_count, processing_time):
    """
    Performance metrikalarini loglash
    
    Args:
        fps: Frames per second
        detection_count: Detection soni
        processing_time: Processing vaqti (sekund)
    """
    logger = get_logger(__name__)
    
    logger.info(f"📊 Performance: FPS={fps:.2f}, Detections={detection_count}, Time={processing_time:.3f}s")

def log_violation_saved(track_id, timestamp, file_path):
    """
    Saqlangan buzilish haqida log
    
    Args:
        track_id: Track ID
        timestamp: Vaqt
        file_path: Fayl yo'li
    """
    logger = get_logger(__name__)
    
    logger.warning(f"🚨 BUZILISH SAQLANDI: ID={track_id}, Vaqt={timestamp}, Fayl={file_path}")

def log_telegram_sent(track_id, success):
    """
    Telegram jo'natish haqida log
    
    Args:
        track_id: Track ID
        success: Jo'natish muvaffaqiyatli bo'lganmi
    """
    logger = get_logger(__name__)
    
    if success:
        logger.info(f"📱 TELEGRAM MUVAFFAQIYATLI: ID={track_id}")
    else:
        logger.error(f"📱 TELEGRAM XATOLIK: ID={track_id}")

def log_error_with_traceback(error_message):
    """
    Xatolikni traceback bilan loglash
    
    Args:
        error_message: Xatolik xabari
    """
    logger = get_logger(__name__)
    
    import traceback
    logger.error(f"❌ XATOLIK: {error_message}")
    logger.error(f"📍 Traceback:\n{traceback.format_exc()}")

def log_daily_summary(statistics):
    """
    Kunlik xulosa
    
    Args:
        statistics: Statistika ma'lumotlari
    """
    logger = get_logger(__name__)
    
    logger.info("📋 KUNLIK XULOSA:")
    logger.info(f"   👥 Jami track: {statistics.get('total_tracked', 0)}")
    logger.info(f"   ✅ Helmet: {statistics.get('helmet_count', 0)}")
    logger.info(f"   ❌ No helmet: {statistics.get('no_helmet_count', 0)}")
    logger.info(f"   ❓ Unknown: {statistics.get('unknown_count', 0)}")
    logger.info(f"   📱 Violations sent: {statistics.get('total_violations_saved', 0)}")

def log_config_loaded(config_file):
    """
    Konfiguratsiya yuklangani haqida log
    
    Args:
        config_file: Konfiguratsiya fayl nomi
    """
    logger = get_logger(__name__)
    logger.info(f"⚙️ Konfiguratsiya yuklandi: {config_file}")

def log_model_loaded(model_path, classes_count):
    """
    Model yuklangani haqida log
    
    Args:
        model_path: Model fayl yo'li
        classes_count: Classlar soni
    """
    logger = get_logger(__name__)
    logger.info(f"🎯 Model yuklandi: {model_path} ({classes_count} class)")

def log_video_info(video_path, fps, resolution, total_frames):
    """
    Video ma'lumotlari haqida log
    
    Args:
        video_path: Video fayl yo'li
        fps: FPS
        resolution: Razrешение (width, height)
        total_frames: Jami framlar soni
    """
    logger = get_logger(__name__)
    logger.info(f"🎬 Video info: {video_path}")
    logger.info(f"   📊 {resolution[0]}x{resolution[1]} @ {fps:.2f} FPS")
    logger.info(f"   🎞️ Jami framlar: {total_frames}")
    logger.info(f"   ⏱️ Davomiyligi: {total_frames/fps:.2f} sekund")