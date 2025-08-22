#!/usr/bin/env python3
"""
Smart Helmet Detection System - Asosiy ishga tushiruvchi fayl
"""

import cv2
import time
import signal
import sys
from config.config import *
from core.detector import HelmetDetector
from core.tracker import HelmetTracker
from core.polygon_filter import PolygonFilter
from core.notifier import TelegramNotifier
from core.backend_client import BackendClient
from utils.logger import (get_logger, log_system_info, log_performance_metrics, log_video_info, log_daily_summary)
from utils.file_manager import FileManager
from utils.draw_utils import DrawUtils

# Logger ni olish
logger = get_logger(__name__)

class HelmetDetectionSystem:
    def __init__(self):
        """Helmet Detection System ni ishga tushirish"""
        logger.info("🚀 Helmet Detection System ishga tushirilmoqda...")
        
        # Komponentlarni ishga tushirish
        self.detector = HelmetDetector()
        self.tracker = HelmetTracker()
        self.polygon_filter = PolygonFilter()
        self.telegram_notifier = TelegramNotifier()
        self.backend_client = BackendClient()
        self.file_manager = FileManager()
        self.draw_utils = DrawUtils()
        
        # Video writer
        self.video_writer = None
        
        # Performance tracking
        self.frame_count = 0
        self.total_processing_time = 0.0
        
        # Signal handler qo'shish
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        logger.info("✅ Barcha komponentlar ishga tushirildi")
    
    def signal_handler(self, signum, frame):
        """Graceful shutdown"""
        logger.info(f"📡 Signal qabul qilindi: {signum}")
        self.cleanup_and_exit()
    
    def initialize_connections(self):
        """Tashqi ulanishlarni tekshirish va ishga tushirish"""
        logger.info("🔍 Tashqi ulanishlar tekshirilmoqda...")
        
        # Telegram bot tekshirish
        if not self.telegram_notifier.test_connection():
            logger.error("❌ Telegram bot bilan bog'lanib bo'lmadi!")
            return False
        
        # Test habar jo'natish
        if not self.telegram_notifier.send_test_message():
            logger.error("❌ Telegram test habarini jo'natib bo'lmadi!")
            return False
        
        # Backend API tekshirish
        #if not self.backend_client.test_connection():
        #    logger.warning("⚠️ Backend API bilan bog'lanib bo'lmadi (ixtiyoriy)")
        
        logger.info("✅ Tashqi ulanishlar muvaffaqiyatli")
        return True
    
    def setup_video_capture(self, video_path):
        """Video capture ni sozlash"""
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise ValueError(f"Video faylni ochib bo'lmadi: {video_path}")
            
            # Video ma'lumotlari
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0
            
            # Video ma'lumotlarini loglash
            log_video_info(video_path, fps, (width, height), total_frames)
            
            # Video writer ni sozlash (agar kerak bo'lsa)
            if SAVE_VIDEO:
                self.video_writer = self.file_manager.save_processed_video(
                    OUTPUT_VIDEO_PATH, fps, width, height
                )
            
            return cap, {
                'fps': fps,
                'width': width,
                'height': height,
                'total_frames': total_frames,
                'duration': duration
            }
            
        except Exception as e:
            logger.error(f"❌ Video setup da xatolik: {str(e)}")
            return None, None
    
    def process_frame(self, frame, frame_number, video_info):
        """Bitta frame ni qayta ishlash"""
        start_time = time.time()
        
        try:
            # 1. Object detection
            detection_results = self.detector.detect_objects(frame)
            
            # 2. Polygon filter (agar faol bo'lsa)
            detection_results['person_detections'] = self.polygon_filter.filter_persons(
                detection_results['person_detections']
            )
            
            # 3. Tracking va status update
            updated_persons = self.tracker.update_helmet_status(detection_results, self.detector)
            
            # 4. Buzilishlarni saqlash va jo'natish
            for person in updated_persons:
                if person.get('is_new_violation', False):
                    self.handle_violation(frame, person)
            
            # 5. Frame ga chizish
            processed_frame = self.draw_frame_info(frame, updated_persons, video_info, frame_number)
            
            # 6. Performance tracking
            processing_time = time.time() - start_time
            self.total_processing_time += processing_time
            self.frame_count += 1
            
            # Har 100 frame da performance loglash
            if frame_number % 100 == 0:
                instant_fps = 1.0 / processing_time if processing_time > 0 else 0
                logger.info(f"Frame: {frame_number} | Instant FPS: {instant_fps:.2f} | Processing time: {processing_time:.4f}s")
                avg_fps = 1.0 / (self.total_processing_time / self.frame_count) if self.frame_count > 0 else 0
                log_performance_metrics(avg_fps, len(updated_persons), processing_time)
            
            return processed_frame
            
        except Exception as e:
            logger.error(f"❌ Frame {frame_number} da xatolik: {str(e)}")
            return frame
    
    def handle_violation(self, frame, person):
        """Buzilishni qayta ishlash"""
        try:
            track_id = person['track_id']
            # Agar bu track_id allaqachon saqlangan bo'lsa, qayta yuborilmasin
            if track_id in self.tracker.saved_violations:
                return
            self.tracker.mark_violation_saved(track_id)
            timestamp = int(time.time())
            x1, y1, x2, y2 = map(int, person['box'])

            # Crop qilingan rasmni yaratish
            y1_adj = max(y1 - 10, 0)
            x1_adj = max(x1 - 5, 0)
            x2_adj = min(x2 + 5, frame.shape[1])
            y2_adj = min(y2 + 5, frame.shape[0])

            cropped_frame = frame[y1_adj:y2_adj, x1_adj:x2_adj].copy()

            # To'liq rasmda faqat shu person uchun qizil box chizish
            full_image_with_box = frame.copy()
            cv2.rectangle(full_image_with_box, (x1, y1), (x2, y2), (0, 0, 255), 3)

            # Label qo'shish
            label = f"NO HELMET - ID:{track_id}"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
            cv2.rectangle(full_image_with_box, (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), (0, 0, 255), -1)
            cv2.putText(full_image_with_box, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            # Fayllarga saqlash
            if cropped_frame.size > 0:
                violation_path = self.file_manager.save_violation_image(
                    cropped_frame, track_id, timestamp
                )
                full_image_path = self.file_manager.save_full_image_with_box(
                    full_image_with_box, track_id, timestamp
                )

                # Telegram ga jo'natish
                telegram_success = self.telegram_notifier.send_violation_photos(
                    cropped_frame, full_image_with_box, track_id, timestamp
                )

                # Backend API ga jo'natish
                backend_success = None
                if hasattr(self.backend_client, 'send_violation'):
                    backend_success = self.backend_client.send_violation(
                        camera_name=CAMERA_NAME, company_name=COMPANY_NAME,
                         crop_img=cropped_frame, full_img=full_image_with_box
                    
                    )

                logger.info(f"🚨 Buzilish qayta ishlandi - ID: {track_id}, "
                           f"Telegram: {telegram_success}, Backend: {backend_success}")

        except Exception as e:
            logger.error(f"❌ Buzilishni qayta ishlashda xatolik: {str(e)}")
    
    def draw_frame_info(self, frame, persons, video_info, frame_number):
        """Frame ga ma'lumotlarni chizish"""
        try:
            # FPS hisoblash
            current_fps = video_info['fps'] if 'fps' in video_info else 30.0
            if self.frame_count > 0:
                avg_processing_time = self.total_processing_time / self.frame_count
                current_fps = 1.0 / avg_processing_time if avg_processing_time > 0 else 30.0
            
            # Person boxlarini chizish
            for person in persons:
                frame = self.draw_utils.draw_person_box(frame, person)
            
            # Polygon chizish (agar faol bo'lsa)
            frame = self.polygon_filter.draw_polygon(frame)
            
            # FPS ko'rsatish
            frame = self.draw_utils.draw_fps(frame, current_fps)
            
            # Statistika chizish
            statistics = self.tracker.get_statistics()
            frame = self.draw_utils.draw_statistics(frame, statistics)
            
            # Tizim ma'lumotlari
            system_info = {
                'camera_id': 'CAM_001',
                'status': 'ACTIVE'
            }
            frame = self.draw_utils.draw_system_info(frame, system_info)
            
            # Progress bar (video uchun)
            if 'total_frames' in video_info:
                frame = self.draw_utils.draw_progress_bar(
                    frame, frame_number, video_info['total_frames']
                )
            
            # Legenda
            frame = self.draw_utils.draw_legend(frame)
            
            return frame
            
        except Exception as e:
            logger.error(f"❌ Frame info chizishda xatolik: {str(e)}")
            return frame
    
    def run(self):
        """Asosiy ishga tushirish funksiyasi"""
        try:
            # Tizim ma'lumotlarini loglash
            log_system_info()
            
            # Ulanishlarni tekshirish
            if not self.initialize_connections():
                logger.error("❌ Ulanishlar muvaffaqiyatsiz, to'xtatilmoqda...")
                return False
            
            # Video capture ni sozlash
            cap, video_info = self.setup_video_capture(VIDEO_PATH)
            if cap is None:
                logger.error("❌ Video ochib bo'lmadi, to'xtatilmoqda...")
                return False
            
            logger.info("🎬 Video qayta ishlash boshlandi...")
            logger.info("- 'q' tugmasini bosib to'xtating")
            logger.info("- 's' tugmasini bosib screenshot oling")
            logger.info("- 'p' tugmasini bosib pauza qiling")
            logger.info("-" * 60)
            
            # Tizim holatini Telegram ga jo'natish
            self.telegram_notifier.send_system_status("Video qayta ishlash boshlandi")
            
            frame_number = 0
            paused = False
            
            while True:
                if not paused:
                    ret, frame = cap.read()
                    if not ret:
                        logger.info("🎬 Video yakunlandi!")
                        break
                    
                    frame_number += 1
                    
                    # Frame ni qayta ishlash
                    processed_frame = self.process_frame(frame, frame_number, video_info)
                    
                    # Video writer ga yozish
                    if self.video_writer is not None:
                        self.video_writer.write(processed_frame)
                
                else:
                    # Pause holatida oxirgi frame ni ko'rsatish
                    processed_frame = frame if 'frame' in locals() else None
                
                # Frame ni ko'rsatish
                if processed_frame is not None:
                    # Frame o'lchamini kichraytirish (agar katta bo'lsa)
                    h, w = processed_frame.shape[:2]
                    if w > 1280:  # HD dan katta bo'lsa
                        scale = 1280 / w
                        new_w, new_h = int(w * scale), int(h * scale)
                        processed_frame = cv2.resize(processed_frame, (new_w, new_h))
                    
                    cv2.imshow("Smart Helmet Detection System", processed_frame)
                
                # Keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    logger.info("👋 Foydalanuvchi tomonidan to'xtatildi")
                    break
                elif key == ord('s'):
                    # Screenshot olish
                    screenshot_path = f"screenshots/screenshot_{int(time.time())}.jpg"
                    cv2.imwrite(screenshot_path, processed_frame)
                    logger.info(f"📸 Screenshot saqlandi: {screenshot_path}")
                elif key == ord('p'):
                    # Pause/Resume
                    paused = not paused
                    status = "PAUSED" if paused else "RESUMED"
                    logger.info(f"⏸️ Video {status}")
                
                # Har 1000 frame da tracker tozalash
                if frame_number % 1000 == 0:
                    self.tracker.cleanup_old_tracks()
            
            # Yakuniy statistika
            final_statistics = self.tracker.get_statistics()
            log_daily_summary(final_statistics)
            
            # Yakuniy hisobotni Telegram ga jo'natish
            self.telegram_notifier.send_daily_report(final_statistics)
            
            # Backend ga statistika jo'natish
            #self.backend_client.send_statistics(final_statistics)
            
            # Cleanup
            cap.release()
            if self.video_writer is not None:
                self.video_writer.release()
            cv2.destroyAllWindows()
            
            logger.info("✅ Video qayta ishlash muvaffaqiyatli yakunlandi")
            return True
            
        except Exception as e:
            logger.error(f"❌ Asosiy ishda xatolik: {str(e)}")
            return False
    
    def cleanup_and_exit(self):
        """Toza chiqish"""
        logger.info("🧹 Tizim tozalanmoqda...")
        
        try:
            # Video writer ni yopish
            if self.video_writer is not None:
                self.video_writer.release()
                logger.info("📹 Video writer yopildi")
            
            # OpenCV oynalarini yopish
            cv2.destroyAllWindows()
            
            # Yakuniy statistika
            final_statistics = self.tracker.get_statistics()
            if final_statistics['total_tracked'] > 0:
                log_daily_summary(final_statistics)
                
                # Telegram hisobot
                self.telegram_notifier.send_daily_report(final_statistics)
                
                # System status
                self.telegram_notifier.send_system_status("Tizim to'xtatildi")
            
            # Eski fayllarni tozalash
            self.file_manager.cleanup_old_files()
            
            # Storage info
            storage_info = self.file_manager.get_storage_info()
            logger.info(f"💾 Storage: {storage_info.get('total_size_mb', 0):.2f} MB ishlatildi")
            
        except Exception as e:
            logger.error(f"❌ Cleanup da xatolik: {str(e)}")
        
        logger.info("👋 Smart Helmet Detection System to'xtatildi")
        sys.exit(0)

def main():
    """Main funksiya"""
    try:
        # System yaratish
        system = HelmetDetectionSystem()
        
        # Ishga tushirish
        success = system.run()
        if success:
            logger.info("🎉 Dastur muvaffaqiyatli yakunlandi")
        else:
            logger.error("❌ Dasturda xatoliklar bo'ldi")
            
    except KeyboardInterrupt:
        logger.info("⌨️ Keyboard interrupt - dastur to'xtatilmoqda...")
    except Exception as e:
        logger.error(f"❌ Main da kutilmagan xatolik: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # Final cleanup
        try:
            cv2.destroyAllWindows()
        except:
            pass

if __name__ == "__main__":
    main()