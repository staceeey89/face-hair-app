"""
Модуль подбора рекомендаций причесок.
Содержит класс HairstyleRecommender для подбора причесок на основе анализа лица.
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Optional, Union

# Добавляем путь к корню проекта для импорта модулей
sys.path.append(str(Path(__file__).parent.parent))
from database.hairstyles_db import HairstyleDatabaseManager


class HairstyleRecommender:
    """
    Класс для подбора рекомендаций причесок.
    """

    def __init__(self, db_manager: Optional[HairstyleDatabaseManager] = None):
        self.db_manager = db_manager or HairstyleDatabaseManager()
        print("Система рекомендаций причесок инициализирована")

    def get_recommendations(self, face_shape: str, gender: str, hair_length_preference: Union[str, List[str]]) -> List[Dict]:
        """
        Основной метод для получения рекомендаций причесок.
        Теперь hair_length_preference может быть списком!
        """
        # 1. Приводим входные данные к стандартному виду
        face_shape = face_shape.lower()
        gender = gender.lower()

        # Если пришла строка, превращаем в список ["строка"]
        if isinstance(hair_length_preference, str):
            hair_length_preference = [hair_length_preference]

        # Приводим все длины к нижнему регистру
        hair_length_preference = [hl.lower() for hl in hair_length_preference]

        # 2. Валидация
        valid_genders = ["мужской", "женский"]
        valid_hair_lengths = ["короткие", "средние", "длинные"]
        valid_face_shapes = ["oval", "round", "square", "heart", "diamond", "oblong"]

        if gender not in valid_genders:
            raise ValueError(f"Неверный пол: {gender}. Допустимые значения: {valid_genders}")

        # Проверяем каждую выбранную длину
        for length in hair_length_preference:
            if length not in valid_hair_lengths:
                raise ValueError(f"Неверная длина волос: {length}. Допустимые значения: {valid_hair_lengths}")

        if face_shape not in valid_face_shapes:
            # Если форма лица пришла неправильная, не роняем программу, а просто логируем или берем дефолт
            print(f"Внимание: Нестандартная форма лица '{face_shape}', используем как есть.")

        print(f"Поиск рекомендаций для: форма '{face_shape}', пол '{gender}', длины {hair_length_preference}")

        # 3. Получаем прически из БД (передаем список длин)
        hairstyles = self.db_manager.get_hairstyles(face_shape, gender, hair_length_preference)

        if not hairstyles:
            print(f"Прически не найдены для заданных критериев")
            return []

        # 4. Ранжируем рекомендации
        ranked_hairstyles = self._rank_recommendations(hairstyles, face_shape, gender, hair_length_preference)

        print(f"Найдено {len(ranked_hairstyles)} рекомендаций")
        return ranked_hairstyles

    def _rank_recommendations(self, hairstyles: List[Dict], face_shape: str,
                            gender: str, hair_length_preference: List[str]) -> List[Dict]:
        """
        Ранжирует рекомендации по релевантности.
        """
        for hairstyle in hairstyles:
            relevance_score = self._calculate_relevance_score(
                hairstyle, face_shape, gender, hair_length_preference
            )
            hairstyle['relevance_score'] = relevance_score

        # Сортируем по убыванию релевантности
        return sorted(hairstyles, key=lambda x: x['relevance_score'], reverse=True)

    def _calculate_relevance_score(self, hairstyle: Dict, face_shape: str,
                                 gender: str, hair_length_preference: List[str]) -> float:
        """
        Вычисляет оценку релевантности прически.
        """
        score = 0.0

        # Базовый балл за соответствие форме лица
        if face_shape in hairstyle['face_shapes']:
            score += 0.4

        # Бонус за точное соответствие полу
        if hairstyle['gender'] == gender:
            score += 0.3
        elif hairstyle['gender'] == 'унисекс':
            score += 0.2

        # Бонус за соответствие длине (проверяем вхождение в список)
        if hairstyle['hair_length'] in hair_length_preference:
            score += 0.3

        return min(score, 1.0)

    def close(self):
        """Закрывает соединение с базой данных."""
        if self.db_manager:
            self.db_manager.close()

if __name__ == "__main__":
    # Простой тест
    rec = HairstyleRecommender()
    try:
        # Тестируем со списком
        res = rec.get_recommendations("oval", "женский", ["короткие", "средние"])
        print(f"Тест пройден, найдено: {len(res)}")
    except Exception as e:
        print(f"Ошибка теста: {e}")