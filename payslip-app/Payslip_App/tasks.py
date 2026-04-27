# payslip_app/tasks.py
from celery import Celery
from flask import Flask
from .config import AppConfig
import logging

logger = logging.getLogger(__name__)

def make_celery(app: Flask) -> Celery:
    """
    إنشاء وتهيئة تطبيق Celery مع ربطه بسياق تطبيق Flask.
    """
    celery = Celery(
        app.import_name,
        backend=AppConfig.CELERY_RESULT_BACKEND,
        broker=AppConfig.CELERY_BROKER_URL,
    )

    celery.conf.update(app.config)

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery