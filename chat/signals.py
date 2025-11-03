from django.db.models.signals import post_save
from django.dispatch import receiver

from accounts.models import DeviceUser
from chat.models import Room
@receiver(post_save, sender=Room)
def create_room(sender, instance, created, **kwargs):
    if created:
        admin_users=DeviceUser.objects.filter(is_staff=True)
        instance.users.add(*admin_users)
        instance.users.add(instance.owner)
