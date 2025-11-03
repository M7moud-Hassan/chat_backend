from django.contrib.auth.backends import ModelBackend
from accounts.models import DeviceUser

class DeviceIDBackend(ModelBackend):
    def authenticate(self, request, device_id=None, **kwargs):
        try:
            user = DeviceUser.objects.get(device_id=device_id, is_active=True)
            return user
        except DeviceUser.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return DeviceUser.objects.get(pk=user_id)
        except DeviceUser.DoesNotExist:
            return None