"""
Настройки системы рекомендации причесок.
Содержит пути к моделям, базе данных и директориям проекта.
"""

import os
from pathlib import Path

# Базовый путь проекта
PROJECT_ROOT = Path(__file__).parent.parent

# Пути к моделям компьютерного зрения
# LANDMARK_MODEL_PATH = PROJECT_ROOT / "data" / "models" / "shape_predictor_68_face_landmarks.dat"
FACE_SHAPE_CLASSIFIER_PATH = PROJECT_ROOT / "data" / "models" / "face_shape_classifier.pkl"

# Пути к базе данных
HAIRSTYLES_DB_PATH = PROJECT_ROOT / "data" / "database" / "hairstyles.db"

# Пути к директориям изображений
USER_UPLOADS_DIR = PROJECT_ROOT / "data" / "images" / "user_uploads"
HAIRSTYLE_CATALOG_DIR = PROJECT_ROOT / "data" / "images" / "hairstyle_catalog"

# Настройки обработки изображений
SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png']
MAX_IMAGE_SIZE = (1024, 1024)  # Максимальный размер изображения
MIN_FACE_SIZE = 50  # Минимальный размер лица в пикселях

# Настройки классификации формы лица
FACE_SHAPE_TYPES = ['oval', 'round', 'square', 'heart', 'diamond', 'oblong']

# Настройки базы данных
DB_TABLES = {
    'hairstyles': 'hairstyles',
    'face_shapes': 'face_shapes',
    'recommendations': 'recommendations'
}

# Настройки веб-интерфейса
FLASK_CONFIG = {
    'SECRET_KEY': 'your-secret-key-here',
    'UPLOAD_FOLDER': str(USER_UPLOADS_DIR),
    'MAX_CONTENT_LENGTH': 16 * 1024 * 1024  # 16MB
}

# Настройки логирования
LOG_LEVEL = 'INFO'
LOG_FILE = PROJECT_ROOT / "logs" / "app.log"

# Создание необходимых директорий при импорте
def ensure_directories():
    """Создает необходимые директории, если они не существуют."""
    directories = [
        USER_UPLOADS_DIR,
        HAIRSTYLE_CATALOG_DIR,
        PROJECT_ROOT / "data" / "models",
        PROJECT_ROOT / "data" / "database",
        PROJECT_ROOT / "logs"
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

# Автоматически создаем директории при импорте модуля
ensure_directories()
