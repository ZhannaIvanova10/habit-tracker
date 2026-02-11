from django.test import TestCase
from django.contrib.auth import get_user_model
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
            time='10:00:00',  # Добавляем время!
            action='Расслабление',
            is_pleasant=True,
            duration=30,
            period=1
        )

        with self.assertRaises(ValidationError):
            habit = Habit(
                owner=self.user,
                place='Дом',
                time='09:00:00',
                action='Зарядка',
                reward='Шоколадка',
                related_habit=pleasant,
                duration=60,
                period=1
            )
            habit.full_clean()
