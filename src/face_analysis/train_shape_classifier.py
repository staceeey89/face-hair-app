import os
import sys
import cv2
import numpy as np
import pandas as pd
from pathlib import Path
from tqdm import tqdm

current_file_path = Path(__file__).resolve()
PROJECT_ROOT = current_file_path.parent.parent.parent
sys.path.append(str(PROJECT_ROOT))

from src.face_analysis.face_detector import FaceDetector
from src.face_analysis.face_shape_detector import FaceShapeDetector

DATASET_CSV = PROJECT_ROOT / "data" / "face_shapes" / "labels.csv"
IMAGES_DIR = PROJECT_ROOT / "data" / "face_shapes" / "images"


def train_model():
    print("--- Обучение: MediaPipe + Аугментация + Инженерные признаки ---")

    if not DATASET_CSV.exists():
        print(f"Ошибка: нет файла {DATASET_CSV}")
        return

    df = pd.read_csv(DATASET_CSV)
    df['shape'] = df['shape'].replace({'Long': 'Oblong', 'long': 'Oblong'})
    df['shape'] = df['shape'].apply(lambda x: x.capitalize())

    # Инициализируем детекторы
    try:
        # Важно: face_detector нам нужен только для загрузки,
        # но для аугментации мы будем использовать его внутренний face_mesh вручную
        detector = FaceDetector(max_faces=1)
        shape_detector = FaceShapeDetector()
    except Exception as e:
        print(e)
        return

    X = []
    y = []

    print(f"Загрузка {len(df)} изображений (+ создание зеркальных копий)...")

    count_ok = 0

    for index, row in tqdm(df.iterrows(), total=df.shape[0]):
        filename = row['filename']
        label = row['shape']
        image_path = IMAGES_DIR / filename

        if not image_path.exists():
            continue

        # 1. Загружаем изображение через OpenCV
        image = cv2.imread(str(image_path))
        if image is None: continue

        # --- ФУНКЦИЯ ДЛЯ ОБРАБОТКИ ОДНОГО КАДРА ---
        def process_frame(img_bgr):
            # Конвертируем в RGB для MediaPipe
            img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            results = detector.face_mesh.process(img_rgb)

            if results.multi_face_landmarks:
                # Берем первое лицо
                face_landmarks = results.multi_face_landmarks[0]
                h, w, _ = img_bgr.shape

                # Конвертируем в numpy array [468, 2]
                landmarks_np = np.array([
                    [p.x * w, p.y * h] for p in face_landmarks.landmark
                ])

                # Извлекаем признаки
                features = shape_detector._extract_features(landmarks_np)
                return features
            return None

        # ------------------------------------------

        try:
            # 1. Оригинал
            feats_orig = process_frame(image)
            if feats_orig is not None:
                X.append(feats_orig)
                y.append(label)
                count_ok += 1

            # 2. Аугментация (Flip Horizontal)
            image_flipped = cv2.flip(image, 1)
            feats_flip = process_frame(image_flipped)
            if feats_flip is not None:
                X.append(feats_flip)
                y.append(label)

        except Exception as e:
            pass

    X = np.array(X)
    y = np.array(y)

    print(f"\nВсего собрано примеров: {len(X)} (из {len(df)} оригиналов)")

    if len(X) > 0:
        shape_detector.train(X, y)
    else:
        print("Данные не собраны.")


if __name__ == "__main__":
    train_model()