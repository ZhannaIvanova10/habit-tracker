from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from habits.models import Habit
from django.core.exceptions import ValidationError

User = get_user_model()


class HabitModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_create_habit(self):
        """Тест создания привычки"""
        habit = Habit.objects.create(
            owner=self.user,
            place='Дом',
            time='09:00:00',
            action='Зарядка',
            duration=60,
            period=1
        )
        self.assertEqual(habit.action, 'Зарядка')
        self.assertEqual(habit.duration, 60)

    def test_habit_cannot_have_both_reward_and_related(self):
        """Тест валидатора: нельзя reward и related_habit одновременно"""
        pleasant = Habit.objects.create(
            owner=self.user,
            place='Ванная',
            action='Расслабление',
            is_pleasant=True,
            duration=30,
            period=1
        )
        with self.assertRaises(ValidationError):
            habit = Habit(
                owner=self.user,
                place='Дом',
                action='Зарядка',
                reward='Шоколадка',
                related_habit=pleasant,
                duration=60,
                period=1
            )
            habit.full_clean()

    def test_pleasant_habit_cannot_have_reward(self):
        """Тест валидатора: приятная привычка не может иметь награду"""
        with self.assertRaises(ValidationError):
            habit = Habit(
                owner=self.user,
                place='Дом',
                action='Отдых',
                is_pleasant=True,
                reward='Кофе',
                duration=30,
                period=1
            )
            habit.full_clean()

    def test_duration_max_120(self):
        """Тест валидатора: длительность не более 120 секунд"""
        with self.assertRaises(ValidationError):
            habit = Habit(
                owner=self.user,
                place='Спортзал',
                action='Тренировка',
                duration=180,
                period=1
            )
            habit.full_clean()

    def test_period_max_7(self):
        """Тест валидатора: периодичность не более 7 дней"""
        with self.assertRaises(ValidationError):
            habit = Habit(
                owner=self.user,
                place='Бассейн',
                action='Плавание',
                duration=60,
                period=14
            )
            habit.full_clean()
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

    def test_list_habits_pagination(self):
        """Тест пагинации (5 на страницу)"""
        for i in range(7):
            Habit.objects.create(
                owner=self.user,
                place=f'Место {i}',
                time='09:00:00',
                action=f'Действие {i}',
                duration=60,
                period=1
            )

        url = reverse('habit-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 5)

    def test_public_habits(self):
        """Тест публичных привычек"""
        Habit.objects.create(
            owner=self.user,
            place='Дом',
            action='Публичная привычка',
            duration=60,
            period=1,
            is_public=True
        )
        url = reverse('habit-public')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_owner_can_edit_habit(self):
        """Тест: владелец может редактировать привычку"""
        habit = Habit.objects.create(
            owner=self.user,
            place='Дом',
            action='Зарядка',
            duration=60,
            period=1
        )

        url = reverse('habit-detail', args=[habit.id])
        data = {'action': 'Обновленная зарядка'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['action'], 'Обновленная зарядка')

    def test_other_user_cannot_edit_habit(self):
        """Тест: другой пользователь не может редактировать чужую привычку"""
        other_user = User.objects.create_user(
            username='other',
            password='testpass123'
        )
        habit = Habit.objects.create(
            owner=other_user,
            place='Дом',
            action='Чужая привычка',
            duration=60,
            period=1
        )

        url = reverse('habit-detail', args=[habit.id])
        data = {'action': 'Попытка редактирования'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
