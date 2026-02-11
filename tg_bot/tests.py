from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from unittest.mock import patch, MagicMock

User = get_user_model()


class TelegramBotTest(TestCase):
    @patch('tg_bot.bot.requests.post')
    def test_send_message(self, mock_post):
        """Тест отправки сообщения в Telegram"""
        from tg_bot.bot import bot

        mock_response = MagicMock()
        mock_response.json.return_value = {'ok': True}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = bot.send_message(123456789, "Test message")
        self.assertIsNotNone(result)
        mock_post.assert_called_once()


class TelegramAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

    def test_connect_telegram(self):
        """Тест подключения Telegram аккаунта"""
        url = reverse('tg-connect')
        data = {
            'chat_id': '123456789',
            'username': '@test_bot'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.assertEqual(self.user.telegram_chat_id, '123456789')
        self.assertEqual(self.user.telegram_username, '@test_bot')

    def test_disconnect_telegram(self):
        """Тест отключения Telegram аккаунта"""
        self.user.telegram_chat_id = '123456789'
        self.user.telegram_username = '@test_bot'
        self.user.save()

        url = reverse('tg-disconnect')
        response = self.client.post(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.assertIsNone(self.user.telegram_chat_id)
        self.assertIsNone(self.user.telegram_username)
