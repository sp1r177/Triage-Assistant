"""
Основной файл Telegram бота для AI-триаж-ассистента
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config.settings import BOT_TOKEN, DISCLAIMERS, LOG_LEVEL, LOG_FORMAT
from bot.keyboards.keyboards import keyboard_manager
from bot.scenarios.triage_logic import triage_logic
from bot.database.database import db_manager
from bot.scenarios.symptoms import get_all_symptoms, get_symptom_by_id

# Настройка логирования
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format=LOG_FORMAT)
logger = logging.getLogger(__name__)

# Инициализация бота
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Состояния FSM
class TriageStates(StatesGroup):
    waiting_for_symptom = State()
    answering_questions = State()
    waiting_for_feedback = State()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    user_id = message.from_user.id
    
    # Создаем или получаем пользователя
    db_user_id = db_manager.get_or_create_user(user_id)
    
    # Логируем активность
    db_manager.log_security_event(db_user_id, "start_command", f"User {user_id} started bot")
    
    welcome_text = f"""
🏥 Добро пожаловать в AI-триаж-ассистент!

{DISCLAIMERS['main']}

Этот бот поможет вам определить, насколько серьезны ваши симптомы и что делать дальше.

Выберите действие:
"""
    
    await message.answer(
        welcome_text,
        reply_markup=keyboard_manager.get_main_menu_keyboard()
    )

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    """Обработчик команды /help"""
    help_text = f"""
📋 Помощь по использованию бота

{DISCLAIMERS['main']}

**Как использовать:**
1. Выберите симптом из списка
2. Ответьте на уточняющие вопросы
3. Получите рекомендацию и инструкции

**Доступные симптомы:**
"""
    
    symptoms = get_all_symptoms()
    for symptom_id, symptom_data in symptoms.items():
        help_text += f"• {symptom_data['name']} - {symptom_data['description']}\n"
    
    help_text += f"""

**Экстренные номера:**
• Россия: 103, 112
• Европа: 112
• США: 911

{DISCLAIMERS['short']}
"""
    
    await message.answer(help_text, reply_markup=keyboard_manager.get_about_keyboard())

@dp.callback_query(lambda c: c.data == "main_menu")
async def main_menu_handler(callback: types.CallbackQuery):
    """Обработчик главного меню"""
    await callback.message.edit_text(
        "🏠 Главное меню\n\nВыберите действие:",
        reply_markup=keyboard_manager.get_main_menu_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("symptom:"))
async def symptom_selected_handler(callback: types.CallbackQuery, state: FSMContext):
    """Обработчик выбора симптома"""
    symptom_id = callback.data.split(":")[1]
    user_id = callback.from_user.id
    
    # Проверяем ограничение скорости
    db_user_id = db_manager.get_or_create_user(user_id)
    if db_manager.is_user_rate_limited(db_user_id):
        await callback.answer("⚠️ Слишком много запросов. Попробуйте позже.", show_alert=True)
        return
    
    symptom = get_symptom_by_id(symptom_id)
    if not symptom:
        await callback.answer("❌ Ошибка: симптом не найден", show_alert=True)
        return
    
    # Сохраняем состояние
    await state.update_data(symptom_id=symptom_id, answers={}, question_index=0)
    await state.set_state(TriageStates.answering_questions)
    
    # Отправляем первый вопрос
    question = symptom["questions"][0]
    question_text = f"""
🔍 **{symptom['name']}**

{question['text']}

{DISCLAIMERS['short']}
"""
    
    await callback.message.edit_text(
        question_text,
        reply_markup=keyboard_manager.get_symptom_questions_keyboard(symptom_id, 0)
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("answer:"))
async def answer_handler(callback: types.CallbackQuery, state: FSMContext):
    """Обработчик ответов на вопросы"""
    data = callback.data.split(":")
    symptom_id = data[1]
    question_id = data[2]
    answer = data[3]
    
    user_data = await state.get_data()
    answers = user_data.get("answers", {})
    question_index = user_data.get("question_index", 0)
    
    # Сохраняем ответ
    answers[question_id] = answer
    
    symptom = get_symptom_by_id(symptom_id)
    if not symptom:
        await callback.answer("❌ Ошибка: симптом не найден", show_alert=True)
        return
    
    # Переходим к следующему вопросу
    question_index += 1
    
    if question_index < len(symptom["questions"]):
        # Есть еще вопросы
        await state.update_data(answers=answers, question_index=question_index)
        
        question = symptom["questions"][question_index]
        question_text = f"""
