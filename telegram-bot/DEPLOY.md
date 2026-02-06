# Деплой бота на хостинг 24/7

## Вариант 1: Render.com (БЕСПЛАТНО, рекомендуется)

### Шаги:

1. **Создай аккаунт на Render.com**
   - Перейди на https://render.com
   - Зарегистрируйся через GitHub

2. **Загрузи код на GitHub**
   - Создай репозиторий на GitHub
   - Загрузи папку `telegram-bot` в репозиторий

3. **Создай Web Service для API**
   - В Render нажми "New +" → "Web Service"
   - Подключи свой GitHub репозиторий
   - Настройки:
     - Name: `hydradlc-api`
     - Root Directory: `telegram-bot`
     - Build Command: `pip install -r requirements.txt`
     - Start Command: `python api_server.py`
   - Нажми "Create Web Service"

4. **Создай Background Worker для бота**
   - Нажми "New +" → "Background Worker"
   - Подключи тот же репозиторий
   - Настройки:
     - Name: `hydradlc-bot`
     - Root Directory: `telegram-bot`
     - Build Command: `pip install -r requirements.txt`
     - Start Command: `python bot.py`
   - В Environment Variables добавь:
     - `BOT_TOKEN` = `7748376884:AAGiXxUYBVghshHuzuYEml_np-kWIF8IeE0`
     - `ADMIN_ID` = `8290970417`
   - Нажми "Create Background Worker"

5. **Обнови URL API в Java коде**
   - После создания Web Service, Render даст тебе URL типа `https://hydradlc-api.onrender.com`
   - Открой `src/main/java/fun/hydradlc/utils/client/license/LicenseManager.java`
   - Замени `http://localhost:5000/api/` на `https://твой-url.onrender.com/api/`

6. **Готово!** Бот работает 24/7

---

## Вариант 2: Railway.app (БЕСПЛАТНО $5/месяц)

1. Зарегистрируйся на https://railway.app
2. Создай новый проект
3. Добавь GitHub репозиторий
4. Railway автоматически определит Python и запустит бота
5. Добавь переменные окружения `BOT_TOKEN` и `ADMIN_ID`

---

## Вариант 3: VPS (Timeweb, Beget и т.д.)

### Если купил VPS:

1. **Подключись по SSH:**
   ```bash
   ssh root@твой-ip
   ```

2. **Установи Python:**
   ```bash
   apt update
   apt install python3 python3-pip -y
   ```

3. **Загрузи файлы:**
   ```bash
   mkdir /opt/hydradlc-bot
   cd /opt/hydradlc-bot
   # Загрузи файлы через SFTP или git clone
   ```

4. **Установи зависимости:**
   ```bash
   pip3 install -r requirements.txt
   ```

5. **Создай systemd сервисы для автозапуска:**

   **Файл `/etc/systemd/system/hydradlc-bot.service`:**
   ```ini
   [Unit]
   Description=HydraDLC Telegram Bot
   After=network.target

   [Service]
   Type=simple
   User=root
   WorkingDirectory=/opt/hydradlc-bot
   ExecStart=/usr/bin/python3 /opt/hydradlc-bot/bot.py
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

   **Файл `/etc/systemd/system/hydradlc-api.service`:**
   ```ini
   [Unit]
   Description=HydraDLC API Server
   After=network.target

   [Service]
   Type=simple
   User=root
   WorkingDirectory=/opt/hydradlc-bot
   ExecStart=/usr/bin/python3 /opt/hydradlc-bot/api_server.py
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

6. **Запусти сервисы:**
   ```bash
   systemctl daemon-reload
   systemctl enable hydradlc-bot
   systemctl enable hydradlc-api
   systemctl start hydradlc-bot
   systemctl start hydradlc-api
   ```

7. **Проверь статус:**
   ```bash
   systemctl status hydradlc-bot
   systemctl status hydradlc-api
   ```

---

## Вариант 4: Запуск на своем ПК 24/7

### Windows:

1. **Создай bat файл `start_all.bat`:**
   ```batch
   @echo off
   start "API Server" cmd /k python api_server.py
   start "Telegram Bot" cmd /k python bot.py
   ```

2. **Добавь в автозагрузку:**
   - Нажми `Win + R`
   - Введи `shell:startup`
   - Скопируй туда `start_all.bat`

3. **Отключи спящий режим:**
   - Панель управления → Электропитание
   - Настрой план так, чтобы ПК не засыпал

---

## Важно после деплоя:

1. **Обнови URL API в Java коде:**
   ```java
   private static final String API_URL = "https://твой-url/api/";
   ```

2. **Пересобери мод:**
   ```bash
   gradlew build
   ```

3. **Протестируй:**
   - Запусти Minecraft
   - Попробуй активировать ключ
   - Проверь логи бота

---

## Мониторинг:

- **Render.com**: Логи доступны в дашборде
- **Railway**: Логи в реальном времени в интерфейсе
- **VPS**: `journalctl -u hydradlc-bot -f`

---

## Рекомендация:

Для начала используй **Render.com** - это бесплатно и просто. Если понадобится больше мощности, переходи на VPS.
