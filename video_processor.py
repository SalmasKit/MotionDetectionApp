import cv2
import numpy as np
import time
from typing import Dict, Tuple, Optional, Callable

class VideoProcessor:
    """Classe pour gérer la détection de mouvement dans les vidéos"""
    
    def __init__(self, method: str, params: Dict, target_size: Tuple[int, int] = (640, 360)):
        self.method = method
        self.params = params
        self.target_size = target_size  # (width, height)
        self.bg_subtractor = self._create_subtractor()
        self.prev_frame = None
        self.frame_count = 0
        self.total_objects = 0
        self.start_time = time.time()
        
    def _create_subtractor(self):
        """Crée le background subtractor selon la méthode choisie"""
        if "MOG2" in self.method:
            return cv2.createBackgroundSubtractorMOG2(
                history=self.params.get('history', 500),
                varThreshold=self.params.get('var_threshold', 16),
                detectShadows=self.params.get('detect_shadows', True)
            )
        elif "KNN" in self.method:
            return cv2.createBackgroundSubtractorKNN(
                history=self.params.get('history', 500),
                dist2Threshold=self.params.get('dist2_threshold', 400),
                detectShadows=self.params.get('detect_shadows', True)
            )
        return None
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, Dict]:
        """
        Traite une frame et retourne les résultats
        
        Returns:
            Tuple: (original, mask, result, extracted, stats)
        """
        self.frame_count += 1
        
        # Redimensionner la frame à la taille cible
        frame = cv2.resize(frame, self.target_size, interpolation=cv2.INTER_AREA)
        
        # Obtenir le masque de premier plan
        fg_mask = self._get_foreground_mask(frame)
        
        # Post-traitement
        fg_mask = self._apply_postprocessing(fg_mask)
        
        # Extraction de l'objet (isoler les objets en mouvement)
        extracted = self._extract_objects(frame, fg_mask)
        
        # Détection d'objets
        result, objects_detected = self._detect_objects(frame, fg_mask)
        
        self.total_objects += objects_detected
        
        # Statistiques
        stats = self._compute_stats(objects_detected)
        
        return frame, fg_mask, result, extracted, stats
    
    def _get_foreground_mask(self, frame: np.ndarray) -> np.ndarray:
        """Extrait le masque de premier plan"""
        if self.method == "Frame Differencing":
            if self.prev_frame is not None:
                diff = cv2.absdiff(self.prev_frame, frame)
                gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
                gray = cv2.GaussianBlur(gray, (5, 5), 0)
                _, fg_mask = cv2.threshold(gray, 25, 255, cv2.THRESH_BINARY)
            else:
                fg_mask = np.zeros(frame.shape[:2], dtype=np.uint8)
            self.prev_frame = frame.copy()
        else:
            fg_mask = self.bg_subtractor.apply(frame, learningRate=-1)
        
        return fg_mask
    
    def _apply_postprocessing(self, mask: np.ndarray) -> np.ndarray:
        """Applique les opérations morphologiques"""
        if not self.params.get('apply_morphology', True):
            # Seuillage direct si pas de morphologie
            _, mask = cv2.threshold(mask, self.params.get('threshold_value', 127), 255, cv2.THRESH_BINARY)
            return mask
        
        kernel_size = self.params.get('kernel_size', 5)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
        
        # Opening pour supprimer le bruit
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
        # Closing pour combler les trous
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Seuillage
        _, mask = cv2.threshold(mask, self.params.get('threshold_value', 127), 255, cv2.THRESH_BINARY)
        
        return mask
    
    def _extract_objects(self, frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Extrait les objets en mouvement (isolés sur fond noir)"""
        # Créer un masque 3 canaux
        mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        
        # Appliquer le masque pour extraire uniquement les objets en mouvement
        extracted = cv2.bitwise_and(frame, mask_3ch)
        
        return extracted
    
    def _detect_objects(self, frame: np.ndarray, mask: np.ndarray) -> Tuple[np.ndarray, int]:
        """Détecte et dessine les objets"""
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        result = frame.copy()
        objects_detected = 0
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h if h > 0 else 0
                
                # Filtrer les formes trop allongées
                if 0.2 < aspect_ratio < 5:
                    objects_detected += 1
                    color, thickness, label = self._get_object_style(area)
                    
                    cv2.rectangle(result, (x, y), (x+w, y+h), color, thickness)
                    cv2.putText(result, label, (x, y-10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Ajouter infos sur l'image
        cv2.putText(result, f"Objets: {objects_detected}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(result, f"Frame: {self.frame_count}", (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return result, objects_detected
    
    def _get_object_style(self, area: float) -> Tuple:
        """Retourne le style selon la taille de l'objet"""
        if area > 5000:
            return (0, 0, 255), 3, "GRAND"
        elif area > 2000:
            return (0, 165, 255), 2, "MOYEN"
        else:
            return (0, 255, 0), 2, "PETIT"
    
    def _compute_stats(self, objects_detected: int) -> Dict:
        """Calcule les statistiques actuelles"""
        elapsed = time.time() - self.start_time
        fps = self.frame_count / elapsed if elapsed > 0 else 0
        avg_objects = self.total_objects / self.frame_count if self.frame_count > 0 else 0
        
        return {
            'frame_count': self.frame_count,
            'objects_detected': objects_detected,
            'total_objects': self.total_objects,
            'fps': fps,
            'avg_objects': avg_objects,
            'elapsed': elapsed
        }
    
    def get_final_stats(self) -> Dict:
        """Retourne les statistiques finales"""
        return self._compute_stats(0)


class WebcamProcessor(VideoProcessor):
    """Classe spécialisée pour le traitement webcam"""
    
    def __init__(self, method: str, params: Dict, target_size: Tuple[int, int] = (640, 360)):
        super().__init__(method, params, target_size)
        self.cap = None
        self.last_update = time.time()
        
    def initialize_camera(self) -> bool:
        """Initialise la webcam"""
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        
        if not self.cap.isOpened():
            return False
        
        # Configuration - la taille sera redimensionnée dans process_frame
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        # Initialiser avec quelques frames
        for _ in range(5):
            self.cap.read()
        
        return True
    
    def read_frame(self) -> Optional[np.ndarray]:
        """Lit une frame de la webcam"""
        if self.cap is None or not self.cap.isOpened():
            return None
        
        ret, frame = self.cap.read()
        return frame if ret else None
    
    def should_update_display(self) -> bool:
        """Détermine si l'affichage doit être mis à jour (optimisation)"""
        current_time = time.time()
        if current_time - self.last_update > 0.05:
            self.last_update = current_time
            return True
        return False
    
    def release(self):
        """Libère la webcam"""
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()


class FileVideoProcessor(VideoProcessor):
    """Classe spécialisée pour le traitement de fichiers vidéo"""
    
    def __init__(self, video_path: str, method: str, params: Dict, target_size: Tuple[int, int] = (640, 360)):
        super().__init__(method, params, target_size)
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps_video = int(self.cap.get(cv2.CAP_PROP_FPS))
    
    def read_frame(self) -> Optional[np.ndarray]:
        """Lit une frame de la vidéo"""
        ret, frame = self.cap.read()
        return frame if ret else None
    
    def get_progress(self) -> float:
        """Retourne le pourcentage de progression"""
        return (self.frame_count / self.total_frames * 100) if self.total_frames > 0 else 0
    
    def get_frame_delay(self) -> float:
        """Retourne le délai entre frames pour la lecture"""
        return 1/self.fps_video if self.fps_video > 0 else 0.03
    
    def release(self):
        """Libère la vidéo"""
        self.cap.release()
        cv2.destroyAllWindows()