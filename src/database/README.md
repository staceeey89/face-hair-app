"""
Документация по модулям базы данных и рекомендаций.

Управляет хранением информации о прическах и путях к их изображениям.

## Состав
*   `hairstyles_db.py`: Класс `HairstyleDatabaseManager`. Обертка над **SQLite**.
    *   Метод `get_hairstyles`: Поддерживает поиск по списку длин (например, "короткие" И "средние").
    *   Использует `check_same_thread=False` для работы в многопоточной среде Flask.
*   `initialize_db.py`: Скрипт-утилита.
    *   **Запускать при изменениях в каталоге!**
    *   Полностью пересоздает таблицу `hairstyles`.
    *   Заполняет базу списком мужских и женских стрижек.


Требования:
1. Установить зависимости: pip install -r requirements.txt
2. Инициализировать БД: python src/database/initialize_db.py


Класс HairstyleDatabaseManager:
- add_hairstyle(): Добавление новой прически
- get_hairstyles(): Поиск причесок по критериям
- get_statistics(): Статистика базы данных
- update_hairstyle(): Обновление информации о прическе
- delete_hairstyle(): Удаление прически

Класс HairstyleRecommender:
- get_recommendations(): Основной метод получения рекомендаций
- get_top_recommendations(): Топ-N рекомендаций
- get_alternative_recommendations(): Альтернативные варианты
- get_recommendations_with_details(): Детальная информация

## Структура таблицы `hairstyles`
*   `name`: Название.
*   `image_path`: Путь к файлу (относительно корня проекта).
*   `face_shapes`: JSON-список подходящих форм (на английском: oval, round...).
*   `gender`: Пол (мужской/женский).
*   `hair_length`: Длина (короткие/средние/длинные).
*   `style_type`: Тип стиля (опционально).

