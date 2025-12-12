import os
import sys
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from typing import Optional

# Импорт моделей
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.ensemble import StackingClassifier, RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline

current_file_path = Path(__file__).resolve()
PROJECT_ROOT = current_file_path.parent.parent.parent
sys.path.append(str(PROJECT_ROOT))

DEFAULT_CLASSIFIER_PATH = PROJECT_ROOT / "data" / "models" / "face_shape_classifier.pkl"


class FaceShapeDetector:
    def __init__(self, classifier_path: Optional[str] = None):
        self.classifier_path = Path(classifier_path) if classifier_path else DEFAULT_CLASSIFIER_PATH
        self.model = None
        self.is_trained = False

        if self.classifier_path.exists():
            try:
                self.model = joblib.load(self.classifier_path)
                self.is_trained = True
                print(f"Модель загружена: {self.classifier_path}")
            except Exception as e:
                print(f"Ошибка загрузки модели: {e}")

    def _dist(self, p1, p2):
        return np.linalg.norm(p1 - p2)

    def _extract_features(self, landmarks: np.ndarray) -> np.ndarray:
        """
        Извлечение признаков: Радиальная сигнатура + Пропорции.
        """
        if landmarks.shape[0] < 468:
            raise ValueError("Нужны точки MediaPipe")

        # --- КЛЮЧЕВЫЕ ТОЧКИ ---
        NOSE_TIP = 1
        CHIN = 152
        FOREHEAD = 10
        LEFT_CHEEK = 234
        RIGHT_CHEEK = 454
        LEFT_JAW = 58
        RIGHT_JAW = 288

        # --- НОРМАЛИЗАЦИЯ ---
        # 1. Центрируем по носу
        center = landmarks[NOSE_TIP]
        centered = landmarks - center

        # 2. Вычисляем ширину лица (скулы) для масштаба
        face_width = self._dist(centered[LEFT_CHEEK], centered[RIGHT_CHEEK])
        if face_width == 0: face_width = 1

        # 3. Нормализуем (теперь лицо всегда шириной ~1.0)
        norm_lm = centered / face_width

        features = []

        # --- ГРУППА 1: ПРОПОРЦИИ (Золотые стандарты) ---
        # Высота / Ширина
        face_height = self._dist(norm_lm[FOREHEAD], norm_lm[CHIN])
        features.append(face_height)

        # Ширина челюсти / Ширина скул
        jaw_width = self._dist(norm_lm[LEFT_JAW], norm_lm[RIGHT_JAW])
        features.append(jaw_width)

        # Отношение высоты к ширине челюсти (важно для Rectangular vs Square)
        features.append(face_height / jaw_width if jaw_width > 0 else 0)

        # --- ГРУППА 2: РАДИАЛЬНАЯ СИГНАТУРА (ГЛАВНОЕ) ---
        # Мы берем точки по всему контуру лица MediaPipe.
        # Это создает "цифровой отпечаток" формы.

        # Индексы контура лица (Face Oval) в MediaPipe
        # Идут от верха лба, по щеке, к подбородку и вверх
        contour_indices = [
            10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152,
            148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109
        ]

        # Для каждой точки контура считаем расстояние до центра (носа)
        # Это показывает, насколько "выпуклое" лицо в этой точке
        for idx in contour_indices:
            # Расстояние от носа (0,0 после центрирования) до точки
            dist = np.linalg.norm(norm_lm[idx])
            features.append(dist)

            # Добавляем Y-координату, чтобы понимать высоту точки
            features.append(norm_lm[idx][1])

        # --- ГРУППА 3: ПОЛИГОНЫ (ПЛОЩАДИ) ---
        # Считаем площадь "маски" лица
        # Используем shoelace formula для площади полигона по контуру
        contour_points = norm_lm[contour_indices]
        x = contour_points[:, 0]
        y = contour_points[:, 1]
        area = 0.5 * np.abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
        features.append(area)

        # Отношение площади к (Высота * Ширина)
        # У Square оно близко к 1 (заполняет квадрат)
        # У Heart оно меньше (пустые углы)
        bounding_box_area = face_height * 1.0  # ширина = 1
        features.append(area / bounding_box_area)

        return np.array(features)

    def train(self, X: np.ndarray, y: np.ndarray) -> dict:
        print(f"Старт обучения STACKING (Radial Features) на {len(X)} примерах...")

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # --- АНСАМБЛЬ МОДЕЛЕЙ ---
        estimators = [
            # SVM: Отлично работает с геометрией (радиальными лучами)
            ('svm', SVC(kernel='rbf', C=10, probability=True, random_state=42)),
            # RF: Хорошо находит простые правила (пороги ширины)
            ('rf', RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)),
            # GB: Дожимает сложные случаи
            ('gb', GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, random_state=42))
        ]

        # Stacking объединяет их предсказания
        stacking_clf = StackingClassifier(
            estimators=estimators,
            final_estimator=LogisticRegression(),
            cv=5,
            n_jobs=-1
        )

        # Пайплайн
        model = Pipeline([
            ('scaler', StandardScaler()),  # Критически важно для SVM
            ('select', SelectKBest(f_classif, k='all')),  # Используем все признаки, они все важны
            ('classifier', stacking_clf)
        ])

        print("Обучение модели...")
        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)
        acc = accuracy_score(y_test, y_pred)

        print(f"\nТОЧНОСТЬ: {acc:.3f}")
        print(classification_report(y_test, y_pred))
        print(confusion_matrix(y_test, y_pred))

        self.model = model
        self.classifier_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, self.classifier_path)

        self.is_trained = True
        return {'accuracy': acc}

    def predict_face_shape(self, landmarks: np.ndarray) -> str:
        if not self.is_trained or self.model is None:
            raise ValueError("Модель не обучена!")
        features = self._extract_features(landmarks).reshape(1, -1)
        return self.model.predict(features)[0]

    def predict_proba(self, landmarks: np.ndarray) -> dict:
        if not self.is_trained or self.model is None:
            raise ValueError("Модель не обучена!")
        features = self._extract_features(landmarks).reshape(1, -1)
        classes = self.model.classes_
        probs = self.model.predict_proba(features)[0]
        return {cls: round(prob * 100, 2) for cls, prob in zip(classes, probs)}