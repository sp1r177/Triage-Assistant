"""
Логика триажа для AI-триаж-ассистента
Основано на медицинских протоколах и алгоритмах принятия решений
"""

from typing import Dict, List, Any, Optional
from bot.scenarios.symptoms import get_symptom_by_id, get_red_flags_for_symptom
from config.settings import MEDICAL_THRESHOLDS, DISCLAIMERS

class TriageLogic:
    """Класс для логики триажа и принятия медицинских решений"""
    
    def __init__(self):
        self.emergency_numbers = {
            'russia': '103',
            'europe': '112',
            'usa': '911'
        }
    
    def evaluate_symptom(self, symptom_id: str, answers: Dict[str, Any]) -> Dict[str, Any]:
        """
        Оценить симптом на основе ответов пользователя
        
        Args:
            symptom_id: ID симптома
            answers: Словарь с ответами на вопросы
            
        Returns:
            Словарь с результатом оценки
        """
        symptom = get_symptom_by_id(symptom_id)
        if not symptom:
            return self._create_error_result("Неизвестный симптом")
        
        # Проверяем красные флаги
        red_flags = self._check_red_flags(symptom_id, answers)
        
        # Определяем уровень риска
        risk_level = self._determine_risk_level(red_flags, symptom, answers)
        
        # Получаем рекомендации
        recommendation = self._get_recommendation(symptom, risk_level)
        
        # Формируем результат
        result = {
            "symptom": symptom["name"],
            "risk_level": risk_level,
            "red_flags_found": red_flags,
            "recommendation": recommendation,
            "disclaimer": DISCLAIMERS['main'],
            "emergency_numbers": self.emergency_numbers,
            "timestamp": self._get_timestamp()
        }
        
        return result
    
    def _check_red_flags(self, symptom_id: str, answers: Dict[str, Any]) -> List[str]:
        """
        Проверить наличие красных флагов
        
        Args:
            symptom_id: ID симптома
            answers: Ответы пользователя
            
        Returns:
            Список найденных красных флагов
        """
        red_flags = get_red_flags_for_symptom(symptom_id)
        found_flags = []
        
        for flag in red_flags:
            if self._evaluate_red_flag(flag, answers):
                found_flags.append(flag)
        
        return found_flags
    
    def _evaluate_red_flag(self, flag: str, answers: Dict[str, Any]) -> bool:
        """
        Оценить конкретный красный флаг
        
        Args:
            flag: Красный флаг (например, "q1_yes", "q5_8+")
            answers: Ответы пользователя
            
        Returns:
            True если флаг активен
        """
        if "_" not in flag:
            return False
        
        question_id, condition = flag.split("_", 1)
        
        if question_id not in answers:
            return False
        
        answer = answers[question_id]
        
        # Обработка различных типов условий
        if condition == "yes":
            return answer == "yes" or answer == "да" or answer is True
        
        elif condition == "no":
            return answer == "no" or answer == "нет" or answer is False
        
        elif condition.endswith("+"):
            # Для числовых значений (например, "8+")
            try:
                threshold = int(condition[:-1])
                return self._parse_numeric_answer(answer) >= threshold
            except ValueError:
                return False
        
        elif condition.startswith("temp_"):
            # Для температуры (например, "temp_40+")
            try:
                temp_threshold = float(condition.split("_")[1].replace("+", ""))
                return self._parse_temperature(answer) >= temp_threshold
            except (ValueError, IndexError):
                return False
        
        elif condition in ["sudden", "head_neck", "chest_abdomen", "back"]:
            # Для множественного выбора
            return answer == condition or answer.lower() == condition
        
        return False
    
    def _parse_numeric_answer(self, answer: Any) -> int:
        """Парсить числовой ответ"""
        try:
            if isinstance(answer, str):
                # Извлекаем число из строки
                import re
                numbers = re.findall(r'\d+', answer)
                if numbers:
                    return int(numbers[0])
            return int(answer)
        except (ValueError, TypeError):
            return 0
    
    def _parse_temperature(self, answer: Any) -> float:
        """Парсить температуру"""
        try:
            if isinstance(answer, str):
                import re
                # Ищем температуру в формате XX.X или XX
                temp_match = re.search(r'(\d+(?:\.\d+)?)', answer)
                if temp_match:
                    return float(temp_match.group(1))
            return float(answer)
        except (ValueError, TypeError):
            return 0.0
    
    def _determine_risk_level(self, red_flags: List[str], symptom: Dict[str, Any], answers: Dict[str, Any]) -> str:
        """
        Определить уровень риска
        
        Args:
            red_flags: Список найденных красных флагов
            symptom: Информация о симптоме
            answers: Ответы пользователя
            
        Returns:
            Уровень риска: "emergency", "urgent", "observe"
        """
        # Если есть критические красные флаги - экстренная ситуация
        if red_flags:
            return "emergency"
        
        # Проверяем специальные случаи для каждого симптома
        symptom_id = symptom.get("id", "")
        
        if symptom_id == "high_fever":
            return self._evaluate_fever_risk(answers)
        elif symptom_id == "chest_pain":
            return self._evaluate_chest_pain_risk(answers)
        elif symptom_id == "trauma":
            return self._evaluate_trauma_risk(answers)
        elif symptom_id == "abdominal_pain":
            return self._evaluate_abdominal_pain_risk(answers)
        
        # По умолчанию - умеренный риск
        return "urgent"
    
    def _evaluate_fever_risk(self, answers: Dict[str, Any]) -> str:
        """Оценить риск при высокой температуре"""
        temp = self._parse_temperature(answers.get("q1", 0))
        
        if temp >= MEDICAL_THRESHOLDS['critical_fever']:
            return "emergency"
        elif temp >= MEDICAL_THRESHOLDS['high_fever']:
            return "urgent"
        else:
            return "observe"
    
    def _evaluate_chest_pain_risk(self, answers: Dict[str, Any]) -> str:
        """Оценить риск при боли в груди"""
        pain_level = self._parse_numeric_answer(answers.get("q5", 0))
        
        if pain_level >= MEDICAL_THRESHOLDS['severe_pain']:
            return "urgent"
        else:
            return "observe"
    
    def _evaluate_trauma_risk(self, answers: Dict[str, Any]) -> str:
        """Оценить риск при травме"""
        pain_level = self._parse_numeric_answer(answers.get("q5", 0))
        body_part = answers.get("q6", "")
        
        # Травмы головы, груди, живота, спины - срочно к врачу
        if body_part in ["head_neck", "chest_abdomen", "back"]:
            return "urgent"
        elif pain_level >= MEDICAL_THRESHOLDS['severe_pain']:
            return "urgent"
        else:
            return "observe"
    
    def _evaluate_abdominal_pain_risk(self, answers: Dict[str, Any]) -> str:
        """Оценить риск при боли в животе"""
        pain_level = self._parse_numeric_answer(answers.get("q5", 0))
        
        if pain_level >= MEDICAL_THRESHOLDS['severe_pain']:
            return "urgent"
        else:
            return "observe"
    
    def _get_recommendation(self, symptom: Dict[str, Any], risk_level: str) -> Dict[str, Any]:
        """
        Получить рекомендацию на основе уровня риска
        
        Args:
            symptom: Информация о симптоме
            risk_level: Уровень риска
            
        Returns:
            Словарь с рекомендацией
        """
        recommendations = symptom.get("recommendations", {})
        recommendation = recommendations.get(risk_level, {})
        
        if not recommendation:
            # Дефолтная рекомендация
            return {
                "action": "Обратиться к врачу",
                "reason": "Требуется медицинская консультация",
                "instructions": [
                    "Запишитесь к терапевту",
                    "Следите за состоянием",
                    "При ухудшении - немедленно к врачу"
                ],
                "time_frame": "в течение 24 часов"
            }
        
        return recommendation
    
    def _create_error_result(self, error_message: str) -> Dict[str, Any]:
        """Создать результат с ошибкой"""
        return {
            "error": True,
            "message": error_message,
            "disclaimer": DISCLAIMERS['main'],
            "recommendation": {
                "action": "Обратиться к врачу",
                "reason": "Требуется медицинская консультация",
                "instructions": [
                    "Запишитесь к терапевту",
                    "Опишите ваши симптомы врачу"
                ],
                "time_frame": "в течение 24 часов"
            }
        }
    
    def _get_timestamp(self) -> str:
        """Получить текущее время"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def validate_answers(self, symptom_id: str, answers: Dict[str, Any]) -> Dict[str, Any]:
        """
        Валидировать ответы пользователя
        
        Args:
            symptom_id: ID симптома
            answers: Ответы пользователя
            
        Returns:
            Результат валидации
        """
        symptom = get_symptom_by_id(symptom_id)
        if not symptom:
            return {"valid": False, "error": "Неизвестный симптом"}
        
        questions = symptom.get("questions", [])
        required_questions = [q for q in questions if q.get("critical", False)]
        
        missing_questions = []
        for question in required_questions:
            if question["id"] not in answers:
                missing_questions.append(question["id"])
        
        if missing_questions:
            return {
                "valid": False,
                "error": f"Отсутствуют ответы на критические вопросы: {', '.join(missing_questions)}"
            }
        
        return {"valid": True}
    
    def get_emergency_instructions(self, symptom_id: str) -> List[str]:
        """
        Получить инструкции для экстренной ситуации
        
        Args:
            symptom_id: ID симптома
            
        Returns:
            Список инструкций
        """
        base_instructions = [
            f"Позвоните {self.emergency_numbers['russia']} или {self.emergency_numbers['europe']}",
            "Сообщите оператору ваши симптомы",
            "Следуйте инструкциям оператора",
            "Не принимайте лекарства без назначения врача"
        ]
        
        # Специфичные инструкции для разных симптомов
        specific_instructions = {
            "chest_pain": [
                "Примите полусидячее положение",
                "Обеспечьте доступ свежего воздуха",
                "Не двигайтесь резко"
            ],
            "high_fever": [
                "Обеспечьте прохладу (обтирание водой)",
                "Не давайте жаропонижающие без назначения",
                "Следите за сознанием"
            ],
            "trauma": [
                "При кровотечении - наложите давящую повязку",
                "Не двигайте пострадавшего при травме позвоночника",
                "Обеспечьте покой"
            ],
            "loss_of_consciousness": [
                "Не давайте пищу и воду",
                "Обеспечьте проходимость дыхательных путей",
                "Следите за дыханием и пульсом"
            ]
        }
        
        symptom_instructions = specific_instructions.get(symptom_id, [])
        return base_instructions + symptom_instructions

# Создаем экземпляр для использования
triage_logic = TriageLogic() 