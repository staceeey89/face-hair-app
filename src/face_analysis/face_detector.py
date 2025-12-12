"""
Модуль обнаружения и анализа лица с использованием MediaPipe Face Mesh.
Обеспечивает поиск 468 ключевых точек лица.
"""

import os
import sys
import cv2
import numpy as np
import mediapipe as mp
from pathlib import Path
from typing import List, Tuple

# Настройки путей
current_file_path = Path(__file__).resolve()
PROJECT_ROOT = current_file_path.parent.parent.parent
sys.path.append(str(PROJECT_ROOT))

class FaceDetector:
    def __init__(self, static_mode=True, max_faces=1):
        """
        Инициализация MediaPipe Face Mesh.
        Args:
            static_mode: True для фото (точнее), False для видео (быстрее).
        """
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=static_mode,
            max_num_faces=max_faces,
            refine_landmarks=True, # Добавляет точки для глаз и губ (точнее)
            min_detection_confidence=0.5
        )

    def detect_and_analyze(self, image_path: str) -> Tuple[np.ndarray, list, List[np.ndarray]]:
        """
        Основной метод. Загружает фото и находит сетку лица.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Файл не найден: {image_path}")

        # Загрузка изображения через OpenCV
        image = cv2.imread(image_path)
        if image is None:
            return None, [], []

        # MediaPipe требует RGB, а OpenCV использует BGR
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Запуск нейросети
        results = self.face_mesh.process(image_rgb)

        landmarks_list = []
        faces_rects = [] # MediaPipe не возвращает прямоугольники (rects), но мы можем их сымитировать

        if results.multi_face_landmarks:
            height, width, _ = image.shape

            for facial_landmarks in results.multi_face_landmarks:
                # Конвертируем нормализованные координаты (0.0-1.0) в пиксели
                landmarks = np.array([
                    [int(point.x * width), int(point.y * height)]
                    for point in facial_landmarks.landmark
                ])

                landmarks_list.append(landmarks)

                # Создаем псевдо-квадрат вокруг лица (нужен для совместимости с кодом отрисовки)
                x_min = np.min(landmarks[:, 0])
                x_max = np.max(landmarks[:, 0])
                y_min = np.min(landmarks[:, 1])
                y_max = np.max(landmarks[:, 1])

                # Имитируем объект с методами left(), top()... как у dlib
                class Rect:
                    def __init__(self, l, t, r, b):
                        self.l, self.t, self.r, self.b = l, t, r, b
                    def left(self): return self.l
                    def top(self): return self.t
                    def right(self): return self.r
                    def bottom(self): return self.b
                    def width(self): return self.r - self.l
                    def height(self): return self.b - self.t

                faces_rects.append(Rect(x_min, y_min, x_max, y_max))

        return image, faces_rects, landmarks_list

    def draw_landmarks(self, image: np.ndarray, faces, landmarks_list) -> np.ndarray:
        """Рисует сетку на лице."""
        result = image.copy()
        for landmarks in landmarks_list:
            # Рисуем точки (можно уменьшить шаг, чтобы не закрашивать все лицо)
            for idx, (x, y) in enumerate(landmarks):
                # Рисуем только ключевые точки контура, чтобы не делать кашу
                if idx % 1 == 0:
                    cv2.circle(result, (x, y), 2, (0, 255, 0), -1)
        return result