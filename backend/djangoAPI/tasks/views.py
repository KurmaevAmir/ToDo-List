from django.db.models import QuerySet
from requests import Request

from .models import Task, Category
from .permissions import IsOwner
from .serializers import TaskSerializer, CategorySerializer

from django.contrib.auth import get_user_model

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token

User = get_user_model()


class TaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления задачами текущего пользователя.

    Атрибуты:
    - serializer_class: Сериализатор задач.
    - permission_class: Классы разрешений (Аутентифицирован, владалец)
    """

    serializer_class = TaskSerializer
    permission_class = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self) -> QuerySet:
        """
        Возвращает queryset задач текущего пользователя.
        """

        return Task.objects.filter(user=self.request.user)

    def perform_create(self, serializers) -> None:
        """
        Сохраняет задачу с текущим пользователем в качестве владельца.

        :param serializers: Сериализатор задачи.
        """

        serializers.save(user=self.request.user)


class CategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления категориями.

    Атрибуты:
    - queryset: Набор всех категорий.
    - serializer_class: Сериализатор категорий.
    - permission_classes: Классы разрешений (пользователь аутентифицирован)
    """

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]


@permission_classes([permissions.AllowAny])
class TelegramAuthView(APIView):
    def post(self, request: Request) -> Response:
        """
        Обработка POST запроса для аутентификации через Telegram.

        :param request: Запрос, содержащий telegram_id и username.
        :return: Токен аутентификации для пользователя.
        :raises: Исключения при работе с базой данных.
        """

        telegram_id = request.data.get('telegram_id')
        username = request.data.get('username')

        user, created = User.objects.get_or_create(
            telegram_id=telegram_id,
            defaults={'username': username}
        )

        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key})
