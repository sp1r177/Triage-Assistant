"""
Настройки конфигурации для AI-триаж-ассистента
"""

import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Основные настройки бота
BOT_TOKEN = os.getenv('BOT_TOKEN')
WEBAPP_URL = os.getenv('WEBAPP_URL', 'https://your-username.github.io/Triage-Assistant/webapp/')

# Настройки базы данных
DATABASE_PATH = 'database/triage.db'

# Медицинские константы
EMERGENCY_NUMBERS = {
    'russia': '103',
    'europe': '112',
    'usa': '911'
}

# Дисклеймеры (обязательные для каждого сообщения)
DISCLAIMERS = {
    'main': "⚠️ ВНИМАНИЕ: Этот бот не ставит диагнозов, не оказывает медицинских услуг и не заменяет врача. В экстренной ситуации звоните 103 или 112.",
    'final': "📋 Это не диагноз, не медицинская услуга. Ответственность за действия лежит на пользователе.",
    'short': "⚠️ Не заменяет врача. При экстренной ситуации звоните 103."
}

# Настройки логирования
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Настройки сессий
SESSION_TIMEOUT = 1800  # 30 минут
MAX_SESSIONS_PER_USER = 10

# Настройки обратной связи
FEEDBACK_OPTIONS = [
    'Полезно',
    'Было неясно', 
    'Обнаружена ошибка'
]

# Цветовая схема для Web App
COLORS = {
    'primary': '#007AFF',
    'secondary': '#5856D6', 
    'success': '#34C759',
    'warning': '#FF9500',
    'danger': '#FF3B30',
    'light': '#F2F2F7',
    'dark': '#1C1C1E'
}

# Медицинские протоколы и пороговые значения
MEDICAL_THRESHOLDS = {
    'high_fever': 39.0,  # Температура выше которой считается высокой
    'critical_fever': 40.0,  # Критическая температура
    'severe_pain': 8,  # Шкала боли 0-10, выше 8 - сильная боль
    'breathing_rate_normal': (12, 20),  # Нормальная частота дыхания
    'heart_rate_normal': (60, 100),  # Нормальная частота пульса
}

# Временные рамки для рекомендаций
TIME_FRAMES = {
    'emergency': 'немедленно',
    'urgent': 'в течение 2 часов',
    'soon': 'в течение 24 часов',
    'routine': 'в течение 72 часов'
}

# Настройки для разных типов вопросов
QUESTION_TYPES = {
    'yes_no': 'yes_no',
    'multiple_choice': 'multiple_choice',
    'scale': 'scale',
    'text': 'text',
    'temperature': 'temperature',
    'pain_scale': 'pain_scale'
}

# Локализация (поддержка русского языка)
LOCALE = 'ru_RU'
TIMEZONE = 'Europe/Moscow'

# Настройки безопасности
SECURITY = {
    'max_requests_per_minute': 30,
    'block_suspicious_users': True,
    'log_sensitive_actions': True
}

# Настройки для Web App
WEBAPP_CONFIG = {
    'title': 'AI-триаж-ассистент',
    'description': 'Первичная оценка симптомов',
    'theme_color': COLORS['primary'],
    'background_color': COLORS['light']
} 