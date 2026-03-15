import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'users.db')


def get_db():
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
                role TEXT NOT NULL DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        conn.execute('''
            CREATE TABLE IF NOT EXISTS classifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                predicted_class INTEGER NOT NULL,
                confidence REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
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
            password_hash = generate_password_hash(password)
            conn.execute(
                'INSERT INTO users (username, password_hash, first_name, last_name, role) VALUES (?, ?, ?, ?, ?)',
                (username, password_hash, first_name, last_name, role)
            )
            conn.commit()
            return True
    except sqlite3.IntegrityError:
        return False


def get_user_by_username(username):
    try:
        with get_db() as conn:
            user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
            return dict(user) if user else None
    except:
        return None


def get_user_by_id(user_id):
    try:
        with get_db() as conn:
            user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
            return dict(user) if user else None
    except:
        return None


def verify_user(username, password):
    user = get_user_by_username(username)
    if user and check_password_hash(user['password_hash'], password):
        return user
    return None


def get_all_users():
    try:
        with get_db() as conn:
            users = conn.execute(
                'SELECT id, username, first_name, last_name, role, created_at FROM users ORDER BY created_at DESC').fetchall()
            return [dict(user) for user in users]
    except:
        return []


def delete_user(user_id):
    try:
        with get_db() as conn:
            conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
            conn.commit()
            return True
    except:
        return False


def save_classification(user_id, filename, predicted_class, confidence):
    try:
        with get_db() as conn:
            conn.execute(
                'INSERT INTO classifications (user_id, filename, predicted_class, confidence) VALUES (?, ?, ?, ?)',
                (user_id, filename, predicted_class, confidence)
            )
            conn.commit()
            return True
    except:
        return False


def get_user_classifications(user_id, limit=50):
    try:
        with get_db() as conn:
            results = conn.execute('SELECT * FROM classifications WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?',
                                   (user_id, limit)).fetchall()
            return [dict(row) for row in results]
    except:
        return []