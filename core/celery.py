# core/celery.py
import os
from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

app = Celery('core')

# Load task modules from all registered Django apps.
# # should have a `CELERY_` prefix in settings.py.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks in all installed apps (like your 'judge' app)
app.autodiscover_tasks()

# Scheduled jobs (run with: celery -A core beat)
from celery.schedules import crontab  # noqa: E402

app.conf.beat_schedule = {
    'expire-stale-submissions': {
        'task': 'judge.tasks.expire_stale_submissions',
        'schedule': 60.0,
    },
    'reset-ai-quota-daily': {
        'task': 'judge.tasks.reset_ai_quota',
        'schedule': crontab(hour=0, minute=0),  # midnight UTC
    },
}
