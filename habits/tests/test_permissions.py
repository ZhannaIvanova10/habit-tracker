from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model
from habits.models import Habit

User = get_user_model()


class HabitPermissionsTest(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            password='testpass123'
        )
        self.other = User.objects.create_user(
            username='other',
            password='testpass123'
        )
        self.habit = Habit.objects.create(
            owner=self.owner,
            place='Дом',
            time='09:00:00',
            action='Привычка владельца',
            duration=60,
            period=1
        )

    def test_owner_can_edit(self):
        """Тест: владелец может редактировать свою привычку"""
        self.client.force_authenticate(user=self.owner)
        url = reverse('habit-detail', args=[self.habit.id])
        data = {'action': 'Обновлено'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_other_cannot_edit(self):
        """Тест: другой пользователь не может редактировать чужую привычку"""
        self.client.force_authenticate(user=self.other)
        url = reverse('habit-detail', args=[self.habit.id])
        data = {'action': 'Попытка взлома'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_other_can_view_public(self):
        """Тест: другой пользователь может просматривать публичную привычку"""
        self.habit.is_public = True
        self.habit.save()

        self.client.force_authenticate(user=self.other)
        url = reverse('habit-detail', args=[self.habit.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_cannot_create(self):
        """Тест: неавторизованный пользователь не может создать привычку"""
        self.client.force_authenticate(user=None)
        url = reverse('habit-list')
        data = {
            'place': 'Дом',
            'time': '09:00:00',
            'action': 'Зарядка',
            'duration': 60,
            'period': 1
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
