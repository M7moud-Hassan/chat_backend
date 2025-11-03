from rest_framework import serializers

from core.customizations import CustomizeSerializer
from .models import DeviceUser, Notification

class DeviceAuthSerializer(serializers.Serializer):
    device_id = serializers.CharField(max_length=255)

    def validate_device_id(self, value):
        if not value:
            raise serializers.ValidationError("Device ID is required.")
        return value


class DeviceUserSerializer(CustomizeSerializer):
    class Meta:
        model = DeviceUser
        fields = ['id','device_id', 'is_active', 'created_at', 'last_login','is_staff']
        read_only_fields = ['id', 'created_at', 'last_login','is_staff']


class NotificationSerializer(CustomizeSerializer):
    class Meta:
        model=Notification
        fields=['id','is_read','title','data','description','type_data','type_notification','created','image']
        read_only_fields=['title','data','description']
        