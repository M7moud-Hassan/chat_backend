from django.db.models.signals import post_save
from django.dispatch import receiver
from core.tasks import send_notification
from accounts.models import Notification
from django.db import transaction
@receiver(post_save, sender=Notification)
def create_notification(sender, instance, created, **kwargs):
    if created:
        transaction.on_commit(lambda: send_notification.delay(instance.pk))
