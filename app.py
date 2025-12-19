# ===========================================
# Файл: app.py
# ===========================================
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime
from contextlib import closing

app = Flask(__name__)
CORS(app)

# Переменная окружения для порта
PORT = int(os.getenv('PORT', 5000))
DATABASE = 'todos.db'


def get_db():
    """Подключение к БД"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Инициализация базы данных"""
    with closing(get_db()) as db:
        db.execute('''
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.commit()


@app.route('/api/todos', methods=['GET'])
def get_todos():
    """Получить все задачи"""
    with closing(get_db()) as db:
        cursor = db.execute('SELECT * FROM todos ORDER BY created_at DESC')
        todos = [dict(row) for row in cursor.fetchall()]
        return jsonify(todos), 200


@app.route('/api/todos', methods=['POST'])
def create_todo():
    """Создать новую задачу"""
    data = request.get_json()
    
    if not data or 'title' not in data:
        return jsonify({'error': 'Поле title обязательно'}), 400
    
    title = data.get('title')
    description = data.get('description', '')
    completed = data.get('completed', False)
    
    with closing(get_db()) as db:
        cursor = db.execute(
            'INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)',
            (title, description, completed)
        )
        db.commit()
        todo_id = cursor.lastrowid
        
        cursor = db.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
        todo = dict(cursor.fetchone())
        return jsonify(todo), 201


@app.route('/api/todos/<int:todo_id>', methods=['GET'])
def get_todo(todo_id):
    """Получить задачу по ID"""
    with closing(get_db()) as db:
        cursor = db.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
        todo = cursor.fetchone()
        
        if todo is None:
            return jsonify({'error': 'Задача не найдена'}), 404
        
        return jsonify(dict(todo)), 200


@app.route('/api/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    """Обновить задачу"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Нет данных для обновления'}), 400
    
    title = data.get('title')
    description = data.get('description')
    completed = data.get('completed')
    
    with closing(get_db()) as db:
        # Проверяем существование задачи
        cursor = db.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
        if cursor.fetchone() is None:
            return jsonify({'error': 'Задача не найдена'}), 404
        
        # Обновляем задачу
        db.execute(
            '''UPDATE todos 
               SET title = ?, description = ?, completed = ?, 
                   updated_at = CURRENT_TIMESTAMP 
               WHERE id = ?''',
            (title, description, completed, todo_id)
        )
        db.commit()
        
        cursor = db.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
        todo = dict(cursor.fetchone())
        return jsonify(todo), 200


@app.route('/api/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    """Удалить задачу"""
    with closing(get_db()) as db:
        cursor = db.execute('SELECT * FROM todos WHERE id = ?', (todo_id,))
        if cursor.fetchone() is None:
            return jsonify({'error': 'Задача не найдена'}), 404
        
        db.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
        db.commit()
        return '', 204


@app.route('/api/health', methods=['GET'])
def health_check():
    """Проверка здоровья API"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()}), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Маршрут не найден'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Внутренняя ошибка сервера'}), 500


if __name__ == '__main__':
    init_db()
    print(f"Сервер запущен на порту {PORT}")
    print("Доступные эндпоинты:")
    print("  GET    /api/todos       - Получить все задачи")
    print("  POST   /api/todos       - Создать задачу")
    print("  GET    /api/todos/:id   - Получить задачу по ID")
    print("  PUT    /api/todos/:id   - Обновить задачу")
    print("  DELETE /api/todos/:id   - Удалить задачу")
    print("  GET    /api/health      - Проверка здоровья")
    app.run(host='0.0.0.0', port=PORT, debug=False)
