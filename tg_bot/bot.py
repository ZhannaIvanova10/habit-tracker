import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self):
        self.token = settings.TELEGRAM_BOT_TOKEN
        self.api_url = f"https://api.telegram.org/bot{self.token}"
    
    def send_message(self, chat_id, text):
        """Отправка сообщения пользователю"""
        try:
            url = f"{self.api_url}/sendMessage"
            payload = {
                'chat_id': chat_id,
                'text': text,
                'parse_mode': 'HTML'
            }
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error sending message to {chat_id}: {e}")
            return None
    
    def send_habit_reminder(self, chat_id, habit):
        """Отправка красивого напоминания о привычке"""
        # Определяем эмодзи в зависимости от типа привычки
        emoji = "🎯" if not habit.is_pleasant else "✨"
        
        message = f"""
{emoji} <b>Напоминание о привычке!</b>

📋 <b>Действие:</b> {habit.action}
📍 <b>Место:</b> {habit.place}
⏰ <b>Время:</b> {habit.time.strftime('%H:%M')}
⏱ <b>Длительность:</b> {habit.duration} сек.
📊 <b>Периодичность:</b> {habit.get_period_display()}
"""
        # Добавляем информацию о вознаграждении или связанной привычке
        if habit.reward:
            message += f"🎁 <b>Вознаграждение:</b> {habit.reward}\n"
        elif habit.related_habit:
            message += f"🔄 <b>После выполнения:</b> {habit.related_habit.action}\n"
        
        message += "\n💪 <b>Не забудьте выполнить привычку!</b>"
        
        return self.send_message(chat_id, message.strip())

bot = TelegramBot()
