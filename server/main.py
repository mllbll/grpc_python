import grpc
from concurrent import futures
from server.services import auth_service, wall_service
import social_pb2
import social_pb2_grpc

class AuthServicer(social_pb2_grpc.AuthServiceServicer):
    """Реализация gRPC сервиса AuthService"""
    
    def Register(self, request, context):
        """Обработчик Register RPC"""
        success, message, user_id = auth_service.AuthService.register(
            request.username,
            request.password,
            request.email
        )
        return social_pb2.RegisterResponse(
            success=success,
            message=message,
            user_id=user_id
        )
    
    def Login(self, request, context):
        """Обработчик Login RPC"""
        success, message, token, user_id = auth_service.AuthService.login(
            request.username,
            request.password
        )
        return social_pb2.LoginResponse(
            success=success,
            message=message,
            token=token,
            user_id=user_id
        )
    
    def GetUserProfile(self, request, context):
        """Обработчик GetUserProfile RPC"""
        success, message, user_data = auth_service.AuthService.get_user_profile(
            request.token
        )
        
        if success and user_data:
            return social_pb2.GetUserProfileResponse(
                user_id=user_data['user_id'],
                username=user_data['username'],
                email=user_data['email'],
                created_at=user_data['created_at']
            )
        else:
            context.abort(grpc.StatusCode.UNAUTHENTICATED, message)


class WallServicer(social_pb2_grpc.WallServiceServicer):
    """Реализация gRPC сервиса WallService"""
    
    def CreatePost(self, request, context):
        """Обработчик CreatePost RPC"""
        success, message, post_id = wall_service.WallService.create_post(
            request.token,
            request.title,
            request.content
        )
        
        if not success:
            context.abort(grpc.StatusCode.UNAUTHENTICATED, message)
        
        return social_pb2.CreatePostResponse(
            success=success,
            message=message,
            post_id=post_id
        )
    
    def GetPosts(self, request, context):
        """Обработчик GetPosts RPC"""
        success, message, posts_list = wall_service.WallService.get_posts(
            request.token,
            request.limit if request.limit > 0 else 10
        )
        
        if not success:
            context.abort(grpc.StatusCode.UNAUTHENTICATED, message)
        
        posts = [
            social_pb2.Post(
                id=post['id'],
                user_id=post['user_id'],
                username=post['username'],
                title=post['title'],
                content=post['content'],
                created_at=post['created_at']
            )
            for post in posts_list
        ]
        
        return social_pb2.GetPostsResponse(
            posts=posts,
            total=len(posts)
        )
    
    def GetPost(self, request, context):
        """Обработчик GetPost RPC"""
        success, message, post = wall_service.WallService.get_post(
            request.token,
            request.post_id
        )
        
        if not success:
            context.abort(grpc.StatusCode.NOT_FOUND, message)
        
        return social_pb2.Post(
            id=post['id'],
            user_id=post['user_id'],
            username=post['username'],
            title=post['title'],
            content=post['content'],
            created_at=post['created_at']
        )


def serve():
    """Запускает gRPC сервер"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    social_pb2_grpc.add_AuthServiceServicer_to_server(AuthServicer(), server)
    social_pb2_grpc.add_WallServiceServicer_to_server(WallServicer(), server)
    
    server.add_insecure_port('[::]:50051')
    print("🚀 Сервер запущен на портe 50051...")
    server.start()
    server.wait_for_termination()


if __name__ == '__main__':
    serve()