🔍 **{symptom['name']}** (вопрос {question_index + 1} из {len(symptom['questions'])})

{question['text']}

{DISCLAIMERS['short']}
"""
        
        await callback.message.edit_text(
            question_text,
            reply_markup=keyboard_manager.get_symptom_questions_keyboard(symptom_id, question_index)
        )
    else:
        # Все вопросы заданы, оцениваем симптом
        await evaluate_symptom_complete(callback, state, symptom_id, answers)
    
    await callback.answer()

async def evaluate_symptom_complete(callback: types.CallbackQuery, state: FSMContext, symptom_id: str, answers: dict):
    """Завершение оценки симптома"""
    user_id = callback.from_user.id
    db_user_id = db_manager.get_or_create_user(user_id)
    
    # Валидируем ответы
    validation = triage_logic.validate_answers(symptom_id, answers)
    if not validation["valid"]:
        await callback.message.edit_text(
            f"❌ Ошибка: {validation['error']}",
            reply_markup=keyboard_manager.get_error_keyboard()
        )
        return
    
    # Оцениваем симптом
    result = triage_logic.evaluate_symptom(symptom_id, answers)
    
    if result.get("error"):
        await callback.message.edit_text(
            f"❌ Ошибка: {result['message']}",
            reply_markup=keyboard_manager.get_error_keyboard()
        )
        return
    
    # Сохраняем сессию в БД
    session_id = db_manager.save_session(
        db_user_id, symptom_id, answers, 
        result["risk_level"], result["red_flags_found"], 
        result["recommendation"]
    )
    
    # Формируем ответ
    response_text = format_triage_result(result)
    
    # Выбираем клавиатуру в зависимости от уровня риска
    if result["risk_level"] == "emergency":
        keyboard = keyboard_manager.get_emergency_keyboard()
    else:
        keyboard = keyboard_manager.get_recommendation_keyboard(result["risk_level"])
    
    await callback.message.edit_text(response_text, reply_markup=keyboard)
    
    # Сохраняем session_id для обратной связи
    await state.update_data(session_id=session_id)
    await state.set_state(TriageStates.waiting_for_feedback)

def format_triage_result(result: dict) -> str:
    """Форматирование результата триажа"""
    symptom_name = result["symptom"]
    risk_level = result["risk_level"]
    recommendation = result["recommendation"]
    red_flags = result["red_flags_found"]
    
    # Определяем эмодзи для уровня риска
    risk_emojis = {
        "emergency": "🚨",
        "urgent": "⚠️", 
        "observe": "✅"
    }
    
    risk_emoji = risk_emojis.get(risk_level, "❓")
    
    text = f"""
{risk_emoji} **Результат оценки: {symptom_name}**

**Уровень риска:** {risk_level.upper()}
**Рекомендация:** {recommendation['action']}

**Причина:** {recommendation['reason']}

**Что делать {recommendation['time_frame']}:**
"""
    
    for instruction in recommendation['instructions']:
        text += f"• {instruction}\n"
    
    if red_flags:
        text += "\n**Найденные опасные признаки:**\n"
        for flag in red_flags:
            text += f"• {flag}\n"
    
    text += f"\n{DISCLAIMERS['final']}"
    
    return text

@dp.callback_query(lambda c: c.data == "emergency_call")
async def emergency_call_handler(callback: types.CallbackQuery):
    """Обработчик вызова скорой"""
    emergency_text = """
🚨 **ЭКСТРЕННАЯ СИТУАЦИЯ**

**НЕМЕДЛЕННО вызовите скорую помощь!**

**Телефоны:**
• 103 - Скорая помощь (Россия)
• 112 - Единая служба спасения

**Что делать до приезда скорой:**
• Обеспечьте покой пострадавшему
• Не давайте лекарства без назначения врача
• Следите за сознанием и дыханием
• Подготовьте документы и медицинскую карту

