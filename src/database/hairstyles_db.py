"""
Модуль управления базой данных причесок.
Содержит класс HairstyleDatabaseManager для работы с SQLite базой данных.
"""

import os
import sys
import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Optional

# Добавляем путь к корню проекта для импорта настроек
sys.path.append(str(Path(__file__).parent.parent.parent))
from config.settings import HAIRSTYLES_DB_PATH


class HairstyleDatabaseManager:
    """
    Класс для управления базой данных причесок.
    
    Обеспечивает:
    - Создание и управление таблицей причесок
    - Добавление новых причесок
    - Поиск причесок по критериям
    - Фильтрацию по форме лица, полу и длине волос
    """

    def __init__(self, db_path: Optional[str] = None):
        """
        Инициализирует менеджер базы данных.

        Args:
            db_path: Путь к файлу SQLite базы данных
        """
        self.db_path = db_path or str(HAIRSTYLES_DB_PATH)

        # Создаем директорию для базы данных, если она не существует
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        # Устанавливаем соединение с базой данных
        # ВАЖНО: check_same_thread=False нужен, чтобы Flask (работающий в разных потоках)
        # мог использовать одно и то же подключение к базе
        self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row  # Для получения результатов как словарей

        # Создаем таблицу, если она не существует
        self._create_table()

        print(f"База данных причесок инициализирована: {self.db_path}")
    
    def _create_table(self):
        """
        Создает таблицу hairstyles, если она не существует.
        """
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS hairstyles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            image_path TEXT NOT NULL,
            face_shapes TEXT NOT NULL,
            gender TEXT NOT NULL,
            hair_length TEXT NOT NULL,
            style_type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        cursor = self.connection.cursor()
        cursor.execute(create_table_sql)
        self.connection.commit()
        
        print("Таблица hairstyles создана/проверена")
    
    def add_hairstyle(self, name: str, description: str, image_path: str, 
                     face_shapes: List[str], gender: str, hair_length: str, 
                     style_type: Optional[str] = None) -> int:
        """
        Добавляет новую прическу в базу данных.
        
        Args:
            name: Название прически
            description: Описание прически
            image_path: Путь к изображению прически
            face_shapes: Список подходящих форм лица
            gender: Пол ("мужской", "женский", "унисекс")
            hair_length: Длина волос ("короткие", "средние", "длинные")
            style_type: Тип стиля (опционально)
            
        Returns:
            ID добавленной записи
        """
        # Валидация входных данных
        valid_genders = ["мужской", "женский", "унисекс"]
        valid_hair_lengths = ["короткие", "средние", "длинные"]
        
        if gender not in valid_genders:
            raise ValueError(f"Неверный пол: {gender}. Допустимые значения: {valid_genders}")
        
        if hair_length not in valid_hair_lengths:
            raise ValueError(f"Неверная длина волос: {hair_length}. Допустимые значения: {valid_hair_lengths}")
        
        # Преобразуем список форм лица в JSON строку
        face_shapes_json = json.dumps(face_shapes, ensure_ascii=False)
        
        # SQL запрос для вставки
        insert_sql = """
        INSERT INTO hairstyles (name, description, image_path, face_shapes, gender, hair_length, style_type)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        cursor = self.connection.cursor()
        cursor.execute(insert_sql, (
            name, description, image_path, face_shapes_json, 
            gender, hair_length, style_type
        ))
        
        self.connection.commit()
        
        hairstyle_id = cursor.lastrowid
        print(f"Прическа '{name}' добавлена с ID {hairstyle_id}")
        
        return hairstyle_id


    def get_hairstyles(self, face_shape: str, gender: str, selected_lengths: list) -> List[Dict]:
        """
        Извлекает прически по заданным критериям (СТРОГОЕ СООТВЕТСТВИЕ ДЛИНЕ).

        Args:
            face_shape: Форма лица
            gender: Пол
            selected_lengths: Список выбранных длин (['короткие'], ['короткие', 'средние'] и т.д.)

        Returns:
            Список причесок
        """
        if not selected_lengths:
            return []

        # Формируем SQL-условие для длин: hair_length IN (?, ?, ?)
        placeholders = ', '.join(['?'] * len(selected_lengths))

        # SQL запрос
        query_sql = f"""
        SELECT * FROM hairstyles 
        WHERE face_shapes LIKE ? 
        AND gender IN (?, 'унисекс')
        AND hair_length IN ({placeholders})
        ORDER BY name
        """

        # Параметры запроса: форма лица, пол, затем список длин
        params = [f'%"{face_shape}"%', gender] + selected_lengths

        cursor = self.connection.cursor()
        cursor.execute(query_sql, params)

        results = cursor.fetchall()

        hairstyles = []
        for row in results:
            hairstyle_dict = dict(row)
            hairstyle_dict['face_shapes'] = json.loads(hairstyle_dict['face_shapes'])
            hairstyles.append(hairstyle_dict)

        print(f"Найдено {len(hairstyles)} причесок для '{face_shape}', пол '{gender}', длины {selected_lengths}")
        return hairstyles
    
    def get_all_hairstyles(self) -> List[Dict]:
        """
        Получает все прически из базы данных.
        
        Returns:
            Список всех причесок
        """
        query_sql = "SELECT * FROM hairstyles ORDER BY name"
        
        cursor = self.connection.cursor()
        cursor.execute(query_sql)
        
        results = cursor.fetchall()
        
        hairstyles = []
        for row in results:
            hairstyle_dict = dict(row)
            hairstyle_dict['face_shapes'] = json.loads(hairstyle_dict['face_shapes'])
            hairstyles.append(hairstyle_dict)
        
        return hairstyles
    
    def get_hairstyle_by_id(self, hairstyle_id: int) -> Optional[Dict]:
        """
        Получает прическу по ID.
        
        Args:
            hairstyle_id: ID прически
            
        Returns:
            Словарь с информацией о прическе или None
        """
        query_sql = "SELECT * FROM hairstyles WHERE id = ?"
        
        cursor = self.connection.cursor()
        cursor.execute(query_sql, (hairstyle_id,))
        
        row = cursor.fetchone()
        
        if row:
            hairstyle_dict = dict(row)
            hairstyle_dict['face_shapes'] = json.loads(hairstyle_dict['face_shapes'])
            return hairstyle_dict
        
        return None
    
    def delete_hairstyle(self, hairstyle_id: int) -> bool:
        """
        Удаляет прическу по ID.
        
        Args:
            hairstyle_id: ID прически для удаления
            
        Returns:
            True если прическа была удалена, False если не найдена
        """
        delete_sql = "DELETE FROM hairstyles WHERE id = ?"
        
        cursor = self.connection.cursor()
        cursor.execute(delete_sql, (hairstyle_id,))
        
        self.connection.commit()
        
        if cursor.rowcount > 0:
            print(f"Прическа с ID {hairstyle_id} удалена")
            return True
        else:
            print(f"Прическа с ID {hairstyle_id} не найдена")
            return False
    
    def update_hairstyle(self, hairstyle_id: int, **kwargs) -> bool:
        """
        Обновляет информацию о прическе.
        
        Args:
            hairstyle_id: ID прически для обновления
            **kwargs: Поля для обновления
            
        Returns:
            True если прическа была обновлена, False если не найдена
        """
        if not kwargs:
            return False
        
        # Подготавливаем поля для обновления
        update_fields = []
        values = []
        
        for field, value in kwargs.items():
            if field == 'face_shapes' and isinstance(value, list):
                value = json.dumps(value, ensure_ascii=False)
            update_fields.append(f"{field} = ?")
            values.append(value)
        
        values.append(hairstyle_id)
        
        update_sql = f"UPDATE hairstyles SET {', '.join(update_fields)} WHERE id = ?"
        
        cursor = self.connection.cursor()
        cursor.execute(update_sql, values)
        
        self.connection.commit()
        
        if cursor.rowcount > 0:
            print(f"Прическа с ID {hairstyle_id} обновлена")
            return True
        else:
            print(f"Прическа с ID {hairstyle_id} не найдена")
            return False
    
    def get_statistics(self) -> Dict:
        """
        Получает статистику по базе данных причесок.
        
        Returns:
            Словарь со статистикой
        """
        cursor = self.connection.cursor()
        
        # Общее количество причесок
        cursor.execute("SELECT COUNT(*) FROM hairstyles")
        total_count = cursor.fetchone()[0]
        
        # Количество по полу
        cursor.execute("SELECT gender, COUNT(*) FROM hairstyles GROUP BY gender")
        gender_stats = dict(cursor.fetchall())
        
        # Количество по длине волос
        cursor.execute("SELECT hair_length, COUNT(*) FROM hairstyles GROUP BY hair_length")
        length_stats = dict(cursor.fetchall())
        
        # Количество по типу стиля
        cursor.execute("SELECT style_type, COUNT(*) FROM hairstyles GROUP BY style_type")
        style_stats = dict(cursor.fetchall())
        
        return {
            'total_hairstyles': total_count,
            'by_gender': gender_stats,
            'by_hair_length': length_stats,
            'by_style_type': style_stats
        }
    
    def close(self):
        """Закрывает соединение с базой данных."""
        if self.connection:
            self.connection.close()
            print("Соединение с базой данных закрыто")
    
    def __enter__(self):
        """Поддержка контекстного менеджера."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Поддержка контекстного менеджера."""
        self.close()


