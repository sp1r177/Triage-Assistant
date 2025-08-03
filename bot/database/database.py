"""
Модуль для работы с базой данных SQLite
Хранение сессий, статистики и обратной связи
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from config.settings import DATABASE_PATH, SESSION_TIMEOUT

class DatabaseManager:
    """Менеджер базы данных для AI-триаж-ассистента"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Инициализация базы данных и создание таблиц"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Таблица пользователей (анонимная)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    telegram_id INTEGER UNIQUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица сессий триажа
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    symptom_id TEXT,
                    answers TEXT,
                    risk_level TEXT,
                    red_flags TEXT,
                    recommendation TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            # Таблица статистики симптомов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS symptom_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symptom_id TEXT,
                    risk_level TEXT,
                    count INTEGER DEFAULT 1,
                    date DATE DEFAULT CURRENT_DATE,
                    UNIQUE(symptom_id, risk_level, date)
                )
            ''')
            
            # Таблица обратной связи
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    feedback_type TEXT,
                    feedback_text TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions (session_id)
                )
            ''')
            
            # Таблица логов для безопасности
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS security_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    action TEXT,
                    details TEXT,
                    ip_address TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            conn.commit()
    
    def get_or_create_user(self, telegram_id: int) -> int:
        """
        Получить или создать пользователя
        
        Args:
            telegram_id: Telegram ID пользователя
            
        Returns:
            user_id: ID пользователя в базе данных
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Проверяем существование пользователя
            cursor.execute(
                'SELECT user_id FROM users WHERE telegram_id = ?',
                (telegram_id,)
            )
            result = cursor.fetchone()
            
            if result:
                user_id = result[0]
                # Обновляем время последней активности
                cursor.execute(
                    'UPDATE users SET last_activity = CURRENT_TIMESTAMP WHERE user_id = ?',
                    (user_id,)
                )
                return user_id
            else:
                # Создаем нового пользователя
                cursor.execute(
                    'INSERT INTO users (telegram_id) VALUES (?)',
                    (telegram_id,)
                )
                return cursor.lastrowid
    
    def save_session(self, user_id: int, symptom_id: str, answers: Dict[str, Any], 
                    risk_level: str, red_flags: List[str], recommendation: Dict[str, Any]) -> int:
        """
        Сохранить сессию триажа
        
        Args:
            user_id: ID пользователя
            symptom_id: ID симптома
            answers: Ответы пользователя
            risk_level: Уровень риска
            red_flags: Найденные красные флаги
            recommendation: Рекомендация
            
        Returns:
            session_id: ID созданной сессии
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sessions (user_id, symptom_id, answers, risk_level, red_flags, recommendation)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                symptom_id,
                json.dumps(answers, ensure_ascii=False),
                risk_level,
                json.dumps(red_flags, ensure_ascii=False),
                json.dumps(recommendation, ensure_ascii=False)
            ))
            
            session_id = cursor.lastrowid
            
            # Обновляем статистику
            self._update_symptom_stats(symptom_id, risk_level)
            
            return session_id
    
    def _update_symptom_stats(self, symptom_id: str, risk_level: str):
        """Обновить статистику симптомов"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Пытаемся обновить существующую запись
            cursor.execute('''
                INSERT INTO symptom_stats (symptom_id, risk_level, count, date)
                VALUES (?, ?, 1, CURRENT_DATE)
                ON CONFLICT(symptom_id, risk_level, date) 
                DO UPDATE SET count = count + 1
            ''', (symptom_id, risk_level))
    
    def save_feedback(self, session_id: int, feedback_type: str, feedback_text: str = None):
        """
        Сохранить обратную связь
        
        Args:
            session_id: ID сессии
            feedback_type: Тип обратной связи
            feedback_text: Текст обратной связи (опционально)
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO feedback (session_id, feedback_type, feedback_text)
                VALUES (?, ?, ?)
            ''', (session_id, feedback_type, feedback_text))
    
    def get_user_sessions(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Получить сессии пользователя
        
        Args:
            user_id: ID пользователя
            limit: Максимальное количество сессий
            
        Returns:
            Список сессий
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT session_id, symptom_id, risk_level, created_at
                FROM sessions 
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (user_id, limit))
            
            sessions = []
            for row in cursor.fetchall():
                sessions.append({
                    'session_id': row[0],
                    'symptom_id': row[1],
                    'risk_level': row[2],
                    'created_at': row[3]
                })
            
            return sessions
    
    def get_symptom_statistics(self, days: int = 30) -> Dict[str, Any]:
        """
        Получить статистику симптомов
        
        Args:
            days: Количество дней для статистики
            
        Returns:
            Статистика симптомов
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Общая статистика по симптомам
            cursor.execute('''
                SELECT symptom_id, risk_level, SUM(count) as total
                FROM symptom_stats 
                WHERE date >= date('now', '-{} days')
                GROUP BY symptom_id, risk_level
                ORDER BY total DESC
            '''.format(days))
            
            stats = {}
            for row in cursor.fetchall():
                symptom_id, risk_level, total = row
                if symptom_id not in stats:
                    stats[symptom_id] = {}
                stats[symptom_id][risk_level] = total
            
            # Статистика обратной связи
            cursor.execute('''
                SELECT feedback_type, COUNT(*) as count
                FROM feedback 
                WHERE created_at >= datetime('now', '-{} days')
                GROUP BY feedback_type
            '''.format(days))
            
            feedback_stats = {}
            for row in cursor.fetchall():
                feedback_type, count = row
                feedback_stats[feedback_type] = count
            
            return {
                'symptom_stats': stats,
                'feedback_stats': feedback_stats,
                'period_days': days
            }
    
    def cleanup_old_sessions(self, days: int = 90):
        """
        Очистить старые сессии
        
        Args:
            days: Количество дней для хранения
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Удаляем старые сессии
            cursor.execute('''
                DELETE FROM sessions 
                WHERE created_at < datetime('now', '-{} days')
            '''.format(days))
            
            # Удаляем старую обратную связь
            cursor.execute('''
                DELETE FROM feedback 
                WHERE created_at < datetime('now', '-{} days')
            '''.format(days))
            
            # Удаляем старые логи безопасности
            cursor.execute('''
                DELETE FROM security_logs 
                WHERE created_at < datetime('now', '-{} days')
            '''.format(days))
    
    def log_security_event(self, user_id: int, action: str, details: str = None, ip_address: str = None):
        """
        Записать событие безопасности
        
        Args:
            user_id: ID пользователя
            action: Действие
            details: Детали (опционально)
            ip_address: IP адрес (опционально)
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO security_logs (user_id, action, details, ip_address)
                VALUES (?, ?, ?, ?)
            ''', (user_id, action, details, ip_address))
    
    def get_user_activity(self, user_id: int) -> Dict[str, Any]:
        """
        Получить активность пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Информация об активности
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Количество сессий
            cursor.execute('''
                SELECT COUNT(*) FROM sessions WHERE user_id = ?
            ''', (user_id,))
            sessions_count = cursor.fetchone()[0]
            
            # Последняя активность
            cursor.execute('''
                SELECT MAX(created_at) FROM sessions WHERE user_id = ?
            ''', (user_id,))
            last_session = cursor.fetchone()[0]
            
            # Любимые симптомы
            cursor.execute('''
                SELECT symptom_id, COUNT(*) as count
                FROM sessions 
                WHERE user_id = ?
                GROUP BY symptom_id
                ORDER BY count DESC
                LIMIT 3
            ''', (user_id,))
            favorite_symptoms = [row[0] for row in cursor.fetchall()]
            
            return {
                'sessions_count': sessions_count,
                'last_session': last_session,
                'favorite_symptoms': favorite_symptoms
            }
    
    def is_user_rate_limited(self, user_id: int) -> bool:
        """
        Проверить ограничение скорости для пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            True если пользователь ограничен
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Проверяем количество сессий за последний час
            cursor.execute('''
                SELECT COUNT(*) FROM sessions 
                WHERE user_id = ? AND created_at >= datetime('now', '-1 hour')
            ''', (user_id,))
            
            recent_sessions = cursor.fetchone()[0]
            return recent_sessions >= 10  # Максимум 10 сессий в час

# Создаем глобальный экземпляр
db_manager = DatabaseManager() 