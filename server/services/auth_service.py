import jwt
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict

# Словарь для хранения пользователей (в реальном проекте используйте БД)
users_db: Dict[int, Dict] = {}
next_user_id = 1

# Секретный ключ для JWT (в реальном проекте используйте переменные окружения)
JWT_SECRET = "your-super-secret-key-change-in-production"
JWT_ALGORITHM = "HS256"

def hash_password(password: str) -> str:
    """Хеширует пароль"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    """Проверяет пароль"""
    return hash_password(password) == hashed

def generate_jwt_token(user_id: int, username: str) -> str:
    """Генерирует JWT токен"""
    payload = {
        'user_id': user_id,
        'username': username,
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token

def verify_jwt_token(token: str) -> Optional[Dict]:
    """Проверяет JWT токен и возвращает payload"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

class AuthService:
    """Сервис аутентификации"""
    
    @staticmethod
    def register(username: str, password: str, email: str) -> tuple:
        """Регистрирует нового пользователя"""
        global next_user_id
        
        # Проверка на существование пользователя
        for user in users_db.values():
            if user['username'] == username:
                return False, "Пользователь уже существует", -1
        
        # Создание нового пользователя
        user_id = next_user_id
        next_user_id += 1
        
        users_db[user_id] = {
            'id': user_id,
            'username': username,
            'password': hash_password(password),
            'email': email,
            'created_at': datetime.utcnow().isoformat()
        }
        
        return True, "Регистрация успешна", user_id
    
    @staticmethod
    def login(username: str, password: str) -> tuple:
        """Аутентифицирует пользователя и возвращает JWT токен"""
        
        # Поиск пользователя
        for user_id, user in users_db.items():
            if user['username'] == username:
                if verify_password(password, user['password']):
                    token = generate_jwt_token(user_id, username)
                    return True, "Вход успешен", token, user_id
                else:
                    return False, "Неверный пароль", "", -1
        
        return False, "Пользователь не найден", "", -1
    
    @staticmethod
    def get_user_profile(token: str) -> tuple:
        """Получает профиль пользователя по токену"""
        payload = verify_jwt_token(token)
        
        if payload is None:
            return False, "Невалидный или истёкший токен", None
        
        user_id = payload.get('user_id')
        if user_id not in users_db:
            return False, "Пользователь не найден", None
        
        user = users_db[user_id]
        return True, "Профиль получен", {
            'user_id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'created_at': user['created_at']
        }
