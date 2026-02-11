from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model
from habits.models import Habit

User = get_user_model()


class HabitAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

    def test_create_habit_api(self):
        """Тест создания привычки через API"""
        url = reverse('habit-list')
        data = {
            'place': 'Дом',
            'time': '09:00:00',
            'action': 'Зарядка',
            'duration': 60,
            'period': 1
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 1)
