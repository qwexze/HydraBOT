#!/usr/bin/env python3
"""
Telegram бот для управления лицензиями HydraDLC
"""

import telebot
from telebot import types
import json
import secrets
import string
from datetime import datetime, timedelta
import os

# Конфигурация
BOT_TOKEN = "7748376884:AAGiXxUYBVghshHuzuYEml_np-kWIF8IeE0"  # Твой токен от @BotFather
ADMIN_ID = 8290970417  # Твой Telegram ID

# Файлы данных
KEYS_FILE = "keys.json"
USERS_FILE = "users.json"

# Инициализация бота
bot = telebot.TeleBot(BOT_TOKEN)

# Загрузка данных
def load_data(filename):
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_data(filename, data):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

keys_db = load_data(KEYS_FILE)
users_db = load_data(USERS_FILE)

# Генерация ключа
def generate_key(days=30):
    """Генерирует уникальный ключ"""
    chars = string.ascii_uppercase + string.digits
    key = ''.join(secrets.choice(chars) for _ in range(16))
    # Форматируем как XXXX-XXXX-XXXX-XXXX
    return '-'.join([key[i:i+4] for i in range(0, 16, 4)])

# Проверка админа
def is_admin(user_id):
    return user_id == ADMIN_ID

# Команда /start
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    
    if is_admin(user_id):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row('🔑 Создать ключ', '📋 Список ключей')
        markup.row('👥 Активные пользователи', '🗑 Удалить ключ')
        markup.row('📊 Статистика')
        
        bot.send_message(
            message.chat.id,
            "🎮 *HydraDLC Admin Panel*\n\n"
            "Добро пожаловать, админ!\n"
            "Выберите действие:",
            parse_mode='Markdown',
            reply_markup=markup
        )
    else:
        bot.send_message(
            message.chat.id,
            "❌ У вас нет доступа к этому боту.\n"
            "Это админ-панель HydraDLC."
        )

# Создать ключ
@bot.message_handler(func=lambda m: m.text == '🔑 Создать ключ' and is_admin(m.from_user.id))
def create_key_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.row(
        types.InlineKeyboardButton('7 дней', callback_data='create_7'),
        types.InlineKeyboardButton('30 дней', callback_data='create_30')
    )
    markup.row(
        types.InlineKeyboardButton('90 дней', callback_data='create_90'),
        types.InlineKeyboardButton('365 дней', callback_data='create_365')
    )
    markup.row(types.InlineKeyboardButton('♾ Навсегда', callback_data='create_forever'))
    
    bot.send_message(
        message.chat.id,
        "🔑 *Создание ключа*\n\n"
        "Выберите срок действия:",
        parse_mode='Markdown',
        reply_markup=markup
    )

# Обработка создания ключа
@bot.callback_query_handler(func=lambda call: call.data.startswith('create_'))
def create_key_callback(call):
    days_map = {
        'create_7': 7,
        'create_30': 30,
        'create_90': 90,
        'create_365': 365,
        'create_forever': -1
    }
    
    days = days_map.get(call.data)
    key = generate_key()
    
    # Сохраняем ключ
    keys_db[key] = {
        'created': datetime.now().isoformat(),
        'days': days,
        'used': False,
        'used_by': None,
        'used_at': None
    }
    save_data(KEYS_FILE, keys_db)
    
    days_text = "♾ Навсегда" if days == -1 else f"{days} дней"
    
    bot.edit_message_text(
        f"✅ *Ключ создан!*\n\n"
        f"🔑 `{key}`\n"
        f"⏱ Срок: {days_text}\n"
        f"📅 Создан: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n"
        f"Отправьте этот ключ пользователю для активации.",
        call.message.chat.id,
        call.message.message_id,
        parse_mode='Markdown'
    )

