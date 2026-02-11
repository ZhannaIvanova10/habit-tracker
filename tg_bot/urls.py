from django.urls import path
from .views import TelegramConnectView, TelegramDisconnectView

urlpatterns = [
    path('connect/', TelegramConnectView.as_view(), name='tg-connect'),
    path('disconnect/', TelegramDisconnectView.as_view(), name='tg-disconnect'),
]
