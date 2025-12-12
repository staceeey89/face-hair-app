"""
Модуль генерации текстовых рекомендаций.
Содержит класс TextRecommendationGenerator для создания текстовых рекомендаций причесок (HTML).
"""

import sys
from pathlib import Path
from typing import List, Dict
from datetime import datetime

# Добавляем путь к корню проекта для импорта настроек
sys.path.append(str(Path(__file__).parent.parent.parent))
# from config.settings import FACE_SHAPE_TYPES # Если нужно, раскомментируй

class TextRecommendationGenerator:
    """
    Класс для генерации текстовых рекомендаций причесок в формате HTML.
    """

    def __init__(self):
        """
        Инициализирует генератор текстовых рекомендаций.
        """
        self.face_shape_descriptions = self._init_face_shape_descriptions()
        self.gender_forms = self._init_gender_forms()
        self.hair_length_descriptions = self._init_hair_length_descriptions()

        print("TextRecommendationGenerator инициализирован")

    def _init_face_shape_descriptions(self) -> Dict[str, Dict[str, str]]:
        return {
            "oval": {
                "name": "овальное",
                "description": "У вас классическая <strong>овальная форма лица</strong>, которая считается идеальной. Такое лицо хорошо смотрится практически с любой прической.",
                "recommendations": "Вы можете экспериментировать с различными стилями - от коротких стрижек до длинных волос.",
                "avoid": "Избегайте слишком объемных причесок сверху, которые могут сделать лицо длиннее."
            },
            "round": {
                "name": "круглое",
                "description": "У вас <strong>круглая форма лица</strong> с мягкими чертами. Такое лицо нуждается в прическах, которые визуально удлиняют его.",
                "recommendations": "Выбирайте прически с объемом сверху и длиной ниже подбородка.",
                "avoid": "Избегайте коротких стрижек и причесок с объемом по бокам."
            },
            "square": {
                "name": "квадратное",
                "description": "У вас <strong>квадратная форма лица</strong> с выраженными углами челюсти. Такое лицо нуждается в смягчении черт.",
                "recommendations": "Выбирайте прически с мягкими волнами и длиной ниже челюсти.",
                "avoid": "Избегайте прямых стрижек и причесок с четкими геометрическими линиями."
            },
            "heart": {
                "name": "сердцевидное",
                "description": "У вас <strong>сердцевидная форма лица</strong> с широким лбом и узким подбородком. Такое лицо нуждается в балансировке пропорций.",
                "recommendations": "Выбирайте прически с объемом в нижней части лица и челкой.",
                "avoid": "Избегайте причесок с объемом сверху и открытого лба."
            },
            "oblong": {
                "name": "продолговатое",
                "description": "У вас <strong>продолговатая форма лица</strong>, которая длиннее обычного. Такое лицо нуждается в визуальном расширении.",
                "recommendations": "Выбирайте прически с объемом по бокам и длиной до плеч.",
                "avoid": "Избегайте длинных прямых волос и высоких причесок."
            }
        }

    def _init_gender_forms(self) -> Dict[str, Dict[str, str]]:
        return {
            "мужской": {
                "greeting": "Уважаемый",
                "pronoun": "вам",
                "adjective": "мужской",
                "style": "стильный"
            },
            "женский": {
                "greeting": "Уважаемая",
                "pronoun": "вам",
                "adjective": "женский",
                "style": "элегантный"
            }
        }

    def _init_hair_length_descriptions(self) -> Dict[str, str]:
        return {
            "короткие": "короткие волосы",
            "средние": "волосы средней длины",
            "длинные": "длинные волосы"
        }

    def _format_hairstyle_list(self, hairstyles: List[Dict]) -> str:
        """
        Форматирует список причесок в HTML-список.
        """
        if not hairstyles:
            return "<p>К сожалению, для ваших параметров не найдено подходящих причесок.</p>"

        hairstyle_html = '<div class="recs-list">'
        hairstyle_html += '<h3>Рекомендуемые прически:</h3><ul>'

        for hairstyle in hairstyles:
            name = hairstyle.get('name', 'Неизвестная прическа')
            description = hairstyle.get('description', 'Описание отсутствует')
            hair_length = hairstyle.get('hair_length', 'не указана')
            style_type = hairstyle.get('style_type', 'классический')

            hairstyle_html += f"""
            <li>
                <strong>{name}</strong><br>
                {description}<br>
                <em style="color: #666;">Длина: {hair_length}, Стиль: {style_type}</em>
            </li>
            """

        hairstyle_html += '</ul></div>'
        return hairstyle_html

    def _get_closing_message(self, gender: str, face_shape: str) -> str:
        """
        Генерирует заключительное сообщение.
        """
        gender_info = self.gender_forms.get(gender, self.gender_forms["мужской"])
        face_info = self.face_shape_descriptions.get(face_shape, self.face_shape_descriptions["oval"])

        closing_templates = [
            f"Надеемся, что наши рекомендации помогут {gender_info['pronoun']} выбрать идеальную прическу!",
            f"Помните, что {face_info['name']} лицо - это ваша особенность, которую стоит подчеркнуть правильной прической.",
            f"Не бойтесь экспериментировать - {gender_info['style']} образ начинается с уверенности в себе!",
            f"Выбирайте прическу, которая отражает вашу индивидуальность и подчеркивает {face_info['name']} форму лица."
        ]
        import random
        return random.choice(closing_templates)

    def generate_recommendation_text(self, face_shape: str, gender: str,
                                   hair_length_preference: str,
                                   recommended_hairstyles: List[Dict]) -> str:
        """
        Генерирует полный текст рекомендаций (HTML).
        """
        # Валидация входных данных
        if face_shape not in self.face_shape_descriptions: face_shape = "oval"
        if gender not in self.gender_forms: gender = "мужской"
        if hair_length_preference not in self.hair_length_descriptions: hair_length_preference = "средние"

        # Получаем информацию
        face_info = self.face_shape_descriptions[face_shape]
        gender_info = self.gender_forms[gender]
        hair_length_info = self.hair_length_descriptions[hair_length_preference]

        # Формируем HTML текст
        recommendation_html = f"""
        <div class="recommendation-container">
            <h2 style="color: #333; border-bottom: 2px solid #ddd; padding-bottom: 10px;">Рекомендации по подбору прически</h2>

            <p class="greeting"><strong>{gender_info['greeting']} клиент!</strong></p>

            <div class="analysis-section" style="background-color: #f9f9f9; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
                <h3 style="margin-top: 0;">Анализ формы лица</h3>
                <p>{face_info['description']}</p>
                <p><strong>Общие рекомендации:</strong> {face_info['recommendations']}</p>
                <p><strong>Что стоит избегать:</strong> {face_info['avoid']}</p>
            </div>

            <div class="preferences-section" style="margin-bottom: 20px;">
                <h3>Ваши предпочтения</h3>
                <ul>
                    <li><strong>Пол:</strong> {gender}</li>
                    <li><strong>Предпочтительная длина волос:</strong> {hair_length_info}</li>
                </ul>
            </div>

            {self._format_hairstyle_list(recommended_hairstyles)}

            <div class="tips-section" style="margin-top: 20px;">
                <h3>Дополнительные советы</h3>
                <ol>
                    <li><strong>Консультация со стилистом:</strong> Рекомендуем проконсультироваться с профессиональным стилистом для уточнения деталей.</li>
                    <li><strong>Учет структуры волос:</strong> При выборе прически учитывайте естественную структуру ваших волос (прямые, волнистые, кудрявые).</li>
                    <li><strong>Образ жизни:</strong> Выбирайте прическу, которая соответствует вашему образу жизни и времени, которое вы готовы тратить на укладку.</li>
                    <li><strong>Сезонность:</strong> Учитывайте сезон - летом короткие прически могут быть более практичными.</li>
                </ol>
            </div>

            <div class="closing-message" style="margin-top: 30px; font-style: italic; text-align: center;">
                <p>{self._get_closing_message(gender, face_shape)}</p>
            </div>
            
        </div>
        """

        return recommendation_html.strip()