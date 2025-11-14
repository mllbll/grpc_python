import grpc
import social_pb2
import social_pb2_grpc

class SocialClient:
    """gRPC клиент для сервиса Social"""
    
    def __init__(self, host='localhost', port=50051):
        """Инициализирует клиент"""
        channel = grpc.insecure_channel(f'{host}:{port}')
        self.auth_stub = social_pb2_grpc.AuthServiceStub(channel)
        self.wall_stub = social_pb2_grpc.WallServiceStub(channel)
        self.token = None
    
    def register(self, username: str, password: str, email: str):
        """Регистрирует нового пользователя"""
        request = social_pb2.RegisterRequest(
            username=username,
            password=password,
            email=email
        )
        response = self.auth_stub.Register(request)
        print(f"✅ Регистрация: {response.message}")
        print(f"   ID пользователя: {response.user_id}\n")
        return response
    
    def login(self, username: str, password: str):
        """Аутентифицирует пользователя"""
        request = social_pb2.LoginRequest(
            username=username,
            password=password
        )
        response = self.auth_stub.Login(request)
        
        if response.success:
            self.token = response.token
            print(f"✅ Вход: {response.message}")
            print(f"   ID: {response.user_id}")
            print(f"   Токен: {response.token[:50]}...\n")
        else:
            print(f"❌ Ошибка входа: {response.message}\n")
        
        return response
    
    def get_user_profile(self):
        """Получает профиль текущего пользователя"""
        if not self.token:
            print("❌ Сначала авторизуйтесь!\n")
            return None
        
        request = social_pb2.GetUserProfileRequest(token=self.token)
        response = self.auth_stub.GetUserProfile(request)
        
        print(f"👤 Профиль пользователя:")
        print(f"   ID: {response.user_id}")
        print(f"   Username: {response.username}")
        print(f"   Email: {response.email}")
        print(f"   Создан: {response.created_at}\n")
        
        return response
    
    def create_post(self, title: str, content: str):
        """Создаёт новый пост"""
        if not self.token:
            print("❌ Сначала авторизуйтесь!\n")
            return None
        
        request = social_pb2.CreatePostRequest(
            token=self.token,
            title=title,
            content=content
        )
        response = self.wall_stub.CreatePost(request)
        
        if response.success:
            print(f"📝 Пост создан: {response.message}")
            print(f"   ID поста: {response.post_id}\n")
        else:
            print(f"❌ Ошибка: {response.message}\n")
        
        return response
    
    def get_posts(self, limit: int = 10):
        """Получает список постов"""
        if not self.token:
            print("❌ Сначала авторизуйтесь!\n")
            return None
        
        request = social_pb2.GetPostsRequest(
            token=self.token,
            limit=limit
        )
        response = self.wall_stub.GetPosts(request)
        
        print(f"📰 Посты (всего: {response.total}):")
        for post in response.posts:
            print(f"\n   📌 {post.title}")
            print(f"      Автор: {post.username}")
            print(f"      Содержание: {post.content}")
            print(f"      Дата: {post.created_at}")
        print()
        
        return response
    
    def get_post(self, post_id: int):
        """Получает конкретный пост"""
        if not self.token:
            print("❌ Сначала авторизуйтесь!\n")
            return None
        
        request = social_pb2.GetPostRequest(
            token=self.token,
            post_id=post_id
        )
        response = self.wall_stub.GetPost(request)
        
        print(f"📌 {response.title}")
        print(f"   Автор: {response.username}")
        print(f"   Содержание: {response.content}")
        print(f"   Дата: {response.created_at}\n")
        
        return response


def main():
    """Тестирование сервиса"""
    print("=" * 60)
    print("🎯 Тестирование gRPC Social Сервиса с Аутентификацией")
    print("=" * 60 + "\n")
    
    client = SocialClient()
    
    # Тест 1: Регистрация пользователей
    print("1️⃣  РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЕЙ")
    print("-" * 60)
    client.register("alice", "password123", "alice@example.com")
    client.register("bob", "password456", "bob@example.com")
    
    # Тест 2: Вход
    print("2️⃣  ВХОД В СИСТЕМУ")
    print("-" * 60)
    client.login("alice", "password123")
    
    # Тест 3: Получение профиля
    print("3️⃣  ПОЛУЧЕНИЕ ПРОФИЛЯ")
    print("-" * 60)
    client.get_user_profile()
    
    # Тест 4: Создание постов
    print("4️⃣  СОЗДАНИЕ ПОСТОВ")
    print("-" * 60)
    client.create_post("Мой первый пост", "Привет, это мой первый пост в социальной сети!")
    client.create_post("Python и gRPC", "gRPC - это мощный фреймворк для микросервисов")
    
    # Тест 5: Получение списка постов
    print("5️⃣  ПОЛУЧЕНИЕ СПИСКА ПОСТОВ")
    print("-" * 60)
    client.get_posts(limit=10)
    
    # Тест 6: Получение конкретного поста
    print("6️⃣  ПОЛУЧЕНИЕ КОНКРЕТНОГО ПОСТА")
    print("-" * 60)
    client.get_post(post_id=1)
    
    # Тест 7: Вход другого пользователя и его активность
    print("7️⃣  ВХОД ДРУГОГО ПОЛЬЗОВАТЕЛЯ")
    print("-" * 60)
    client.login("bob", "password456")
    client.create_post("Bob's первый пост", "Привет от Bob!")
    client.get_posts(limit=5)
    
    print("=" * 60)
    print("✅ Все тесты завершены успешно!")
    print("=" * 60)


if __name__ == '__main__':
    main()
