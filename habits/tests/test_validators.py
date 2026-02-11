from django.test import TestCase
from django.contrib.auth import get_user_model
from habits.models import Habit
from django.core.exceptions import ValidationError

User = get_user_model()


class HabitValidatorsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_duration_max_120(self):
        """Тест: длительность не более 120 секунд"""
        with self.assertRaises(ValidationError):
            habit = Habit(
                owner=self.user,
                place='Спортзал',
                time='09:00:00',
                action='Тренировка',
                duration=180,
                period=1
            )
            habit.full_clean()

    def test_period_max_7(self):
        """Тест: периодичность не более 7 дней"""
        with self.assertRaises(ValidationError):
            habit = Habit(
                owner=self.user,
                place='Бассейн',
                time='09:00:00',
                action='Плавание',
                duration=60,
                period=14
            )
            habit.full_clean()

    def test_pleasant_habit_cannot_have_reward(self):
        """Тест: приятная привычка не может иметь награду"""
        with self.assertRaises(ValidationError):
            habit = Habit(
                owner=self.user,
                place='Дом',
                time='20:00:00',
                action='Отдых',
                is_pleasant=True,
                reward='Кофе',
                duration=30,
                period=1
            )
            habit.full_clean()

    def test_pleasant_habit_cannot_have_related(self):
        """Тест: приятная привычка не может иметь связанную привычку"""
        pleasant = Habit.objects.create(
            owner=self.user,
            place='Ванная',
            time='10:00:00',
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
                action='Отдых',
                is_pleasant=True,
                related_habit=pleasant,
                duration=30,
                period=1
            )
            habit.full_clean()

    def test_related_habit_must_be_pleasant(self):
        """Тест: связанная привычка должна быть приятной"""
        not_pleasant = Habit.objects.create(
            owner=self.user,
            place='Дом',
            time='09:00:00',
            action='Зарядка',
            is_pleasant=False,
            duration=60,
            period=1
        )

        with self.assertRaises(ValidationError):
            habit = Habit(
                owner=self.user,
                place='Дом',
                time='10:00:00',
                action='Прогулка',
                related_habit=not_pleasant,
                duration=60,
                period=1
            )
            habit.full_clean()
