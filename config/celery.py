import os
from celery import Celery
from celery.schedules import crontab

# Устанавливаем настройки Django по умолчанию
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')

# Загружаем конфигурацию из настроек Django
app.config_from_object('django.conf:settings', namespace='CELERY')

# Автоматически находим задачи в приложениях
app.autodiscover_tasks()

# Расписание периодических задач
app.conf.beat_schedule = {
    'send-habit-reminders-every-15-minutes': {
        'task': 'tg_bot.tasks.send_habit_reminders',
        'schedule': crontab(minute='*/15'),  # Каждые 15 минут
    },
}

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