if __name__ == "__main__":
    """
    Тестовый блок для проверки работы модуля HairstyleDatabaseManager.
    """
    print("=== Тестирование модуля HairstyleDatabaseManager ===")
    
    try:
        # Создаем экземпляр менеджера базы данных
        db_manager = HairstyleDatabaseManager()
        
        # Получаем статистику
        stats = db_manager.get_statistics()
        print(f"Статистика базы данных: {stats}")
        
        # Тестируем добавление прически
        print("\nДобавляем тестовую прическу...")
        hairstyle_id = db_manager.add_hairstyle(
            name="Классическая стрижка",
            description="Классическая короткая стрижка для мужчин",
            image_path="data/images/hairstyle_catalog/male_classic_1.jpg",
            face_shapes=["овальное", "квадратное"],
            gender="мужской",
            hair_length="короткие",
            style_type="классический"
        )
        
        # Тестируем поиск причесок
        print("\nТестируем поиск причесок...")
        recommendations = db_manager.get_hairstyles(
            face_shape="овальное",
            gender="мужской",
            min_hair_length="короткие"
        )
        
        print(f"Найдено рекомендаций: {len(recommendations)}")
        for rec in recommendations:
            print(f"- {rec['name']}: {rec['description']}")
        
        # Тестируем получение прически по ID
        print(f"\nПолучаем прическу по ID {hairstyle_id}...")
        hairstyle = db_manager.get_hairstyle_by_id(hairstyle_id)
        if hairstyle:
            print(f"Найдена прическа: {hairstyle['name']}")
        
        # Получаем обновленную статистику
        stats = db_manager.get_statistics()
        print(f"\nОбновленная статистика: {stats}")
        
        # Закрываем соединение
        db_manager.close()
        
    except Exception as e:
        print(f"Ошибка при тестировании: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n=== Тестирование завершено ===")
