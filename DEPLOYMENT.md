# Инструкции по развертыванию AI-триаж-ассистента

## 🚀 Быстрое развертывание

### 1. Подготовка Telegram бота

1. **Создайте бота через @BotFather:**
   ```
   /newbot
   ```
   - Введите имя бота: `AI-триаж-ассистент`
   - Введите username: `your_triage_bot`
   - Получите токен бота

2. **Настройте Web App:**
   ```
   /setmenubutton
   ```
   - Выберите вашего бота
   - Введите текст кнопки: `🏥 Оценить симптомы`
   - Введите URL: `https://your-username.github.io/Triage-Assistant/webapp/`

### 2. Настройка GitHub Pages

1. **Включите GitHub Pages:**
   - Перейдите в Settings → Pages
   - Source: Deploy from a branch
   - Branch: gh-pages
   - Folder: / (root)

2. **Настройте Actions:**
   - Перейдите в Settings → Actions → General
   - Включите "Allow GitHub Actions to create and approve pull requests"

### 3. Настройка окружения

1. **Создайте файл `.env`:**
   ```env
   BOT_TOKEN=your_telegram_bot_token_here
   WEBAPP_URL=https://your-username.github.io/Triage-Assistant/webapp/
   ```

2. **Обновите URL в файлах:**
   - `config/settings.py` - строка 12
   - `bot/keyboards/keyboards.py` - строки 15 и 200
   - `webapp/script.js` - строка 15

### 4. Развертывание бота

#### Вариант A: Локальный запуск

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск бота
python bot/main.py
```

#### Вариант B: Развертывание на сервере

1. **Подготовьте VPS (Ubuntu 20.04+):**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip git nginx
   ```

2. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com/your-username/Triage-Assistant.git
   cd Triage-Assistant
   ```

3. **Настройте окружение:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Создайте systemd сервис:**
   ```bash
   sudo nano /etc/systemd/system/triage-bot.service
   ```

   Содержимое файла:
   ```ini
   [Unit]
   Description=AI Triage Assistant Bot
   After=network.target

   [Service]
   Type=simple
   User=ubuntu
   WorkingDirectory=/home/ubuntu/Triage-Assistant
   Environment=PATH=/home/ubuntu/Triage-Assistant/venv/bin
   ExecStart=/home/ubuntu/Triage-Assistant/venv/bin/python bot/main.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```

5. **Запустите сервис:**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable triage-bot
   sudo systemctl start triage-bot
   sudo systemctl status triage-bot
   ```

#### Вариант C: Развертывание на Render

1. **Создайте аккаунт на [Render.com](https://render.com)**

2. **Создайте новый Web Service**

3. **Настройте репозиторий:**
   - Connect your GitHub repository
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python bot/main.py`

4. **Добавьте переменные окружения:**
   - `BOT_TOKEN`: ваш токен бота
   - `WEBAPP_URL`: URL вашего Web App

### 5. Настройка Web App

1. **Обновите URL в Web App:**
   - Откройте `webapp/script.js`
   - Замените `your-username` на ваше имя пользователя GitHub

2. **Проверьте развертывание:**
   - Перейдите на `https://your-username.github.io/Triage-Assistant/webapp/`
   - Убедитесь, что Web App загружается корректно

### 6. Тестирование

1. **Проверьте бота:**
   - Найдите вашего бота в Telegram
   - Отправьте `/start`
   - Проверьте кнопку Web App

2. **Протестируйте сценарии:**
   - Выберите разные симптомы
   - Проверьте логику вопросов
   - Убедитесь в корректности рекомендаций

## 🔧 Конфигурация

### Настройка симптомов

Для добавления нового симптома отредактируйте `bot/scenarios/symptoms.py`:

```python
"new_symptom": {
    "name": "Новый симптом",
    "description": "Описание симптома",
    "questions": [
        {
            "id": "q1",
            "text": "Вопрос?",
            "type": "yes_no",
            "critical": True
        }
    ],
    "red_flags": ["q1_yes"],
    "recommendations": {
        "emergency": {
            "action": "Вызвать скорую",
            "reason": "Причина",
            "instructions": ["Инструкция 1", "Инструкция 2"],
            "time_frame": "немедленно"
        }
    }
}
```

### Настройка базы данных

База данных создается автоматически при первом запуске. Для очистки:

```bash
rm database/triage.db
```

### Логирование

Логи сохраняются в:
- `logs/bot.log` - логи бота
- `database/triage.db` - данные пользователей и сессий

## 🛡️ Безопасность

### Рекомендации по безопасности:

1. **Храните токен бота в секрете:**
   - Никогда не коммитьте `.env` файл
   - Используйте переменные окружения на сервере

2. **Ограничьте доступ к базе данных:**
   ```bash
   chmod 600 database/triage.db
   ```

3. **Настройте файрвол:**
   ```bash
   sudo ufw allow 22
   sudo ufw allow 80
   sudo ufw allow 443
   sudo ufw enable
   ```

4. **Регулярные обновления:**
   ```bash
   sudo apt update && sudo apt upgrade
   ```

## 📊 Мониторинг

### Проверка статуса бота:

```bash
# Локальный запуск
ps aux | grep python

# Systemd сервис
sudo systemctl status triage-bot

# Логи
sudo journalctl -u triage-bot -f
```

### Статистика использования:

```python
# В Python консоли
from bot.database.database import db_manager
stats = db_manager.get_symptom_statistics(days=30)
print(stats)
```

## 🔄 Обновления

### Обновление кода:

```bash
git pull origin main
pip install -r requirements.txt
sudo systemctl restart triage-bot
```

### Обновление Web App:

Web App обновляется автоматически через GitHub Actions при пуше в main ветку.

## 🆘 Устранение неполадок

### Бот не отвечает:

1. Проверьте токен бота
2. Проверьте логи: `tail -f logs/bot.log`
3. Проверьте статус сервиса: `sudo systemctl status triage-bot`

### Web App не загружается:

1. Проверьте настройки GitHub Pages
2. Проверьте URL в настройках бота
3. Проверьте консоль браузера на ошибки

### Ошибки базы данных:

1. Проверьте права доступа к файлу БД
2. Пересоздайте БД: `rm database/triage.db`
3. Проверьте свободное место на диске

## 📞 Поддержка

При возникновении проблем:

1. Проверьте логи и документацию
2. Создайте Issue в GitHub
3. Опишите проблему подробно с логами

---

**⚠️ Важно:** Этот бот предназначен только для информационных целей и не заменяет медицинскую помощь! 