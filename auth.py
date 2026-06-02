import bcrypt
import datetime
import sqlite3
from database import Database

class Auth:
    def __init__(self):
        self.db = Database()

    def register(self, username, password, role="user"):
        if not username or not password:
            return False, "Логин и пароль не могут быть пустыми"
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", (username, hashed, role))
                conn.commit()
            return True, "Регистрация успешна"
        except sqlite3.IntegrityError:
            return False, "Пользователь уже существует"

    def login(self, username, password):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, password_hash, role, failed_attempts, locked_until, blocked FROM users WHERE username = ?", (username,))
            user = cursor.fetchone()
            if not user:
                return False, "Неверный логин или пароль", None, None
            user_id, password_hash, role, failed_attempts, locked_until, blocked = user
            if blocked:
                return False, "Вы заблокированы. Обратитесь к администратору", None, None
            if locked_until:
                locked_until_dt = datetime.datetime.fromisoformat(locked_until)
                if locked_until_dt > datetime.datetime.now():
                    return False, "Аккаунт временно заблокирован", None, None
                else:
                    cursor.execute("UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE id = ?", (user_id,))
                    conn.commit()
            if bcrypt.checkpw(password.encode(), password_hash):
                cursor.execute("UPDATE users SET failed_attempts = 0 WHERE id = ?", (user_id,))
                conn.commit()
                return True, "Вы успешно авторизовались", user_id, role
            else:
                failed_attempts += 1
                if failed_attempts >= 3:
                    cursor.execute("UPDATE users SET failed_attempts = ?, locked_until = ?, blocked = 1 WHERE id = ?", (failed_attempts, datetime.datetime.now().isoformat(), user_id))
                    conn.commit()
                    return False, "Превышено число попыток. Вы заблокированы", None, None
                else:
                    cursor.execute("UPDATE users SET failed_attempts = ? WHERE id = ?", (failed_attempts, user_id))
                    conn.commit()
                    return False, f"Неверный пароль. Попыток: {failed_attempts}/3", None, None
    
    def get_all_users(self):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, role, blocked FROM users")
            return cursor.fetchall()
    
    def update_user(self, user_id, username, role, blocked):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET username = ?, role = ?, blocked = ?, failed_attempts = 0, locked_until = NULL WHERE id = ?", (username, role, 1 if blocked else 0, user_id))
            conn.commit()
    
    def add_user(self, username, password, role):
        return self.register(username, password, role)
    
    def unblock_user(self, user_id):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET blocked = 0, failed_attempts = 0, locked_until = NULL WHERE id = ?", (user_id,))
            conn.commit()
