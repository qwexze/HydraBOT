#!/usr/bin/env python3
"""
API сервер для проверки ключей HydraDLC
"""

from flask import Flask, request, jsonify
import json
import os
from datetime import datetime, timedelta

app = Flask(__name__)

# Файлы данных
KEYS_FILE = "keys.json"
USERS_FILE = "users.json"

def load_data(filename):
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_data(filename, data):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

@app.route('/api/ping', methods=['GET'])
def ping():
    """Проверка доступности"""
    return jsonify({'status': 'ok', 'timestamp': int(datetime.now().timestamp() * 1000)})

@app.route('/api/activate', methods=['POST'])
def activate_key():
    """Активация ключа"""
    try:
        data = request.get_json()
        key = data.get('key', '').strip().upper()
        username = data.get('username', 'Unknown')
        
        if not key:
            return jsonify({'success': False, 'message': 'Ключ не указан'})
        
        keys_db = load_data(KEYS_FILE)
        users_db = load_data(USERS_FILE)
        
        # Проверяем существование ключа
        if key not in keys_db:
            return jsonify({'success': False, 'message': 'Неверный ключ'})
        
        key_data = keys_db[key]
        
        # Проверяем использован ли ключ
        if key_data.get('used'):
            return jsonify({'success': False, 'message': 'Ключ уже использован'})
        
        # Активируем ключ
        days = key_data['days']
        if days == -1:
            expiry = -1  # Навсегда
        else:
            expiry = int((datetime.now() + timedelta(days=days)).timestamp() * 1000)
        
        # Обновляем ключ
        key_data['used'] = True
        key_data['used_by'] = username
        key_data['used_at'] = datetime.now().isoformat()
        keys_db[key] = key_data
        
        # Создаем/обновляем пользователя
        users_db[username] = {
            'key': key,
            'activated': datetime.now().isoformat(),
            'expiry': expiry,
            'active': True
        }
        
        save_data(KEYS_FILE, keys_db)
        save_data(USERS_FILE, users_db)
        
        days_text = "навсегда" if days == -1 else f"{days} дней"
        
        return jsonify({
            'success': True,
            'message': f'Ключ активирован на {days_text}',
            'expiry': expiry,
            'username': username
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Ошибка: {str(e)}'})

@app.route('/api/check', methods=['POST'])
def check_license():
    """Проверка лицензии"""
    try:
        data = request.get_json()
        username = data.get('username')
        
        if not username:
            return jsonify({'success': False, 'message': 'Имя пользователя не указано'})
        
        users_db = load_data(USERS_FILE)
        
        if username not in users_db:
            return jsonify({'success': False, 'message': 'Пользователь не найден'})
        
        user_data = users_db[username]
        
        # Проверяем активность
        if not user_data.get('active'):
            return jsonify({'success': False, 'message': 'Подписка отключена'})
        
        # Проверяем срок действия
        expiry = user_data.get('expiry')
        if expiry != -1 and expiry < datetime.now().timestamp() * 1000:
            return jsonify({'success': False, 'message': 'Подписка истекла'})
        
        # Вычисляем оставшиеся дни
        if expiry == -1:
            days_left = -1
        else:
            days_left = int((expiry - datetime.now().timestamp() * 1000) / (24 * 60 * 60 * 1000))
        
        return jsonify({
            'success': True,
            'message': 'Лицензия действительна',
            'expiry': expiry,
            'days_left': days_left
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Ошибка: {str(e)}'})

@app.route('/api/admin/disable', methods=['POST'])
def disable_user():
    """Отключить пользователя (только для админа)"""
    try:
        data = request.get_json()
        username = data.get('username')
        admin_key = data.get('admin_key')
        
        # Простая проверка админа (в продакшене используй нормальную авторизацию)
        if admin_key != 'your_admin_secret_key':
            return jsonify({'success': False, 'message': 'Неверный админ ключ'})
        
        users_db = load_data(USERS_FILE)
        
        if username not in users_db:
            return jsonify({'success': False, 'message': 'Пользователь не найден'})
        
        users_db[username]['active'] = False
        save_data(USERS_FILE, users_db)
        
        return jsonify({'success': True, 'message': f'Пользователь {username} отключен'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Ошибка: {str(e)}'})

@app.route('/api/admin/enable', methods=['POST'])
def enable_user():
    """Включить пользователя (только для админа)"""
    try:
        data = request.get_json()
        username = data.get('username')
        admin_key = data.get('admin_key')
        
        if admin_key != 'your_admin_secret_key':
            return jsonify({'success': False, 'message': 'Неверный админ ключ'})
        
        users_db = load_data(USERS_FILE)
        
        if username not in users_db:
            return jsonify({'success': False, 'message': 'Пользователь не найден'})
        
        users_db[username]['active'] = True
        save_data(USERS_FILE, users_db)
        
        return jsonify({'success': True, 'message': f'Пользователь {username} включен'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Ошибка: {str(e)}'})

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 API сервер запущен на порту {port}")
    app.run(host='0.0.0.0', port=port, debug=False)
