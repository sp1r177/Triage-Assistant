"""
Клавиатуры и кнопки для Telegram бота
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from bot.scenarios.symptoms import get_all_symptoms, get_symptom_by_id
from config.settings import FEEDBACK_OPTIONS, DISCLAIMERS

class KeyboardManager:
    """Менеджер клавиатур для бота"""
    
    def __init__(self):
        self.symptoms = get_all_symptoms()
    
    def get_main_menu_keyboard(self) -> InlineKeyboardMarkup:
        """Главное меню"""
        keyboard = InlineKeyboardMarkup(row_width=2)
        
        # Кнопка для запуска Web App
        keyboard.add(
            InlineKeyboardButton(
                text="🏥 Оценить симптомы",
                web_app={"url": "https://your-username.github.io/Triage-Assistant/webapp/"}
            )
        )
        
        # Кнопки для выбора симптомов
        symptoms_buttons = []
        for symptom_id, symptom_data in self.symptoms.items():
            symptoms_buttons.append(
                InlineKeyboardButton(
                    text=symptom_data["name"],
                    callback_data=f"symptom:{symptom_id}"
                )
            )
        
        # Добавляем кнопки по 2 в ряд
        for i in range(0, len(symptoms_buttons), 2):
            if i + 1 < len(symptoms_buttons):
                keyboard.row(symptoms_buttons[i], symptoms_buttons[i + 1])
            else:
                keyboard.add(symptoms_buttons[i])
        
        # Дополнительные кнопки
        keyboard.add(
            InlineKeyboardButton(text="ℹ️ О боте", callback_data="about"),
            InlineKeyboardButton(text="📊 Статистика", callback_data="stats")
        )
        
        return keyboard
    
    def get_symptom_questions_keyboard(self, symptom_id: str, question_index: int = 0) -> InlineKeyboardMarkup:
        """
        Клавиатура для вопросов по симптому
        
        Args:
            symptom_id: ID симптома
            question_index: Индекс текущего вопроса
            
        Returns:
            Клавиатура с вариантами ответов
        """
        symptom = get_symptom_by_id(symptom_id)
        if not symptom or question_index >= len(symptom["questions"]):
            return self.get_error_keyboard()
        
        question = symptom["questions"][question_index]
        keyboard = InlineKeyboardMarkup(row_width=2)
        
        if question["type"] == "yes_no":
            keyboard.add(
                InlineKeyboardButton(text="✅ Да", callback_data=f"answer:{symptom_id}:{question['id']}:yes"),
                InlineKeyboardButton(text="❌ Нет", callback_data=f"answer:{symptom_id}:{question['id']}:no")
            )
        
        elif question["type"] == "multiple_choice":
            for i, option in enumerate(question["options"]):
                keyboard.add(
                    InlineKeyboardButton(
                        text=option,
                        callback_data=f"answer:{symptom_id}:{question['id']}:option_{i}"
                    )
                )
        
        elif question["type"] == "pain_scale":
            # Шкала боли 1-10
            pain_buttons = []
            for i in range(1, 11):
                pain_buttons.append(
                    InlineKeyboardButton(
                        text=str(i),
                        callback_data=f"answer:{symptom_id}:{question['id']}:{i}"
                    )
                )
            
            # Добавляем кнопки по 5 в ряд
            for i in range(0, len(pain_buttons), 5):
                keyboard.row(*pain_buttons[i:i+5])
        
        elif question["type"] == "temperature":
            # Кнопки для температуры
            temp_ranges = [
                ("< 37°C", "normal"),
                ("37-38°C", "low_fever"),
                ("38-39°C", "fever"),
                ("39-40°C", "high_fever"),
                ("> 40°C", "critical_fever")
            ]
            
            for text, value in temp_ranges:
                keyboard.add(
                    InlineKeyboardButton(
                        text=text,
                        callback_data=f"answer:{symptom_id}:{question['id']}:{value}"
                    )
                )
        
        # Кнопки навигации
        keyboard.add(
            InlineKeyboardButton(text="⬅️ Назад", callback_data=f"back:{symptom_id}:{question_index}"),
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
        )
        
        return keyboard
    
    def get_feedback_keyboard(self, session_id: int) -> InlineKeyboardMarkup:
        """
        Клавиатура для обратной связи
        
        Args:
            session_id: ID сессии
            
        Returns:
            Клавиатура с вариантами обратной связи
        """
        keyboard = InlineKeyboardMarkup(row_width=2)
        
        for option in FEEDBACK_OPTIONS:
            keyboard.add(
                InlineKeyboardButton(
                    text=option,
                    callback_data=f"feedback:{session_id}:{option.lower().replace(' ', '_')}"
                )
            )
        
        keyboard.add(
            InlineKeyboardButton(text="🔄 Новый симптом", callback_data="new_symptom"),
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
        )
        
        return keyboard
    
    def get_emergency_keyboard(self) -> InlineKeyboardMarkup:
        """Клавиатура для экстренной ситуации"""
        keyboard = InlineKeyboardMarkup(row_width=1)
        
        keyboard.add(
            InlineKeyboardButton(
                text="🚨 НЕМЕДЛЕННО вызвать скорую",
                callback_data="emergency_call"
            ),
            InlineKeyboardButton(
                text="📞 Позвонить 103",
                url="tel:103"
            ),
            InlineKeyboardButton(
                text="📞 Позвонить 112",
                url="tel:112"
            ),
            InlineKeyboardButton(
                text="ℹ️ Инструкции",
                callback_data="emergency_instructions"
            )
        )
        
        return keyboard
    
    def get_recommendation_keyboard(self, risk_level: str) -> InlineKeyboardMarkup:
        """
        Клавиатура для рекомендаций
        
        Args:
            risk_level: Уровень риска
            
        Returns:
            Клавиатура с рекомендациями
        """
        keyboard = InlineKeyboardMarkup(row_width=2)
        
        if risk_level == "emergency":
            keyboard.add(
                InlineKeyboardButton(
                    text="🚨 ВЫЗВАТЬ СКОРУЮ",
                    callback_data="emergency_call"
                )
            )
            keyboard.add(
                InlineKeyboardButton(text="📞 103", url="tel:103"),
                InlineKeyboardButton(text="📞 112", url="tel:112")
            )
        
        elif risk_level == "urgent":
            keyboard.add(
                InlineKeyboardButton(
                    text="🏥 Записаться к врачу",
                    callback_data="find_doctor"
                )
            )
        
        # Общие кнопки
        keyboard.add(
            InlineKeyboardButton(text="📋 Инструкции", callback_data="instructions"),
            InlineKeyboardButton(text="🔄 Новый симптом", callback_data="new_symptom")
        )
        
        return keyboard
    
    def get_about_keyboard(self) -> InlineKeyboardMarkup:
        """Клавиатура для информации о боте"""
        keyboard = InlineKeyboardMarkup(row_width=2)
        
        keyboard.add(
            InlineKeyboardButton(text="📋 Дисклеймер", callback_data="disclaimer"),
            InlineKeyboardButton(text="🏥 Симптомы", callback_data="symptoms_list")
        )
        keyboard.add(
            InlineKeyboardButton(text="📞 Экстренные номера", callback_data="emergency_numbers"),
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
        )
        
        return keyboard
    
    def get_error_keyboard(self) -> InlineKeyboardMarkup:
        """Клавиатура для ошибок"""
        keyboard = InlineKeyboardMarkup(row_width=1)
        
        keyboard.add(
            InlineKeyboardButton(text="🔄 Попробовать снова", callback_data="retry"),
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
        )
        
        return keyboard
    
    def get_text_input_keyboard(self) -> ReplyKeyboardMarkup:
        """Клавиатура для ввода текста"""
        keyboard = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        
        keyboard.add(
            KeyboardButton("🏠 Главное меню"),
            KeyboardButton("🔄 Начать заново")
        )
        
        return keyboard
    
    def get_webapp_keyboard(self) -> InlineKeyboardMarkup:
        """Клавиатура для запуска Web App"""
        keyboard = InlineKeyboardMarkup(row_width=1)
        
        keyboard.add(
            InlineKeyboardButton(
                text="🏥 Открыть AI-триаж-ассистент",
                web_app={"url": "https://your-username.github.io/Triage-Assistant/webapp/"}
            ),
            InlineKeyboardButton(text="📱 Версия в чате", callback_data="chat_version"),
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
        )
        
        return keyboard

# Создаем глобальный экземпляр
keyboard_manager = KeyboardManager() 