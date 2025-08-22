"""
Polygon ichidagi odamlarni tekshiruvchi modul
"""

import cv2
import numpy as np
from config.config import POLYGON_POINTS, USE_POLYGON_FILTER
from utils.logger import get_logger

logger = get_logger(__name__)

class PolygonFilter:
    def __init__(self):
        """Polygon filter ni ishga tushirish"""
        self.polygon_points = np.array(POLYGON_POINTS, dtype=np.int32) if POLYGON_POINTS else None
        self.use_filter = USE_POLYGON_FILTER and self.polygon_points is not None
        
        if self.use_filter:
            logger.info(f"✅ Polygon filter faollashtirildi: {len(POLYGON_POINTS)} nuqta")
        else:
            logger.info("ℹ️ Polygon filter ishlatilmaydi")
    
    def is_person_in_polygon(self, person_box):
        """
        Person polygon ichida joylashganligini tekshirish
        
        Args:
            person_box: [x1, y1, x2, y2] format
            
        Returns:
            bool: True agar polygon ichida bo'lsa yoki filter o'chirilgan bo'lsa
        """
        if not self.use_filter:
            return True  # Filter ishlatilmasa, hamma odamlar qabul qilinadi
        
        try:
            x1, y1, x2, y2 = map(int, person_box)
            
            # Person box ning markazi
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            center_point = (center_x, center_y)
            
            # OpenCV pointPolygonTest funksiyasi
            result = cv2.pointPolygonTest(self.polygon_points, center_point, False)
            
            # result >= 0 means inside or on boundary
            return result >= 0
            
        except Exception as e:
            logger.error(f"❌ Polygon tekshirishda xatolik: {str(e)}")
            return True  # Xatolik bo'lsa, odamni qabul qilish
    
    def filter_persons(self, person_detections):
        """
        Person detectionlarni polygon bo'yicha filtrlash
        
        Args:
            person_detections: Person detection lari ro'yxati
            
        Returns:
            list: Filtrlangan person detectionlar
        """
        if not self.use_filter:
            return person_detections
        
        filtered_persons = []
        
        for person in person_detections:
            if self.is_person_in_polygon(person['box']):
                filtered_persons.append(person)
        
        if len(filtered_persons) != len(person_detections):
            logger.debug(f"🔍 Polygon filter: {len(person_detections)} -> {len(filtered_persons)}")
        
        return filtered_persons
    
    def draw_polygon(self, frame):
        """
        Frame ustiga polygon chizish
        
        Args:
            frame: Video frame
            
        Returns:
            frame: Polygon chizilgan frame
        """
        if not self.use_filter:
            return frame
        
        try:
            # Polygon chizish
            cv2.polylines(frame, [self.polygon_points], True, (255, 255, 0), 2)
            
            # Polygon ichini shaffof qilish
            overlay = frame.copy()
            cv2.fillPoly(overlay, [self.polygon_points], (255, 255, 0))
            frame = cv2.addWeighted(frame, 0.8, overlay, 0.2, 0)
            
            # Polygon nuqtalarini belgilash
            for i, point in enumerate(self.polygon_points):
                cv2.circle(frame, tuple(point), 5, (0, 255, 255), -1)
                cv2.putText(frame, str(i+1), (point[0]+10, point[1]-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
            
        except Exception as e:
            logger.error(f"❌ Polygon chizishda xatolik: {str(e)}")
        
        return frame
    
    def set_polygon_points(self, points):
        """
        Yangi polygon nuqtalarini o'rnatish
        
        Args:
            points: [(x1,y1), (x2,y2), ...] format
        """
        self.polygon_points = np.array(points, dtype=np.int32) if points else None
        self.use_filter = self.polygon_points is not None
        
        if self.use_filter:
            logger.info(f"✅ Yangi polygon o'rnatildi: {len(points)} nuqta")
        else:
            logger.info("❌ Polygon o'chirildi")
    
    def get_polygon_area(self):
        """
        Polygon yuzini hisoblash
        
        Returns:
            float: Polygon yuzi (pixel^2)
        """
        if not self.use_filter:
            return 0.0
        
        try:
            return cv2.contourArea(self.polygon_points)
        except Exception as e:
            logger.error(f"❌ Polygon yuzini hisoblashda xatolik: {str(e)}")
            return 0.0