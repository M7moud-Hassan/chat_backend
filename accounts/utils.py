# myapp/utils.py

from django.utils import timezone
from .models import DeviceUser

def reconfigure_device(device_id):
    """
    Custom logic to reconfigure device on login/register.
    Example: update last_login, send config, set session, etc.
    """
    try:
        user = DeviceUser.objects.get(device_id=device_id)
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        # Add more logic: e.g., send MQTT, update config version, etc.
        print(f"[INFO] Reconfigured device: {device_id}")
    except DeviceUser.DoesNotExist:
        pass