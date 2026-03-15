import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'users.db')


def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS classifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                predicted_class INTEGER NOT NULL,
                confidence REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        conn.commit()

        if not get_user_by_username('admin'):
            create_user('admin', 'admin123', 'Admin', 'Adminov', 'admin')
        if not get_user_by_username('user'):
            create_user('user', 'user123', 'Иван', 'Иванов', 'user')


def create_user(username, password, first_name, last_name, role='user'):
    try:
        with get_db() as conn:
            conn.execute(
                'INSERT INTO users (username, password_hash, first_name, last_name, role) VALUES (?, ?, ?, ?, ?)',
                (username, generate_password_hash(password), first_name, last_name, role)
            )
            conn.commit()
            return True
    except:
        return False


def get_user_by_username(username):
    with get_db() as conn:
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        return dict(user) if user else None


def verify_user(username, password):
    user = get_user_by_username(username)
    if user and check_password_hash(user['password_hash'], password):
        return user
    return None


def get_all_users():
    with get_db() as conn:
        users = conn.execute('SELECT id, username, first_name, last_name, role FROM users').fetchall()
        return [dict(u) for u in users]


def save_classification(user_id, filename, predicted_class, confidence):
    with get_db() as conn:
        conn.execute(
            'INSERT INTO classifications (user_id, filename, predicted_class, confidence) VALUES (?, ?, ?, ?)',
            (user_id, filename, predicted_class, confidence)
        )
        conn.commit()