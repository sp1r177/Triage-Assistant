"""
Медицинские сценарии и симптомы для AI-триаж-ассистента
Основано на международных протоколах триажа и российских стандартах
"""

from typing import Dict, List, Any
from config.settings import MEDICAL_THRESHOLDS, TIME_FRAMES

# Основные симптомы с их медицинскими протоколами
SYMPTOMS = {
    "chest_pain": {
        "name": "Боль в груди",
        "description": "Оценка сердечно-сосудистых рисков",
        "questions": [
            {
                "id": "q1",
                "text": "Есть ли одышка или затрудненное дыхание?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q2", 
                "text": "Боль отдает в левую руку, плечо, челюсть или спину?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Сопровождается ли боль потливостью, тошнотой или головокружением?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q4",
                "text": "Была ли потеря сознания?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q5",
                "text": "Как бы вы оценили интенсивность боли по шкале от 1 до 10?",
                "type": "pain_scale",
                "critical": False
            },
            {
                "id": "q6",
                "text": "Боль возникла внезапно или постепенно?",
                "type": "multiple_choice",
                "options": ["Внезапно", "Постепенно", "Не помню"],
                "critical": False
            }
        ],
        "red_flags": ["q1_yes", "q2_yes", "q3_yes", "q4_yes", "q5_8+", "q6_sudden"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Высокий риск сердечно-сосудистого события",
                "instructions": [
                    "Позвоните 103 или 112",
                    "Примите полусидячее положение",
                    "Обеспечьте доступ свежего воздуха",
                    "Не принимайте лекарства без назначения врача"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к врачу в течение 2 часов",
                "reason": "Умеренный риск, требуется обследование",
                "instructions": [
                    "Запишитесь к кардиологу или терапевту",
                    "Избегайте физических нагрузок",
                    "Следите за артериальным давлением"
                ],
                "time_frame": TIME_FRAMES['urgent']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Низкий риск, но требуется контроль",
                "instructions": [
                    "При ухудшении состояния немедленно к врачу",
                    "Избегайте стрессов и физических нагрузок",
                    "Ведите дневник симптомов"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    },

    "high_fever": {
        "name": "Высокая температура",
        "description": "Оценка инфекционных заболеваний",
        "questions": [
            {
                "id": "q1",
                "text": "Какая у вас температура?",
                "type": "temperature",
                "critical": True
            },
            {
                "id": "q2",
                "text": "Есть ли сыпь на теле?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Были ли судороги?",
                "type": "yes_no", 
                "critical": True
            },
            {
                "id": "q4",
                "text": "Есть ли спутанность сознания или бред?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q5",
                "text": "Есть ли ригидность затылочных мышц (не можете наклонить голову к груди)?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q6",
                "text": "Как давно держится температура?",
                "type": "multiple_choice",
                "options": ["Менее 24 часов", "1-3 дня", "Более 3 дней"],
                "critical": False
            }
        ],
        "red_flags": ["q1_40+", "q2_yes", "q3_yes", "q4_yes", "q5_yes"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Критическая температура или признаки менингита",
                "instructions": [
                    "Позвоните 103 или 112",
                    "Обеспечьте прохладу (обтирание водой)",
                    "Не давайте жаропонижающие без назначения",
                    "Следите за сознанием"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к врачу в течение 24 часов",
                "reason": "Высокая температура требует обследования",
                "instructions": [
                    "Запишитесь к терапевту или инфекционисту",
                    "Пейте больше жидкости",
                    "Следите за температурой каждые 2 часа"
                ],
                "time_frame": TIME_FRAMES['soon']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Умеренная температура, возможно ОРВИ",
                "instructions": [
                    "При повышении температуры выше 39°C - к врачу",
                    "При появлении сыпи - немедленно к врачу",
                    "Пейте больше жидкости, отдыхайте"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    },

    "headache": {
        "name": "Головная боль",
        "description": "Оценка неврологических симптомов",
        "questions": [
            {
                "id": "q1",
                "text": "Головная боль возникла внезапно и очень сильная?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q2",
                "text": "Сопровождается ли боль тошнотой, рвотой?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Есть ли нарушения зрения, речи или координации?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q4",
                "text": "Была ли травма головы в последние 24 часа?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q5",
                "text": "Как бы вы оценили интенсивность боли по шкале от 1 до 10?",
                "type": "pain_scale",
                "critical": False
            },
            {
                "id": "q6",
                "text": "Где локализуется боль?",
                "type": "multiple_choice",
                "options": ["Вся голова", "Лоб", "Затылок", "Виски", "Одна сторона"],
                "critical": False
            }
        ],
        "red_flags": ["q1_yes", "q2_yes", "q3_yes", "q4_yes", "q5_8+"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Возможное кровоизлияние в мозг или травма",
                "instructions": [
                    "Позвоните 103 или 112",
                    "Не принимайте обезболивающие",
                    "Обеспечьте покой",
                    "Следите за сознанием"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к врачу в течение 24 часов",
                "reason": "Сильная головная боль требует обследования",
                "instructions": [
                    "Запишитесь к неврологу или терапевту",
                    "Избегайте яркого света и громких звуков",
                    "Ведите дневник головных болей"
                ],
                "time_frame": TIME_FRAMES['soon']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Умеренная головная боль",
                "instructions": [
                    "При усилении боли - к врачу",
                    "Избегайте стрессов и недосыпания",
                    "Проветривайте помещение"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    },

    "shortness_of_breath": {
        "name": "Одышка",
        "description": "Оценка дыхательной недостаточности",
        "questions": [
            {
                "id": "q1",
                "text": "Одышка возникла внезапно?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q2",
                "text": "Есть ли боль в груди при дыхании?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Есть ли синюшность губ или ногтей?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q4",
                "text": "Можете ли вы говорить полными предложениями?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q5",
                "text": "Одышка усиливается в положении лежа?",
                "type": "yes_no",
                "critical": False
            },
            {
                "id": "q6",
                "text": "Есть ли кашель или мокрота?",
                "type": "yes_no",
                "critical": False
            }
        ],
        "red_flags": ["q1_yes", "q2_yes", "q3_yes", "q4_no"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Признаки острой дыхательной недостаточности",
                "instructions": [
                    "Позвоните 103 или 112",
                    "Примите полусидячее положение",
                    "Обеспечьте доступ свежего воздуха",
                    "Не ложитесь на спину"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к врачу в течение 2 часов",
                "reason": "Умеренная одышка требует обследования",
                "instructions": [
                    "Запишитесь к пульмонологу или терапевту",
                    "Избегайте физических нагрузок",
                    "Следите за частотой дыхания"
                ],
                "time_frame": TIME_FRAMES['urgent']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Легкая одышка",
                "instructions": [
                    "При усилении одышки - к врачу",
                    "Избегайте аллергенов",
                    "Проветривайте помещение"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    },

    "trauma": {
        "name": "Травма",
        "description": "Оценка механических повреждений",
        "questions": [
            {
                "id": "q1",
                "text": "Есть ли сильное кровотечение?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q2",
                "text": "Есть ли деформация конечности или сустава?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Есть ли нарушение сознания после травмы?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q4",
                "text": "Есть ли онемение или покалывание в травмированной области?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q5",
                "text": "Как бы вы оценили боль по шкале от 1 до 10?",
                "type": "pain_scale",
                "critical": False
            },
            {
                "id": "q6",
                "text": "Какая часть тела травмирована?",
                "type": "multiple_choice",
                "options": ["Голова/шея", "Грудь/живот", "Спина", "Конечности", "Другое"],
                "critical": False
            }
        ],
        "red_flags": ["q1_yes", "q2_yes", "q3_yes", "q4_yes", "q5_8+", "q6_head_neck", "q6_chest_abdomen", "q6_back"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Тяжелая травма с кровотечением или повреждением жизненно важных органов",
                "instructions": [
                    "Позвоните 103 или 112",
                    "При кровотечении - наложите давящую повязку",
                    "Не двигайте пострадавшего при травме позвоночника",
                    "Обеспечьте покой"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к травматологу в течение 2 часов",
                "reason": "Умеренная травма требует рентгенологического обследования",
                "instructions": [
                    "Запишитесь к травматологу",
                    "Приложите холод к месту травмы",
                    "Не нагружайте травмированную область"
                ],
                "time_frame": TIME_FRAMES['urgent']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Легкая травма",
                "instructions": [
                    "При усилении боли или отека - к врачу",
                    "Приложите холод в первые 24 часа",
                    "Обеспечьте покой травмированной области"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    },

    "vomiting": {
        "name": "Рвота",
        "description": "Оценка желудочно-кишечных проблем",
        "questions": [
            {
                "id": "q1",
                "text": "Есть ли кровь в рвоте?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q2",
                "text": "Есть ли сильная боль в животе?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Есть ли признаки обезвоживания (сухость во рту, редкое мочеиспускание)?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q4",
                "text": "Рвота продолжается более 24 часов?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q5",
                "text": "Есть ли высокая температура?",
                "type": "yes_no",
                "critical": False
            },
            {
                "id": "q6",
                "text": "Была ли травма живота?",
                "type": "yes_no",
                "critical": True
            }
        ],
        "red_flags": ["q1_yes", "q2_yes", "q3_yes", "q4_yes", "q6_yes"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Признаки острого живота или кровотечения",
                "instructions": [
                    "Позвоните 103 или 112",
                    "Не принимайте пищу и лекарства",
                    "При кровотечении - лечь на бок",
                    "Следите за сознанием"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к врачу в течение 24 часов",
                "reason": "Длительная рвота требует обследования",
                "instructions": [
                    "Запишитесь к гастроэнтерологу или терапевту",
                    "Пейте небольшими глотками воду",
                    "Избегайте жирной и острой пищи"
                ],
                "time_frame": TIME_FRAMES['soon']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Легкая рвота, возможно пищевое отравление",
                "instructions": [
                    "При ухудшении состояния - к врачу",
                    "Пейте больше жидкости",
                    "Начните с легкой пищи (сухари, рис)"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    },

    "abdominal_pain": {
        "name": "Боль в животе",
        "description": "Оценка острых состояний брюшной полости",
        "questions": [
            {
                "id": "q1",
                "text": "Боль очень сильная и возникла внезапно?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q2",
                "text": "Есть ли кровь в стуле или рвоте?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Живот твердый и болезненный при прикосновении?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q4",
                "text": "Есть ли высокая температура?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q5",
                "text": "Как бы вы оценили боль по шкале от 1 до 10?",
                "type": "pain_scale",
                "critical": False
            },
            {
                "id": "q6",
                "text": "Где локализуется боль?",
                "type": "multiple_choice",
                "options": ["Правая нижняя часть", "Левая нижняя часть", "Верх живота", "Весь живот", "Другое"],
                "critical": False
            }
        ],
        "red_flags": ["q1_yes", "q2_yes", "q3_yes", "q4_yes", "q5_8+"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Признаки острого живота или внутреннего кровотечения",
                "instructions": [
                    "Позвоните 103 или 112",
                    "Не принимайте пищу и лекарства",
                    "Не прикладывайте тепло к животу",
                    "Следите за сознанием"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к врачу в течение 2 часов",
                "reason": "Сильная боль в животе требует обследования",
                "instructions": [
                    "Запишитесь к хирургу или гастроэнтерологу",
                    "Не принимайте обезболивающие",
                    "Следите за температурой"
                ],
                "time_frame": TIME_FRAMES['urgent']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Умеренная боль в животе",
                "instructions": [
                    "При усилении боли - к врачу",
                    "Избегайте жирной и острой пищи",
                    "Следите за стулом"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    },

    "loss_of_consciousness": {
        "name": "Потеря сознания",
        "description": "Оценка неврологических нарушений",
        "questions": [
            {
                "id": "q1",
                "text": "Потеря сознания была кратковременной (менее 1 минуты)?",
                "type": "yes_no",
                "critical": False
            },
            {
                "id": "q2",
                "text": "Была ли травма головы перед потерей сознания?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Есть ли судороги?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q4",
                "text": "Есть ли нарушения речи или координации после восстановления сознания?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q5",
                "text": "Была ли боль в груди перед потерей сознания?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q6",
                "text": "Есть ли хронические заболевания (диабет, эпилепсия)?",
                "type": "yes_no",
                "critical": False
            }
        ],
        "red_flags": ["q2_yes", "q3_yes", "q4_yes", "q5_yes"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Потеря сознания с травмой или неврологическими нарушениями",
                "instructions": [
                    "Позвоните 103 или 112",
                    "Не давайте пищу и воду",
                    "Обеспечьте проходимость дыхательных путей",
                    "Следите за дыханием и пульсом"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к врачу в течение 2 часов",
                "reason": "Потеря сознания требует неврологического обследования",
                "instructions": [
                    "Запишитесь к неврологу",
                    "Не садитесь за руль",
                    "Следите за повторными эпизодами"
                ],
                "time_frame": TIME_FRAMES['urgent']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Кратковременная потеря сознания без осложнений",
                "instructions": [
                    "При повторной потере сознания - к врачу",
                    "Избегайте ситуаций, которые могут вызвать обморок",
                    "Следите за артериальным давлением"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    },

    "allergy": {
        "name": "Аллергия",
        "description": "Оценка аллергических реакций",
        "questions": [
            {
                "id": "q1",
                "text": "Есть ли затрудненное дыхание или отек горла?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q2",
                "text": "Есть ли отек лица, губ, языка?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Есть ли сыпь по всему телу?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q4",
                "text": "Есть ли головокружение или потеря сознания?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q5",
                "text": "Реакция возникла после приема пищи или лекарства?",
                "type": "yes_no",
                "critical": False
            },
            {
                "id": "q6",
                "text": "Есть ли у вас аллергия на что-либо?",
                "type": "yes_no",
                "critical": False
            }
        ],
        "red_flags": ["q1_yes", "q2_yes", "q3_yes", "q4_yes"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Признаки анафилактического шока",
                "instructions": [
                    "Позвоните 103 или 112",
                    "Если есть автоинжектор адреналина - используйте его",
                    "Примите полусидячее положение",
                    "Удалите аллерген, если возможно"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к врачу в течение 2 часов",
                "reason": "Умеренная аллергическая реакция",
                "instructions": [
                    "Запишитесь к аллергологу",
                    "Примите антигистаминный препарат",
                    "Избегайте контакта с аллергеном"
                ],
                "time_frame": TIME_FRAMES['urgent']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Легкая аллергическая реакция",
                "instructions": [
                    "При ухудшении состояния - к врачу",
                    "Избегайте контакта с аллергеном",
                    "Ведите дневник аллергических реакций"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    },

    "weakness": {
        "name": "Слабость",
        "description": "Оценка общих симптомов",
        "questions": [
            {
                "id": "q1",
                "text": "Слабость настолько сильная, что вы не можете встать?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q2",
                "text": "Есть ли нарушения речи или координации?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q3",
                "text": "Есть ли односторонняя слабость (только в одной руке/ноге)?",
                "type": "yes_no",
                "critical": True
            },
            {
                "id": "q4",
                "text": "Есть ли высокая температура?",
                "type": "yes_no",
                "critical": False
            },
            {
                "id": "q5",
                "text": "Слабость возникла внезапно или постепенно?",
                "type": "multiple_choice",
                "options": ["Внезапно", "Постепенно", "Не помню"],
                "critical": False
            },
            {
                "id": "q6",
                "text": "Есть ли хронические заболевания?",
                "type": "yes_no",
                "critical": False
            }
        ],
        "red_flags": ["q1_yes", "q2_yes", "q3_yes"],
        "recommendations": {
            "emergency": {
                "action": "НЕМЕДЛЕННО вызвать скорую помощь",
                "reason": "Признаки инсульта или тяжелого состояния",
                "instructions": [
                    "Позвоните 103 или 112",
                    "Не давайте пищу и воду",
                    "Следите за сознанием",
                    "Запомните время начала симптомов"
                ],
                "time_frame": TIME_FRAMES['emergency']
            },
            "urgent": {
                "action": "Обратиться к врачу в течение 24 часов",
                "reason": "Выраженная слабость требует обследования",
                "instructions": [
                    "Запишитесь к терапевту или неврологу",
                    "Избегайте физических нагрузок",
                    "Следите за артериальным давлением"
                ],
                "time_frame": TIME_FRAMES['soon']
            },
            "observe": {
                "action": "Наблюдать за состоянием",
                "reason": "Умеренная слабость",
                "instructions": [
                    "При усилении слабости - к врачу",
                    "Обеспечьте полноценный отдых",
                    "Следите за питанием и питьевым режимом"
                ],
                "time_frame": TIME_FRAMES['routine']
            }
        }
    }
}

def get_symptom_by_id(symptom_id: str) -> Dict[str, Any]:
    """Получить симптом по ID"""
    return SYMPTOMS.get(symptom_id, {})

def get_all_symptoms() -> Dict[str, Any]:
    """Получить все симптомы"""
    return SYMPTOMS

def get_symptom_names() -> List[str]:
    """Получить список названий симптомов"""
    return [symptom["name"] for symptom in SYMPTOMS.values()]

def get_red_flags_for_symptom(symptom_id: str) -> List[str]:
    """Получить красные флаги для симптома"""
    symptom = get_symptom_by_id(symptom_id)
    return symptom.get("red_flags", [])

def get_recommendations_for_symptom(symptom_id: str) -> Dict[str, Any]:
    """Получить рекомендации для симптома"""
    symptom = get_symptom_by_id(symptom_id)
    return symptom.get("recommendations", {}) 