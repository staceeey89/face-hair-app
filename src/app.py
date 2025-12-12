"""
Основное Flask приложение для системы рекомендации причесок.
Интегрирует все модули в единый веб-интерфейс.
"""

import os
import sys
import uuid
import shutil
from pathlib import Path
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask import send_from_directory

# Добавляем путь к корню проекта для импорта модулей
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Импортируем все модули системы
from src.face_analysis.face_detector import FaceDetector
from src.face_analysis.face_shape_detector import FaceShapeDetector
from src.database.hairstyles_db import HairstyleDatabaseManager
from src.hairstyle_matcher.recommender import HairstyleRecommender
# from src.image_generator.generator import ImageGenerator
from src.text_generator.generator import TextRecommendationGenerator

# Импортируем настройки
from config.settings import (
    USER_UPLOADS_DIR, 
    HAIRSTYLE_CATALOG_DIR,
    SUPPORTED_IMAGE_FORMATS,
    MAX_IMAGE_SIZE,
    FLASK_CONFIG
)

# Создаем Flask приложение
app = Flask(__name__, template_folder=str(project_root / 'templates'))
app.config.update(FLASK_CONFIG)
app.secret_key = 'super_secret_key_change_me'

@app.route('/data/<path:filename>')
def serve_data_files(filename):
    return send_from_directory(str(project_root  / 'data'), filename)


# Глобальные переменные для модулей
face_detector = None
face_shape_detector = None
db_manager = None
recommender = None
image_generator = None
text_generator = None


def initialize_modules():
    """
    Инициализирует все модули системы.
    """
    global face_detector, face_shape_detector, db_manager, recommender, image_generator, text_generator
    
    try:
        print("Инициализация модулей системы...")
        
        # Инициализируем модули
        face_detector = FaceDetector()
        print("✓ FaceDetector инициализирован")
        
        face_shape_detector = FaceShapeDetector()
        print("✓ FaceShapeDetector инициализирован")
        
        db_manager = HairstyleDatabaseManager()
        print("✓ HairstyleDatabaseManager инициализирован")
        
        recommender = HairstyleRecommender(db_manager)
        print("✓ HairstyleRecommender инициализирован")
        
        text_generator = TextRecommendationGenerator()
        print("✓ TextRecommendationGenerator инициализирован")
        
        print("Все модули успешно инициализированы!")
        
    except Exception as e:
        print(f"Ошибка при инициализации модулей: {e}")
        raise


def allowed_file(filename):
    """
    Проверяет, разрешен ли формат файла.
    
    Args:
        filename: Имя файла
        
    Returns:
        True если формат разрешен
    """
    return any(filename.lower().endswith(fmt) for fmt in SUPPORTED_IMAGE_FORMATS)


def save_uploaded_file(file):
    """
    Сохраняет загруженный файл.
    
    Args:
        file: Файл из Flask request
        
    Returns:
        Путь к сохраненному файлу
    """
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Добавляем уникальный идентификатор к имени файла
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = USER_UPLOADS_DIR / unique_filename
        
        # Создаем директорию, если она не существует
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Сохраняем файл
        file.save(str(file_path))
        return str(file_path)
    
    return None


def cleanup_temp_files(file_paths):
    """
    Удаляет временные файлы.
    
    Args:
        file_paths: Список путей к файлам для удаления
    """
    for file_path in file_paths:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Ошибка при удалении файла {file_path}: {e}")


