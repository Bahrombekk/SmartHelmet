"""
YOLO modelni yuklab, aniqlash funksiyasi
"""

from ultralytics import YOLO
import numpy as np
from config.config import MODEL_PATH, CONFIDENCE_THRESHOLD, TRACKER_TYPE, CLASS_IDS
from utils.logger import get_logger

logger = get_logger(__name__)

class HelmetDetector:
    def __init__(self):
        """YOLO modelni yuklash"""
        try:
            self.model = YOLO(MODEL_PATH)
            logger.info(f"✅ YOLO model yuklandi: {MODEL_PATH}")
        except Exception as e:
            logger.error(f"❌ Model yuklashda xatolik: {str(e)}")
            raise
    
    def detect_objects(self, frame):
        """
        Frame da objectlarni aniqlash
        
        Args:
            frame: Input video frame
            
        Returns:
            dict: Detection natijalari
        """
        if frame is None:
            raise ValueError("Kadr topilmadi yoki o'qib bo'lmadi.")
        
        try:
            # YOLO tracking bilan detection
            results = self.model.track(
                frame, 
                conf=CONFIDENCE_THRESHOLD, 
                classes=[CLASS_IDS['PERSON'], CLASS_IDS['HEAD'], CLASS_IDS['NO_HEAD']], 
                tracker=TRACKER_TYPE, 
                persist=True
            )
            
            detection_results = {
                'person_detections': [],
                'head_detections': [],
                'no_head_detections': []
            }
            
            for result in results:
                boxes = result.boxes.xyxy.cpu().numpy() 
                scores = result.boxes.conf.cpu().numpy()  
                class_ids = result.boxes.cls.cpu().numpy()  
                track_ids = result.boxes.id.cpu().numpy() if result.boxes.id is not None else None  
                
                # Detection larni kategoriya bo'yicha ajratish
                for i, (box, score, class_id) in enumerate(zip(boxes, scores, class_ids)):
                    track_id = int(track_ids[i]) if track_ids is not None else -1
                    
                    detection_item = {
                        'box': box,
                        'score': score,
                        'track_id': track_id,
                        'index': i
                    }
                    
                    if class_id == CLASS_IDS['PERSON']:
                        detection_results['person_detections'].append(detection_item)
                    elif class_id == CLASS_IDS['HEAD']:
                        detection_results['head_detections'].append(detection_item)
                    elif class_id == CLASS_IDS['NO_HEAD']:
                        detection_results['no_head_detections'].append(detection_item)
            
            return detection_results
            
        except Exception as e:
            logger.error(f"❌ Detection da xatolik: {str(e)}")
            return {
                'person_detections': [],
                'head_detections': [],
                'no_head_detections': []
            }
    
    def is_inside_box(self, inner_box, outer_box):
        """
        Ichki box tashqi box ichida joylashganligini tekshirish
        
        Args:
            inner_box: [x1, y1, x2, y2]
            outer_box: [x1, y1, x2, y2]
            
        Returns:
            bool: True agar ichida bo'lsa
        """
        ix1, iy1, ix2, iy2 = inner_box
        ox1, oy1, ox2, oy2 = outer_box
        
        return (ix1 >= ox1 and iy1 >= oy1 and ix2 <= ox2 and iy2 <= oy2)