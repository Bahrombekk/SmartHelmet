"""
Tracking va helmet/no_helmet statuslarini boshqarish
"""

import time
from utils.logger import get_logger

logger = get_logger(__name__)

class HelmetTracker:
    def __init__(self):
        """Tracker ni ishga tushirish"""
        self.person_helmet_status = {}  # {track_id: 'helmet', 'no_helmet', 'unknown'}
        self.saved_violations = set()   # Saqlangan buzilish track ID lari
        self.track_timestamps = {}      # {track_id: first_detection_time}
        
    def update_helmet_status(self, detection_results, detector):
        """
        Detection natijalari asosida helmet statuslarini yangilash
        
        Args:
            detection_results: Detector dan kelgan natijalar
            detector: HelmetDetector instance
            
        Returns:
            dict: Yangilangan status ma'lumotlari
        """
        person_detections = detection_results['person_detections']
        head_detections = detection_results['head_detections']
        no_head_detections = detection_results['no_head_detections']
        
        updated_persons = []
        
        # Har bir person uchun holat tekshirish
        for person in person_detections:
            track_id = person['track_id']
            
            # Track ID ni vaqt bilan saqlash
            if track_id not in self.track_timestamps:
                self.track_timestamps[track_id] = time.time()
            
            # Agar bu track_id uchun aniq holat aniqlangan bo'lsa, uni ishlatish
            if track_id in self.person_helmet_status and self.person_helmet_status[track_id] != 'unknown':
                status = self.person_helmet_status[track_id]
            else:
                # Har safar qayta tekshirish (aniqlanguncha)
                status = self._check_helmet_status(person, head_detections, no_head_detections, detector)
                
                # Faqat aniq holat aniqlanganda saqlash
                if status != 'unknown':
                    self.person_helmet_status[track_id] = status
                    logger.info(f"ID {track_id}: {status.upper()} aniqlandi!")
            
            # Person ma'lumotlarini yangilash
            person['status'] = status
            person['is_new_violation'] = (status == 'no_helmet' and track_id not in self.saved_violations)
            
            updated_persons.append(person)
        
        return updated_persons
    
    def _check_helmet_status(self, person, head_detections, no_head_detections, detector):
        """
        Bitta person uchun helmet statusini tekshirish
        
        Args:
            person: Person detection ma'lumotlari
            head_detections: Head detectionlari
            no_head_detections: No head detectionlari
            detector: HelmetDetector instance
            
        Returns:
            str: 'helmet', 'no_helmet', 'unknown'
        """
        person_box = person['box']
        
        # Head detectionlarni tekshirish
        for head in head_detections:
            if detector.is_inside_box(head['box'], person_box):
                return 'helmet'
        
        # No head detectionlarni tekshirish
        for no_head in no_head_detections:
            if detector.is_inside_box(no_head['box'], person_box):
                return 'no_helmet'
        
        return 'unknown'
    
    def mark_violation_saved(self, track_id):
        """
        Buzilish saqlanganligi haqida belgilash
        
        Args:
            track_id: Track ID
        """
        self.saved_violations.add(track_id)
        logger.info(f"📁 Buzilish belgilandi - ID: {track_id}")
    
    def get_statistics(self):
        """
        Joriy statistikalarni olish
        
        Returns:
            dict: Statistika ma'lumotlari
        """
        helmet_count = sum(1 for status in self.person_helmet_status.values() if status == 'helmet')
        no_helmet_count = sum(1 for status in self.person_helmet_status.values() if status == 'no_helmet')
        unknown_count = sum(1 for status in self.person_helmet_status.values() if status == 'unknown')
        
        return {
            'helmet_count': helmet_count,
            'no_helmet_count': no_helmet_count,
            'unknown_count': unknown_count,
            'total_violations_saved': len(self.saved_violations),
            'total_tracked': len(self.person_helmet_status)
        }
    
    def cleanup_old_tracks(self, max_age_seconds=300):
        """
        Eski track larni tozalash (5 daqiqadan eski)
        
        Args:
            max_age_seconds: Maksimal yosh (sekund)
        """
        current_time = time.time()
        old_tracks = []
        
        for track_id, timestamp in self.track_timestamps.items():
            if current_time - timestamp > max_age_seconds:
                old_tracks.append(track_id)
        
        for track_id in old_tracks:
            if track_id in self.person_helmet_status:
                del self.person_helmet_status[track_id]
            if track_id in self.track_timestamps:
                del self.track_timestamps[track_id]
            # saved_violations dan o'chirmaslik - tarixiy ma'lumot
        
        if old_tracks:
            logger.info(f"🧹 Eski tracklar tozalandi: {len(old_tracks)} ta")