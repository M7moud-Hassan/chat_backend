import os
import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils.translation import gettext_lazy as _


from core.basic.model import BaseModel

class DeviceUserManager(BaseUserManager):
    def create_user(self, device_id, password=None, **extra_fields):
        if not device_id:
            raise ValueError("Device ID is required")
        user = self.model(device_id=device_id, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, device_id, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(device_id, password, **extra_fields)


class DeviceUser(AbstractBaseUser, PermissionsMixin):
    device_id = models.CharField(max_length=255, unique=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)
    open_messagener = models.BooleanField(default=False)
    online = models.BooleanField(default=False)
    fcm_token=models.TextField(null=True,blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    USERNAME_FIELD = 'device_id'
    REQUIRED_FIELDS = []

    objects = DeviceUserManager()

    def __str__(self):
        return self.device_id
    
def upload_notification(instance, filename):
    ext = filename.split('.')[-1]
    new_filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('uploads', 'notifications', new_filename)

class Notification(BaseModel):
    type_notification = models.CharField(
        max_length=1,
        choices=(
            ('c', _('public')),
            ('p', _('private')),
        ),
        default='p'
    )
    type_data = models.CharField(
        max_length=1,
        choices=(
            ('n', _('notification')),
            ('c', _('chat')),

        ),
        default='t'
    )
 
    owner = models.ForeignKey(DeviceUser, on_delete=models.PROTECT,null=True, blank=True)
    is_read=models.BooleanField(default=False)
    title=models.CharField(max_length=225)
    data=models.JSONField(null=True,blank=True)
    description=models.CharField(max_length=500,default='')
    image=models.ImageField(upload_to=upload_notification,default='uploads/notifications/default.png')
