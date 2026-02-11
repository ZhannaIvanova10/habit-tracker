from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model
from habits.models import Habit

User = get_user_model()


class PublicHabitsTest(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1',
            password='testpass123'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user1)

    def test_public_habits_list(self):
        """Тест: список публичных привычек"""
        # Создаем публичную привычку
        Habit.objects.create(
            owner=self.user1,
            place='Дом',
            time='09:00:00',
            action='Публичная привычка',
            duration=60,
            period=1,
            is_public=True
        )
        # Создаем приватную привычку (не должна показываться)
        Habit.objects.create(
            owner=self.user1,
            place='Дом',
            time='10:00:00',
            action='Приватная привычка',
            duration=60,
            period=1,
            is_public=False
        )

        url = reverse('habit-public')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['action'], 'Публичная привычка')

    def test_public_habits_other_user(self):
        """Тест: другой пользователь видит публичные привычки"""
        Habit.objects.create(
            owner=self.user2,
            place='Дом',
            time='09:00:00',
            action='Чужая публичная привычка',
            duration=60,
            period=1,
            is_public=True
        )

        url = reverse('habit-public')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['action'], 'Чужая публичная привычка')