**Сообщите оператору:**
• Ваши симптомы
• Время начала симптомов
• Адрес и контактный телефон
• Хронические заболевания (если есть)

⚠️ **НЕ ЗАНИМАЙТЕСЬ САМОЛЕЧЕНИЕМ!**
"""
    
    await callback.message.edit_text(
        emergency_text,
        reply_markup=keyboard_manager.get_emergency_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("feedback:"))
async def feedback_handler(callback: types.CallbackQuery, state: FSMContext):
    """Обработчик обратной связи"""
    data = callback.data.split(":")
    session_id = int(data[1])
    feedback_type = data[2]
    
    # Сохраняем обратную связь
    db_manager.save_feedback(session_id, feedback_type)
    
    feedback_text = """
📝 Спасибо за обратную связь!

Ваше мнение поможет улучшить бота.

Выберите действие:
"""
    
    await callback.message.edit_text(
        feedback_text,
        reply_markup=keyboard_manager.get_main_menu_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "new_symptom")
async def new_symptom_handler(callback: types.CallbackQuery, state: FSMContext):
    """Обработчик нового симптома"""
    await state.clear()
    
    await callback.message.edit_text(
        "🔄 Оценка нового симптома\n\nВыберите симптом:",
        reply_markup=keyboard_manager.get_main_menu_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "about")
async def about_handler(callback: types.CallbackQuery):
    """Обработчик информации о боте"""
    about_text = f"""
ℹ️ **О AI-триаж-ассистенте**

Этот бот предназначен для первичной оценки симптомов и определения необходимости медицинской помощи.

**Возможности:**
• Оценка 10 основных симптомов
• Определение "красных флагов" (опасных признаков)
• Рекомендации по действиям
• Инструкции по первой помощи

**Важно помнить:**
{DISCLAIMERS['main']}

**Экстренные номера:**
• 103 - Скорая помощь (Россия)
• 112 - Единая служба спасения

**Разработчик:** Команда AI-триаж-ассистент
**Версия:** 1.0.0
"""
    
    await callback.message.edit_text(
        about_text,
        reply_markup=keyboard_manager.get_about_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "stats")
async def stats_handler(callback: types.CallbackQuery):
    """Обработчик статистики"""
    # Получаем статистику (анонимную)
    stats = db_manager.get_symptom_statistics(days=30)
    
    stats_text = """
📊 **Статистика использования (за 30 дней)**

**Популярные симптомы:**
"""
    
    symptom_stats = stats.get('symptom_stats', {})
    for symptom_id, risk_levels in symptom_stats.items():
        total = sum(risk_levels.values())
        stats_text += f"• {symptom_id}: {total} обращений\n"
    
    feedback_stats = stats.get('feedback_stats', {})
    if feedback_stats:
        stats_text += "\n**Обратная связь:**\n"
        for feedback_type, count in feedback_stats.items():
            stats_text += f"• {feedback_type}: {count}\n"
    
    stats_text += f"\n{DISCLAIMERS['short']}"
    
    await callback.message.edit_text(
        stats_text,
        reply_markup=keyboard_manager.get_main_menu_keyboard()
    )
    await callback.answer()

@dp.message()
async def handle_text(message: types.Message):
    """Обработчик текстовых сообщений"""
    text = message.text.lower()
    
    if text in ["помощь", "help", "справка"]:
        await cmd_help(message)
    elif text in ["начать", "start", "старт"]:
        await cmd_start(message)
    elif text in ["главное меню", "меню", "menu"]:
        await message.answer(
            "🏠 Главное меню\n\nВыберите действие:",
            reply_markup=keyboard_manager.get_main_menu_keyboard()
        )
    else:
        await message.answer(
            f"Не понимаю команду. Используйте /help для получения справки.\n\n{DISCLAIMERS['short']}",
            reply_markup=keyboard_manager.get_main_menu_keyboard()
        )

async def main():
    """Главная функция"""
    logger.info("Запуск AI-триаж-ассистента...")
    
    # Очищаем старые данные
    db_manager.cleanup_old_sessions()
    
    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Ошибка запуска бота: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main()) 