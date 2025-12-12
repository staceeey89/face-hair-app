"""
Скрипт инициализации и наполнения базы данных причесок.
Пересоздает базу данных с расширенным списком причесок.
"""

import os
import sys
from pathlib import Path

# Добавляем путь к корню проекта
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))

from src.database.hairstyles_db import HairstyleDatabaseManager
from config.settings import HAIRSTYLES_DB_PATH

def initialize_database():
    print(f"=== Инициализация базы данных: {HAIRSTYLES_DB_PATH} ===")

    # Удаляем старую БД, чтобы начать с чистого листа
    if os.path.exists(HAIRSTYLES_DB_PATH):
        try:
            os.remove(HAIRSTYLES_DB_PATH)
            print("Старая база данных удалена.")
        except Exception as e:
            print(f"Не удалось удалить старую БД: {e}")

    db = HairstyleDatabaseManager()

    # Список причесок для добавления
    # face_shapes: oval, round, square, heart, oblong

    hairstyles_data = [
        # ==========================================
        # ЖЕНСКИЕ - КОРОТКИЕ
        # ==========================================
        {
            "name": "Пикси (Pixie)",
            "description": "Ультракороткая дерзкая стрижка. Открывает шею и скулы.",
            "image_path": "data/images/hairstyle_catalog/female_pixie.jpg",
            "face_shapes": ["oval", "heart", "round"],
            "gender": "женский",
            "hair_length": "короткие",
            "style_type": "смелый"
        },
        {
            "name": "Гарсон",
            "description": "Элегантная стрижка 'под мальчика' с французским шармом. Градуировка и мягкие линии.",
            "image_path": "data/images/hairstyle_catalog/female_garcon.jpg",
            "face_shapes": ["oval", "heart", "oblong"],
            "gender": "женский",
            "hair_length": "короткие",
            "style_type": "классический"
        },
        {
            "name": "Боб на ножке",
            "description": "Объем на затылке и удлиненные пряди у лица. Открывает шею сзади.",
            "image_path": "data/images/hairstyle_catalog/female_bob_leg.jpg",
            "face_shapes": ["oval", "square", "heart"],
            "gender": "женский",
            "hair_length": "короткие",
            "style_type": "элегантный"
        },
        {
            "name": "Томбой (Tomboy)",
            "description": "Небрежная, слегка хулиганская стрижка с рваными прядями.",
            "image_path": "data/images/hairstyle_catalog/female_tomboy.jpg",
            "face_shapes": ["oval", "round", "heart"],
            "gender": "женский",
            "hair_length": "короткие",
            "style_type": "молодежный"
        },
        {
            "name": "Гаврош",
            "description": "Ретро-стрижка с короткими висками и макушкой, но удлиненным затылком.",
            "image_path": "data/images/hairstyle_catalog/female_gavroche.jpg",
            "face_shapes": ["oval", "oblong"],
            "gender": "женский",
            "hair_length": "короткие",
            "style_type": "креативный"
        },

        # ==========================================
        # ЖЕНСКИЕ - СРЕДНИЕ
        # ==========================================
        {
            "name": "Классическое Каре",
            "description": "Ровный срез волос. Идеально скрывает широкие скулы.",
            "image_path": "data/images/hairstyle_catalog/female_kare_classic.jpg",
            "face_shapes": ["oval", "round", "heart"],
            "gender": "женский",
            "hair_length": "средние",
            "style_type": "классический"
        },
        {
            "name": "Удлиненный Боб (Lob)",
            "description": "Боб длиной до ключиц. Визуально вытягивает лицо.",
            "image_path": "data/images/hairstyle_catalog/female_lob.jpg",
            "face_shapes": ["round", "square", "oval", "heart"],
            "gender": "женский",
            "hair_length": "средние",
            "style_type": "универсальный"
        },
        {
            "name": "Каскад (Лесенка)",
            "description": "Многослойная стрижка, создающая объем и текстуру.",
            "image_path": "data/images/hairstyle_catalog/female_cascade.jpg",
            "face_shapes": ["square", "oblong", "oval"],
            "gender": "женский",
            "hair_length": "средние",
            "style_type": "объемный"
        },
        {
            "name": "Шэг (Shag)",
            "description": "Взлохмаченная, текстурная стрижка в стиле 70-х. Много рваных слоев.",
            "image_path": "data/images/hairstyle_catalog/female_shag.jpg",
            "face_shapes": ["oval", "oblong", "square"],
            "gender": "женский",
            "hair_length": "средние",
            "style_type": "трендовый"
        },
        {
            "name": "Асимметричное Каре",
            "description": "Разная длина волос слева и справа. Отвлекает внимание от несовершенств.",
            "image_path": "data/images/hairstyle_catalog/female_asym.jpg",
            "face_shapes": ["square", "round", "oval"],
            "gender": "женский",
            "hair_length": "средние",
            "style_type": "креативный"
        },
        {
            "name": "Паж",
            "description": "Гладкая стрижка с закругленными концами и густой челкой.",
            "image_path": "data/images/hairstyle_catalog/female_page.jpg",
            "face_shapes": ["oval", "heart", "square"],
            "gender": "женский",
            "hair_length": "средние",
            "style_type": "ретро"
        },

        # ==========================================
        # ЖЕНСКИЕ - ДЛИННЫЕ
        # ==========================================
        {
            "name": "Лисий хвост",
            "description": "Срез треугольником (V-образный) на спине.",
            "image_path": "data/images/hairstyle_catalog/female_foxtail.jpg",
            "face_shapes": ["oval", "round", "heart"],
            "gender": "женский",
            "hair_length": "длинные",
            "style_type": "женственный"
        },
        {
            "name": "Прямые с густой челкой",
            "description": "Идеально прямые волосы с прямой челкой. Скрывает высокий лоб.",
            "image_path": "data/images/hairstyle_catalog/female_straight_bangs.jpg",
            "face_shapes": ["oblong", "oval", "heart"],
            "gender": "женский",
            "hair_length": "длинные",
            "style_type": "строгий"
        },
        {
            "name": "Wolf Cut (Волчья стрижка)",
            "description": "Смесь шэга и маллета. Объем на макушке и тонкие длинные пряди.",
            "image_path": "data/images/hairstyle_catalog/female_wolfcut.jpg",
            "face_shapes": ["square", "round", "oval"],
            "gender": "женский",
            "hair_length": "длинные",
            "style_type": "молодежный"
        },

        # ==========================================
        # МУЖСКИЕ - КОРОТКИЕ
        # ==========================================
        # --- КОРОТКИЕ ---
        {
            "name": "Бокс",
            "description": "Классика. Максимально открытое лицо, очень короткие виски и затылок.",
            "image_path": "data/images/hairstyle_catalog/male_box.jpg",
            "face_shapes": ["oval", "square", "round"],
            "gender": "мужской",
            "hair_length": "короткие",
            "style_type": "спортивный"
        },
        {
            "name": "Полубокс",
            "description": "Чуть длиннее бокса, плавный переход от висков к макушке.",
            "image_path": "data/images/hairstyle_catalog/male_halfbox.jpg",
            "face_shapes": ["oval", "square", "round", "oblong"],
            "gender": "мужской",
            "hair_length": "короткие",
            "style_type": "классический"
        },
        {
            "name": "Милитари (Ежик)",
            "description": "Стрижка машинкой, волосы торчат как иголки. Практично и брутально.",
            "image_path": "data/images/hairstyle_catalog/male_buzz.jpg",
            "face_shapes": ["oval", "square"],
            "gender": "мужской",
            "hair_length": "короткие",
            "style_type": "армейский"
        },
        {
            "name": "Цезарь",
            "description": "Короткая прямая челка и одинаковая длина волос. Скрывает залысины.",
            "image_path": "data/images/hairstyle_catalog/male_caesar.jpg",
            "face_shapes": ["oval", "oblong", "heart"],
            "gender": "мужской",
            "hair_length": "короткие",
            "style_type": "стильный"
        },
        {
            "name": "Кроп (Crop)",
            "description": "Текстурный рваный верх, зачесанный вперед.",
            "image_path": "data/images/hairstyle_catalog/male_crop.jpg",
            "face_shapes": ["oval", "heart", "square"],
            "gender": "мужской",
            "hair_length": "короткие",
            "style_type": "современный"
        },
        {
            "name": "Теннис",
            "description": "Аккуратная шапочка волос, подходит для жестких волос.",
            "image_path": "data/images/hairstyle_catalog/male_tennis.jpg",
            "face_shapes": ["round", "square", "oval"],
            "gender": "мужской",
            "hair_length": "короткие",
            "style_type": "универсальный"
        },
        {
            "name": "Flat Top",
            "description": "Волосы на макушке выстрижены ровной горизонтальной площадкой.",
            "image_path": "data/images/hairstyle_catalog/male_flattop.jpg",
            "face_shapes": ["round", "oval"],  # Добавляет углы круглому лицу
            "gender": "мужской",
            "hair_length": "короткие",
            "style_type": "ретро"
        },

        # --- СРЕДНИЕ ---

        {
            "name": "Боб",
            "description": "Это стрижка средней длины, отличительной особенностью которой является объемная макушка и затылок.",
            "image_path": "data/images/hairstyle_catalog/male_bob_arg.jpg",
            "face_shapes": ["oval", "heart", "oblong"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "творческий"
        },
        {
            "name": "Андеркат",
            "description": "Контраст выбритых висков и длинного верха.",
            "image_path": "data/images/hairstyle_catalog/male_undercut.jpg",
            "face_shapes": ["round", "square", "oval"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "популярный"
        },
        {
            "name": "Британка",
            "description": "Длинная челка, зачесанная назад, и короткий затылок.",
            "image_path": "data/images/hairstyle_catalog/male_brit.jpg",
            "face_shapes": ["oval", "heart", "square"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "элегантный"
        },
        {
            "name": "Канадка",
            "description": "Объемный лоб, плавный переход. Мягче, чем британка.",
            "image_path": "data/images/hairstyle_catalog/male_canadian.jpg",
            "face_shapes": ["oval", "round", "heart"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "классический"
        },
        {
            "name": "Помпадур",
            "description": "Высокий объемный начес надо лбом.",
            "image_path": "data/images/hairstyle_catalog/male_pompadour.jpg",
            "face_shapes": ["round", "square", "oval"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "ретро"
        },
        {
            "name": "Шторки (Curtains)",
            "description": "Прямой пробор посередине, пряди обрамляют лицо. Стиль 90-х.",
            "image_path": "data/images/hairstyle_catalog/male_curtains.jpg",
            "face_shapes": ["oval", "heart", "oblong", "square"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "k-pop стиль"
        },
        {
            "name": "Квифф",
            "description": "Волосы зачесаны наверх и назад, но не так строго, как помпадур.",
            "image_path": "data/images/hairstyle_catalog/male_quiff.jpg",
            "face_shapes": ["round", "square", "oval"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "стильный"
        },
        {
            "name": "Вояж",
            "description": "Объемная шапочка на макушке с четкой границей перехода.",
            "image_path": "data/images/hairstyle_catalog/male_voyage.jpg",
            "face_shapes": ["round", "oval"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "модельный"
        },
        {
            "name": "Гранж",
            "description": "Хаотичная укладка, рваные пряди, эффект легкой небрежности.",
            "image_path": "data/images/hairstyle_catalog/male_grunge.jpg",
            "face_shapes": ["oval", "square", "round"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "бунтарский"
        },
        {
            "name": "Принстон",
            "description": "Аккуратная стрижка с легким беспорядком сверху. Студенческий стиль.",
            "image_path": "data/images/hairstyle_catalog/male_princeton.jpg",
            "face_shapes": ["oval", "heart"],
            "gender": "мужской",
            "hair_length": "средние",
            "style_type": "деловой"
        },

        # --- ДЛИННЫЕ ---
        {
            "name": "Мэн Бан (Пучок)",
            "description": "Мужской пучок на затылке. Требует густых волос.",
            "image_path": "data/images/hairstyle_catalog/male_bun.jpg",
            "face_shapes": ["oval", "heart", "square"],
            "gender": "мужской",
            "hair_length": "длинные",
            "style_type": "хипстерский"
        },
        {
            "name": "Топ Кнот",
            "description": "Пучок на макушке с выбритыми висками.",
            "image_path": "data/images/hairstyle_catalog/male_topknot.jpg",
            "face_shapes": ["round", "oval", "square"],
            "gender": "мужской",
            "hair_length": "длинные",
            "style_type": "самурай"
        },
        {
            "name": "Сёрфер",
            "description": "Волосы до плеч, свободные и текстурированные.",
            "image_path": "data/images/hairstyle_catalog/male_surfer.jpg",
            "face_shapes": ["oblong", "oval", "square"],
            "gender": "мужской",
            "hair_length": "длинные",
            "style_type": "свободный"
        },
        {
            "name": "Мужское Каре",
            "description": "Классическая стрижка до плеч с прямым срезом.",
            "image_path": "data/images/hairstyle_catalog/male_bob.jpg",
            "face_shapes": ["oval", "heart", "oblong"],
            "gender": "мужской",
            "hair_length": "длинные",
            "style_type": "творческий"
        },
        {
            "name": "Маллет",
            "description": "Коротко спереди и по бокам, длинный хвост сзади.",
            "image_path": "data/images/hairstyle_catalog/male_mullet.jpg",
            "face_shapes": ["oval", "heart"],
            "gender": "мужской",
            "hair_length": "длинные",  # Или средние, но часто относят к длинным из-за хвоста
            "style_type": "экстравагантный"
        }

    ]

    print(f"Добавляем {len(hairstyles_data)} причесок...")

    count = 0
    for hairstyle in hairstyles_data:
        try:
            db.add_hairstyle(
                name=hairstyle["name"],
                description=hairstyle["description"],
                image_path=hairstyle["image_path"],
                face_shapes=hairstyle["face_shapes"],
                gender=hairstyle["gender"],
                hair_length=hairstyle["hair_length"],
                style_type=hairstyle["style_type"]
            )
            count += 1
        except Exception as e:
            print(f"Ошибка при добавлении {hairstyle['name']}: {e}")

    db.close()
    print(f"\nБаза данных успешно обновлена! Добавлено записей: {count}")

if __name__ == "__main__":
    initialize_database()