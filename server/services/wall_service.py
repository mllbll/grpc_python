from typing import Optional, List, Dict
from datetime import datetime
from server.services.auth_service import verify_jwt_token

# Словарь для хранения постов (в реальном проекте используйте БД)
posts_db: Dict[int, Dict] = {}
next_post_id = 1

class WallService:
    """Сервис для работы с постами"""
    
    @staticmethod
    def create_post(token: str, title: str, content: str) -> tuple:
        """Создаёт новый пост"""
        global next_post_id
        
        # Проверка токена
        payload = verify_jwt_token(token)
        if payload is None:
            return False, "Невалидный или истёкший токен", -1
        
        user_id = payload.get('user_id')
        username = payload.get('username')
        
        # Создание поста
        post_id = next_post_id
        next_post_id += 1
        
        posts_db[post_id] = {
            'id': post_id,
            'user_id': user_id,
            'username': username,
            'title': title,
            'content': content,
            'created_at': datetime.utcnow().isoformat()
        }
        
        return True, "Пост успешно создан", post_id
    
    @staticmethod
    def get_posts(token: str, limit: int = 10) -> tuple:
        """Получает список постов"""
        # Проверка токена
        payload = verify_jwt_token(token)
        if payload is None:
            return False, "Невалидный или истёкший токен", []
        
        # Получение постов (последние N)
        posts_list = list(posts_db.values())
        posts_list.sort(key=lambda x: x['created_at'], reverse=True)
        
        if limit > 0:
            posts_list = posts_list[:limit]
        
        return True, "Посты получены", posts_list
    
    @staticmethod
    def get_post(token: str, post_id: int) -> tuple:
        """Получает конкретный пост"""
        # Проверка токена
        payload = verify_jwt_token(token)
        if payload is None:
            return False, "Невалидный или истёкший токен", None
        
        if post_id not in posts_db:
            return False, "Пост не найден", None
        
        return True, "Пост получен", posts_db[post_id]
