import sqlite3
from datetime import datetime
import os

# Путь к файлу базы данных в той же папке, где находится этот скрипт
# Это решает проблему "unable to open database file" в Docker
DB_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(DB_DIR, "database.db")

def get_connection():
    """Создает подключение к SQLite с поддержкой доступа по именам колонок."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Инициализация таблиц согласно ТЗ выпускного проекта (Вариант 2)"""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Таблица для хранения исходных документов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица для хранения результатов рецензирования
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER,
                review_json TEXT,
                needs_review BOOLEAN DEFAULT 0,
                error TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(document_id) REFERENCES documents(id)
            )
        """)
        
        # Таблица аудит_runs для фиксации всех запусков ИИ (Требование №2)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                input_data TEXT,
                output_data TEXT,
                status TEXT,
                error TEXT,
                duration_ms INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

def log_audit(action: str, input_data: str, output_data: str, status: str, error: str = None, duration: int = 0):
    """
    Записывает лог выполнения операции в таблицу аудит_runs.
    Используется для технического мониторинга и "Мини-экономики".
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO audit_runs (action, input_data, output_data, status, error, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (action, input_data, output_data, status, error, duration))
        conn.commit()