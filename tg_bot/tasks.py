from celery import shared_task
from django.utils import timezone
from habits.models import Habit
from users.models import User
from .bot import bot
import logging

logger = logging.getLogger(__name__)

@shared_task
def send_habit_reminders():
    """Отправка напоминаний о привычках каждые 15 минут"""
    try:
        now = timezone.now()
        current_time = now.time()
        
        # Находим все привычки, которые нужно выполнить сейчас
        habits = Habit.objects.filter(
            time__hour=current_time.hour,
            time__minute=current_time.minute,
            owner__telegram_chat_id__isnull=False
        )
        
        sent_count = 0
        for habit in habits:
            # Проверяем периодичность
            days_since_created = (now.date() - habit.created_at.date()).days
            if days_since_created % habit.period == 0:
                user = habit.owner
                if user.telegram_chat_id:
                    bot.send_habit_reminder(user.telegram_chat_id, habit)
                    sent_count += 1
                    logger.info(f"Reminder sent to {user.username} for habit {habit.id}")
        
        logger.info(f"Sent {sent_count} reminders")
        return f"Sent {sent_count} reminders"
        
    except Exception as e:
        logger.error(f"Error in send_habit_reminders: {e}")
        return f"Error: {e}"
@shared_task
def test_telegram_connection():
    """Тестовая задача для проверки связи с Telegram"""
    try:
        from django.conf import settings
        import requests
        
        url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/getMe"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            bot_info = response.json()
            bot_name = bot_info.get('result', {}).get('username', 'Unknown')
            logger.info(f"Telegram bot connected: @{bot_name}")
            return f"Connected to @{bot_name}"
        else:
            logger.error(f"Telegram connection failed: {response.status_code}")
            return f"Connection failed: {response.status_code}"
            
    except Exception as e:
        logger.error(f"Telegram connection error: {e}")
        return f"Error: {e}"
