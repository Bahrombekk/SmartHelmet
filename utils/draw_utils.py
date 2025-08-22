"""
Video ustiga chizish, text va statistikani chiqarish
"""

import cv2
import time
from utils.logger import get_logger

logger = get_logger(__name__)

class DrawUtils:
    def __init__(self):
        """Draw utilities ni ishga tushirish"""
        # Ranglar
        self.colors = {
            'helmet': (0, 255, 0),      # Yashil - shlyapa bor
            'no_helmet': (0, 0, 255),   # Qizil - shlyapa yo'q
            'unknown': (0, 255, 255),   # Sariq - aniqlanmagan
            'white': (255, 255, 255),   # Oq
            'black': (0, 0, 0),         # Qora
            'blue': (255, 0, 0),        # Ko'k
            'cyan': (255, 255, 0),      # Cyan
            'magenta': (255, 0, 255)    # Magenta
        }
        
        # Font sozlamalari
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        self.font_scale = 0.6
        self.font_thickness = 2
        self.small_font_scale = 0.4
    
    def draw_person_box(self, frame, person, show_confidence=True):
        """
        Person uchun box va label chizish
        
        Args:
            frame: Video frame
            person: Person detection ma'lumotlari
            show_confidence: Confidence ko'rsatishmi
            
        Returns:
            frame: Box chizilgan frame
        """
        try:
            x1, y1, x2, y2 = map(int, person['box'])
            track_id = person['track_id']
            status = person.get('status', 'unknown')
            score = person.get('score', 0.0)
            
            # Rang tanlash
            color = self.colors.get(status, self.colors['unknown'])
            
            # Box chizish
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
            
            # Status tekstini yaratish
            status_texts = {
                'helmet': "HELMET ON",
                'no_helmet': "NO HELMET",
                'unknown': "CHECKING..."
            }
            status_text = status_texts.get(status, status.upper())
            
            # Label yaratish
            if show_confidence:
                label = f"ID:{track_id} {status_text} ({score:.2f})"
            else:
                label = f"ID:{track_id} {status_text}"
            
            # Label o'lchamini hisoblash
            label_size = cv2.getTextSize(label, self.font, self.small_font_scale, self.font_thickness)[0]
            
            # Label uchun fon chizish
            cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), color, -1)
            
            # Label yozish
            cv2.putText(frame, label, (x1, y1 - 5), 
                       self.font, self.small_font_scale, self.colors['white'], self.font_thickness)
            
            # Yangi buzilish belgisi
            if person.get('is_new_violation', False):
                # Yangi buzilish uchun qo'shimcha belgi
                warning_text = "NEW VIOLATION!"
                warning_size = cv2.getTextSize(warning_text, self.font, self.small_font_scale, self.font_thickness)[0]
                
                cv2.rectangle(frame, (x1, y2), (x1 + warning_size[0], y2 + warning_size[1] + 10), 
                             self.colors['no_helmet'], -1)
                cv2.putText(frame, warning_text, (x1, y2 + warning_size[1] + 5), 
                           self.font, self.small_font_scale, self.colors['white'], self.font_thickness)
            
        except Exception as e:
            logger.error(f"❌ Person box chizishda xatolik: {str(e)}")
        
        return frame
    
    def draw_fps(self, frame, fps):
        """
        FPS ko'rsatish
        
        Args:
            frame: Video frame
            fps: FPS qiymati
            
        Returns:
            frame: FPS chizilgan frame
        """
        try:
            fps_text = f"FPS: {fps:.2f}"
            cv2.putText(frame, fps_text, (10, 30), 
                       self.font, 1, self.colors['white'], 2)
            
        except Exception as e:
            logger.error(f"❌ FPS chizishda xatolik: {str(e)}")
        
        return frame
    
    def draw_statistics(self, frame, statistics):
        """
        Statistikalarni chizish
        
        Args:
            frame: Video frame
            statistics: Statistika ma'lumotlari
            
        Returns:
            frame: Statistika chizilgan frame
        """
        try:
            stats_y = 70
            line_height = 25
            
            # Har xil rangda statistika
            stats_info = [
                (f"Helmet ON: {statistics.get('helmet_count', 0)}", self.colors['helmet']),
                (f"NO Helmet: {statistics.get('no_helmet_count', 0)}", self.colors['no_helmet']),
                (f"Unknown: {statistics.get('unknown_count', 0)}", self.colors['unknown']),
                (f"Violations saved: {statistics.get('total_violations_saved', 0)}", self.colors['magenta'])
            ]
            
            for i, (text, color) in enumerate(stats_info):
                y_position = stats_y + (i * line_height)
                cv2.putText(frame, text, (10, y_position), 
                           self.font, self.font_scale, color, self.font_thickness)
            
        except Exception as e:
            logger.error(f"❌ Statistika chizishda xatolik: {str(e)}")
        
        return frame
    
    def draw_system_info(self, frame, system_info):
        """
        Tizim ma'lumotlarini chizish (vaqt, kamera ID, holatlar)
        
        Args:
            frame: Video frame
            system_info: Tizim ma'lumotlari
            
        Returns:
            frame: Tizim ma'lumotlari chizilgan frame
        """
        try:
            # Frame o'lchamlari
            height, width = frame.shape[:2]
            
            # Yuqori o'ng burchakda vaqt
            current_time = time.strftime('%H:%M:%S')
            time_text = f"Time: {current_time}"
            time_size = cv2.getTextSize(time_text, self.font, self.font_scale, self.font_thickness)[0]
            
            cv2.rectangle(frame, (width - time_size[0] - 20, 5), 
                         (width - 5, time_size[1] + 15), self.colors['black'], -1)
            cv2.putText(frame, time_text, (width - time_size[0] - 15, time_size[1] + 10), 
                       self.font, self.font_scale, self.colors['white'], self.font_thickness)
            
            # Kamera ID
            camera_id = system_info.get('camera_id', 'CAM_001')
            camera_text = f"Camera: {camera_id}"
            camera_size = cv2.getTextSize(camera_text, self.font, self.font_scale, self.font_thickness)[0]
            
            cv2.rectangle(frame, (width - camera_size[0] - 20, 35), 
                         (width - 5, 35 + camera_size[1] + 10), self.colors['black'], -1)
            cv2.putText(frame, camera_text, (width - camera_size[0] - 15, 35 + camera_size[1] + 5), 
                       self.font, self.font_scale, self.colors['cyan'], self.font_thickness)
            
            # Tizim holati
            status = system_info.get('status', 'ACTIVE')
            status_text = f"Status: {status}"
            status_color = self.colors['helmet'] if status == 'ACTIVE' else self.colors['no_helmet']
            status_size = cv2.getTextSize(status_text, self.font, self.font_scale, self.font_thickness)[0]
            
            cv2.rectangle(frame, (width - status_size[0] - 20, 65), 
                         (width - 5, 65 + status_size[1] + 10), self.colors['black'], -1)
            cv2.putText(frame, status_text, (width - status_size[0] - 15, 65 + status_size[1] + 5), 
                       self.font, self.font_scale, status_color, self.font_thickness)
            
        except Exception as e:
            logger.error(f"❌ Tizim ma'lumotlarini chizishda xatolik: {str(e)}")
        
        return frame
    
    def draw_violation_alert(self, frame, track_id, position=None):
        """
        Buzilish haqida katta ogohlantirish chizish
        
        Args:
            frame: Video frame
            track_id: Track ID
            position: Alert pozitsiyasi (x, y) yoki None (markazda)
            
        Returns:
            frame: Alert chizilgan frame
        """
        try:
            height, width = frame.shape[:2]
            
            # Alert matn
            alert_text = "SAFETY VIOLATION DETECTED!"
            id_text = f"Person ID: {track_id}"
            
            # Matn o'lchamlari
            alert_size = cv2.getTextSize(alert_text, self.font, 1.2, 3)[0]
            id_size = cv2.getTextSize(id_text, self.font, 0.8, 2)[0]
            
            # Pozitsiya aniqlash
            if position is None:
                # Markazda ko'rsatish
                alert_x = (width - alert_size[0]) // 2
                alert_y = height // 2 - 50
                id_x = (width - id_size[0]) // 2
                id_y = alert_y + 40
            else:
                alert_x, alert_y = position
                id_x = alert_x
                id_y = alert_y + 40
            
            # Fon chizish (qizil, shaffof)
            overlay = frame.copy()
            cv2.rectangle(overlay, (alert_x - 20, alert_y - 30), 
                         (alert_x + alert_size[0] + 20, id_y + 20), self.colors['no_helmet'], -1)
            frame = cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)
            
            # Matnlarni yozish
            cv2.putText(frame, alert_text, (alert_x, alert_y), 
                       self.font, 1.2, self.colors['white'], 3)
            cv2.putText(frame, id_text, (id_x, id_y), 
                       self.font, 0.8, self.colors['white'], 2)
            
        except Exception as e:
            logger.error(f"❌ Violation alert chizishda xatolik: {str(e)}")
        
        return frame
    
    def draw_progress_bar(self, frame, current_frame, total_frames):
        """
        Video progress bar chizish
        
        Args:
            frame: Video frame
            current_frame: Joriy frame raqami
            total_frames: Jami framlar soni
            
        Returns:
            frame: Progress bar chizilgan frame
        """
        try:
            height, width = frame.shape[:2]
            
            # Progress bar parametrlari
            bar_width = width - 40
            bar_height = 10
            bar_x = 20
            bar_y = height - 30
            
            # Progress hisoblash
            progress = current_frame / total_frames if total_frames > 0 else 0
            progress_width = int(bar_width * progress)
            
            # Progress bar foni
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), 
                         self.colors['white'], 1)
            
            # Progress bar to'ldirish
            if progress_width > 0:
                cv2.rectangle(frame, (bar_x, bar_y), (bar_x + progress_width, bar_y + bar_height), 
                             self.colors['blue'], -1)
            
            # Progress text
            progress_text = f"{current_frame}/{total_frames} ({progress*100:.1f}%)"
            text_size = cv2.getTextSize(progress_text, self.font, self.small_font_scale, 1)[0]
            text_x = bar_x + bar_width - text_size[0]
            text_y = bar_y - 5
            
            cv2.putText(frame, progress_text, (text_x, text_y), 
                       self.font, self.small_font_scale, self.colors['white'], 1)
            
        except Exception as e:
            logger.error(f"❌ Progress bar chizishda xatolik: {str(e)}")
        
        return frame
    
    def draw_legend(self, frame):
        """
        Rang legendasini chizish
        
        Args:
            frame: Video frame
            
        Returns:
            frame: Legenda chizilgan frame
        """
        try:
            height, width = frame.shape[:2]
            
            # Legenda ma'lumotlari
            legend_items = [
                ("Helmet ON", self.colors['helmet']),
                ("NO Helmet", self.colors['no_helmet']),
                ("Checking...", self.colors['unknown'])
            ]
            
            # Legenda pozitsiyasi (chap pastki burchak)
            legend_x = 20
            legend_y = height - 120
            item_height = 25
            
            # Legenda foni
            legend_width = 150
            legend_height = len(legend_items) * item_height + 20
            overlay = frame.copy()
            cv2.rectangle(overlay, (legend_x - 10, legend_y - 10), 
                         (legend_x + legend_width, legend_y + legend_height), 
                         self.colors['black'], -1)
            frame = cv2.addWeighted(frame, 0.8, overlay, 0.2, 0)
            
            # Legenda elementlari
            for i, (text, color) in enumerate(legend_items):
                y_pos = legend_y + (i * item_height)
                
                # Rangli kvadrat
                cv2.rectangle(frame, (legend_x, y_pos), (legend_x + 15, y_pos + 15), color, -1)
                
                # Matn
                cv2.putText(frame, text, (legend_x + 25, y_pos + 12), 
                           self.font, self.small_font_scale, self.colors['white'], 1)
            
        except Exception as e:
            logger.error(f"❌ Legenda chizishda xatolik: {str(e)}")
        
        return frame
    
    def create_summary_frame(self, statistics, video_info):
        """
        Xulosa frame yaratish
        
        Args:
            statistics: Statistika ma'lumotlari
            video_info: Video ma'lumotlari
            
        Returns:
            frame: Xulosa frame
        """
        try:
            # Bo'sh frame yaratish
            import numpy as np
            frame = np.zeros((600, 800, 3), dtype=np.uint8)
            
            # Sarlavha
            title = "HELMET DETECTION SUMMARY"
            title_size = cv2.getTextSize(title, self.font, 1.5, 3)[0]
            title_x = (800 - title_size[0]) // 2
            cv2.putText(frame, title, (title_x, 50), 
                       self.font, 1.5, self.colors['white'], 3)
            
            # Statistikalar
            y_pos = 120
            stats_items = [
                f"Total Tracked Persons: {statistics.get('total_tracked', 0)}",
                f"Helmet ON: {statistics.get('helmet_count', 0)}",
                f"NO Helmet: {statistics.get('no_helmet_count', 0)}",
                f"Unknown: {statistics.get('unknown_count', 0)}",
                f"Violations Detected: {statistics.get('total_violations_saved', 0)}"
            ]
            
            for item in stats_items:
                cv2.putText(frame, item, (50, y_pos), 
                           self.font, 0.8, self.colors['cyan'], 2)
                y_pos += 40
            
            # Video ma'lumotlari
            y_pos += 40
            cv2.putText(frame, "VIDEO INFO:", (50, y_pos), 
                       self.font, 1, self.colors['white'], 2)
            y_pos += 40
            
            video_items = [
                f"Duration: {video_info.get('duration', 'N/A')} seconds",
                f"Total Frames: {video_info.get('total_frames', 'N/A')}",
                f"FPS: {video_info.get('fps', 'N/A')}",
                f"Resolution: {video_info.get('resolution', 'N/A')}"
            ]
            
            for item in video_items:
                cv2.putText(frame, item, (70, y_pos), 
                           self.font, 0.7, self.colors['white'], 1)
                y_pos += 30
            
            # Vaqt
            current_time = time.strftime('%Y-%m-%d %H:%M:%S')
            time_text = f"Generated: {current_time}"
            cv2.putText(frame, time_text, (50, 550), 
                       self.font, 0.6, self.colors['white'], 1)
            
            return frame
            
        except Exception as e:
            logger.error(f"❌ Summary frame yaratishda xatolik: {str(e)}")
            return None