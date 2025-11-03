from __future__ import absolute_import, unicode_literals
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings.test' if os.getenv('DJANGO_ENV')=='test' else 'api.settings.prod' if os.getenv('DJANGO_ENV')=='prod' else 'api.settings.dev')

app = Celery('api')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()