@app.route('/')
def index():
    """
    Главная страница с формой загрузки.
    """
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """
    Обрабатывает загрузку файла и анализ.
    """
    temp_files = []

    # Словарь для перевода форм лица
    face_shape_ru = {
        "oval": "овальная",
        "round": "круглая",
        "square": "квадратная",
        "heart": "сердцевидная",
        "oblong": "продолговатая",
        "diamond": "ромбовидная"
    }

    try:
        if 'file' not in request.files:
            flash('Файл не выбран', 'error')
            return redirect(url_for('index'))

        file = request.files['file']
        if file.filename == '':
            flash('Файл не выбран', 'error')
            return redirect(url_for('index'))

        gender = request.form.get('gender')

        # ВАЖНО: Получаем СПИСОК выбранных длин (галочки)
        hair_lengths = request.form.getlist('hair_length')

        if not gender or not hair_lengths:
            flash('Пожалуйста, выберите пол и хотя бы одну длину волос', 'error')
            return redirect(url_for('index'))

        # Сохраняем файл
        user_image_path = save_uploaded_file(file)
        if not user_image_path:
            flash('Неподдерживаемый формат файла', 'error')
            return redirect(url_for('index'))

        temp_files.append(user_image_path)
        session['temp_files'] = temp_files

        # Анализируем изображение
        image, faces, landmarks_list = face_detector.detect_and_analyze(user_image_path)

        if len(faces) == 0:
            flash('Лицо не обнаружено. Попробуйте другое фото.', 'error')
            return redirect(url_for('index'))

        # Определяем форму лица
        landmarks = landmarks_list[0]
        raw_face_shape = face_shape_detector.predict_face_shape(landmarks).lower()

        # Переводим на русский
        face_shape_translated = face_shape_ru.get(raw_face_shape, raw_face_shape)

        print(f"Определена форма лица: {raw_face_shape} ({face_shape_translated})")

        # ВАЖНО: Обновляем метод в recommender.py (нужно поправить и его вызов)
        # Но так как мы правили логику в DB, нам нужно обновить и Recommender.
        # Чтобы не лезть в recommender.py, вызовем db_manager напрямую,
        # или перепиши метод get_recommendations в recommender.py.
        # ДАВАЙ ЛУЧШЕ ПОПРАВИМ RECOMMENDER (см. ниже пункт 4)

        # Передаем список длин
        recommendations = recommender.get_recommendations(raw_face_shape, gender, hair_lengths)

        if not recommendations:
            flash('Для ваших параметров не найдено подходящих причесок.', 'warning')
            return redirect(url_for('index'))

        # Для текста берем первую выбранную длину или перечисляем их
        text_len_str = ", ".join(hair_lengths)
        text_recommendations = text_generator.generate_recommendation_text(
            raw_face_shape, gender, text_len_str, recommendations
        )

        # Рисуем landmarks
        landmarks_image = face_detector.draw_landmarks(image, faces, landmarks_list)
        landmarks_filename = f"landmarks_{uuid.uuid4().hex[:8]}.jpg"
        landmarks_path = USER_UPLOADS_DIR / landmarks_filename

        import cv2
        cv2.imwrite(str(landmarks_path), landmarks_image)
        temp_files.append(str(landmarks_path))
        session['temp_files'] = temp_files

        # Пути для браузера
        rel_user_image = os.path.relpath(user_image_path, project_root).replace('\\', '/')
        rel_landmarks = os.path.relpath(landmarks_path, project_root).replace('\\', '/')

        results_data = {
            'face_shape': face_shape_translated,  # Передаем русский текст
            'gender': gender,
            'hair_length': text_len_str,  # Передаем строку списка длин
            'recommendations': recommendations,
            'text_recommendations': text_recommendations,
            'landmarks_image': rel_landmarks,
            'original_image': rel_user_image,
            'timestamp': datetime.now().strftime('%d.%m.%Y %H:%M')
        }

        return render_template('results.html', **results_data)

    except Exception as e:
        print(f"Ошибка при обработке: {e}")
        import traceback
        traceback.print_exc()
        flash(f'Ошибка: {str(e)}', 'error')
        cleanup_temp_files(temp_files)
        return redirect(url_for('index'))

@app.route('/cleanup', methods=['POST'])
def cleanup():
    """
    Очищает временные файлы.
    """
    try:
        temp_files = session.get('temp_files', [])
        cleanup_temp_files(temp_files)
        session.pop('temp_files', None)
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """
    API endpoint для анализа изображения.
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Файл не предоставлен'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Файл не выбран'}), 400
        
        # Сохраняем файл
        user_image_path = save_uploaded_file(file)
        if not user_image_path:
            return jsonify({'error': 'Неподдерживаемый формат файла'}), 400
        
        # Анализируем изображение
        image, faces, landmarks_list = face_detector.detect_and_analyze(user_image_path)
        
        if len(faces) == 0:
            return jsonify({'error': 'Лицо не обнаружено'}), 400
        
        # Определяем форму лица
        landmarks = landmarks_list[0]
        face_shape = face_shape_detector.predict_face_shape(landmarks).lower()

        # Очищаем временный файл
        cleanup_temp_files([user_image_path])
        
        return jsonify({
            'face_shape': face_shape,
            'faces_count': len(faces),
            'landmarks_count': len(landmarks)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/recommendations', methods=['POST'])
def api_recommendations():
    """
    API endpoint для получения рекомендаций.
    """
    try:
        data = request.get_json()
        face_shape = data.get('face_shape')
        gender = data.get('gender')
        hair_length = data.get('hair_length')
        
        if not all([face_shape, gender, hair_length]):
            return jsonify({'error': 'Не все параметры предоставлены'}), 400
        
        # Получаем рекомендации
        recommendations = recommender.get_recommendations(face_shape, gender, hair_length)
        
        return jsonify({
            'recommendations': recommendations,
            'count': len(recommendations)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """
    Обработчик ошибки 404.
    """
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """
    Обработчик ошибки 500.
    """
    return render_template('500.html'), 500


if __name__ == '__main__':
    """
    Запуск Flask приложения.
    """
    print("=== Запуск системы рекомендации причесок ===")
    
    try:
        # Инициализируем модули
        initialize_modules()
        
        # Создаем директории для шаблонов
        templates_dir = project_root / 'templates'
        templates_dir.mkdir(exist_ok=True)
        
        # Запускаем приложение
        print("Приложение готово к работе!")
        print("Откройте браузер и перейдите по адресу: http://localhost:5000")
        
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except Exception as e:
        print(f"Ошибка при запуске приложения: {e}")
        import traceback
        traceback.print_exc()