# Список ключей
@bot.message_handler(func=lambda m: m.text == '📋 Список ключей' and is_admin(m.from_user.id))
def list_keys(message):
    if not keys_db:
        bot.send_message(message.chat.id, "📋 Нет созданных ключей")
        return
    
    unused = [k for k, v in keys_db.items() if not v['used']]
    used = [k for k, v in keys_db.items() if v['used']]
    
    text = f"📋 *Список ключей*\n\n"
    text += f"🟢 Неиспользованные: {len(unused)}\n"
    text += f"🔴 Использованные: {len(used)}\n\n"
    
    if unused:
        text += "*Неиспользованные:*\n"
        for key in unused[:10]:  # Показываем первые 10
            days = keys_db[key]['days']
            days_text = "♾" if days == -1 else f"{days}д"
            text += f"`{key}` ({days_text})\n"
        
        if len(unused) > 10:
            text += f"\n_...и еще {len(unused) - 10}_\n"
    
    bot.send_message(message.chat.id, text, parse_mode='Markdown')

# Активные пользователи
@bot.message_handler(func=lambda m: m.text == '👥 Активные пользователи' and is_admin(m.from_user.id))
def list_users(message):
    if not users_db:
        bot.send_message(message.chat.id, "👥 Нет активных пользователей")
        return
    
    active = []
    expired = []
    
    for username, data in users_db.items():
        expiry = data.get('expiry')
        if expiry == -1 or (expiry and expiry > datetime.now().timestamp() * 1000):
            active.append((username, data))
        else:
            expired.append((username, data))
    
    text = f"👥 *Активные пользователи*\n\n"
    text += f"🟢 Активных: {len(active)}\n"
    text += f"🔴 Истекших: {len(expired)}\n\n"
    
    if active:
        text += "*Активные:*\n"
        for username, data in active[:10]:
            expiry = data.get('expiry')
            if expiry == -1:
                expiry_text = "♾"
            else:
                days_left = int((expiry - datetime.now().timestamp() * 1000) / (24 * 60 * 60 * 1000))
                expiry_text = f"{days_left}д"
            
            text += f"• {username} ({expiry_text})\n"
        
        if len(active) > 10:
            text += f"\n_...и еще {len(active) - 10}_\n"
    
    bot.send_message(message.chat.id, text, parse_mode='Markdown')

# Удалить ключ
@bot.message_handler(func=lambda m: m.text == '🗑 Удалить ключ' and is_admin(m.from_user.id))
def delete_key_menu(message):
    bot.send_message(
        message.chat.id,
        "🗑 *Удаление ключа*\n\n"
        "Отправьте ключ который нужно удалить:",
        parse_mode='Markdown'
    )
    bot.register_next_step_handler(message, delete_key_process)

def delete_key_process(message):
    key = message.text.strip().upper()
    
    if key in keys_db:
        del keys_db[key]
        save_data(KEYS_FILE, keys_db)
        bot.send_message(message.chat.id, f"✅ Ключ `{key}` удален", parse_mode='Markdown')
    else:
        bot.send_message(message.chat.id, "❌ Ключ не найден")

# Статистика
@bot.message_handler(func=lambda m: m.text == '📊 Статистика' and is_admin(m.from_user.id))
def statistics(message):
    total_keys = len(keys_db)
    used_keys = len([k for k, v in keys_db.items() if v['used']])
    unused_keys = total_keys - used_keys
    
    active_users = len([u for u, d in users_db.items() 
                       if d.get('expiry') == -1 or 
                       (d.get('expiry') and d.get('expiry') > datetime.now().timestamp() * 1000)])
    
    text = f"📊 *Статистика HydraDLC*\n\n"
    text += f"🔑 Всего ключей: {total_keys}\n"
    text += f"🟢 Неиспользованных: {unused_keys}\n"
    text += f"🔴 Использованных: {used_keys}\n\n"
    text += f"👥 Активных пользователей: {active_users}\n"
    text += f"📅 Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    
    bot.send_message(message.chat.id, text, parse_mode='Markdown')

# Запуск бота
if __name__ == '__main__':
    print("🤖 Telegram бот запущен!")
    print(f"👤 Admin ID: {ADMIN_ID}")
    bot.infinity_polling()
