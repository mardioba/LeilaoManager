import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from celery import Celery

app = Celery('leilao_manager')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
