from rest_framework import generics, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.pagination import PageNumberPagination
from .models import Habit
from .serializers import HabitSerializer, HabitCreateSerializer, HabitPublicSerializer
from drf_spectacular.utils import extend_schema, extend_schema_view


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Разрешение, позволяющее редактировать объект только его владельцу"""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.owner == request.user


@extend_schema_view(
    get=extend_schema(description="Получить список своих привычек"),
    post=extend_schema(description="Создать новую привычку")
)
class HabitListCreateView(generics.ListCreateAPIView):
    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_pleasant', 'is_public', 'period']
    search_fields = ['action', 'place']
    ordering_fields = ['time', 'created_at']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Habit.objects.none()
        return Habit.objects.filter(owner=self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return HabitCreateSerializer
        return HabitSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


@extend_schema_view(
    get=extend_schema(description="Получить детали привычки"),
    put=extend_schema(description="Полностью обновить привычку"),
    patch=extend_schema(description="Частично обновить привычку"),
    delete=extend_schema(description="Удалить привычку")
)
class HabitRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Habit.objects.all()
    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Habit.objects.none()
        return Habit.objects.all()

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return HabitCreateSerializer
        return HabitSerializer


@extend_schema_view(
    get=extend_schema(description="Получить список публичных привычек")
)
class PublicHabitListView(generics.ListAPIView):
    queryset = Habit.objects.filter(is_public=True, is_pleasant=False)
    serializer_class = HabitPublicSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['period']
    search_fields = ['action', 'place']
    ordering_fields = ['-created_at']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Habit.objects.none()
        return Habit.objects.filter(is_public=True, is_pleasant=False)
