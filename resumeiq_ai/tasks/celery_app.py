import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
os.environ.setdefault('DJANGO_ENV', 'development')

from celery import Celery

app = Celery('resumeiq')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
