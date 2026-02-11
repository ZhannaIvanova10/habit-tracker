from rest_framework import generics, status, serializers
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .serializers import TelegramConnectSerializer

class EmptySerializer(serializers.Serializer):
    """Пустой сериализатор для disconnect view"""
    pass

class TelegramConnectView(generics.GenericAPIView):
    serializer_class = TelegramConnectSerializer
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        user.telegram_chat_id = serializer.validated_data['chat_id']
        user.telegram_username = serializer.validated_data.get('username', '')
        user.save()
        
        return Response({
            'status': 'success',
            'message': 'Telegram аккаунт успешно подключен'
        }, status=status.HTTP_200_OK)

class TelegramDisconnectView(generics.GenericAPIView):
    serializer_class = EmptySerializer
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        user.telegram_chat_id = None
        user.telegram_username = None
        user.save()
        
        return Response({
            'status': 'success',
            'message': 'Telegram аккаунт отключен'
        }, status=status.HTTP_200_OK)
