from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import login
from drf_spectacular.utils import extend_schema, OpenApiExample
from rest_framework.decorators import action
from core.customizations import DefaultModelView
from core.utils import get_tokens
from .serializers import DeviceAuthSerializer, DeviceUserSerializer
from .models import DeviceUser, Notification
from .utils import reconfigure_device
from rest_framework.permissions import AllowAny

class DeviceLoginRegisterView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    @extend_schema(
        request=DeviceAuthSerializer,
        responses={
            200: DeviceUserSerializer,
            400: {"type": "object", "properties": {"device_id": {"type": "string"}}},
        },
        examples=[
            OpenApiExample(
                'Valid Request',
                value={'device_id': 'device_abc_123'},
                request_only=True,
            ),
        ],
        description="Authenticate device by ID. Auto-registers if not exists. Always triggers reconfiguration.",
        summary="Device Login/Register (Unified)",
    )
    def post(self, request):
        serializer = DeviceAuthSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        device_id = serializer.validated_data['device_id']
        user, created = DeviceUser.objects.get_or_create(device_id=device_id)
        reconfigure_device(device_id)
        user.ip_address = request.META.get('REMOTE_ADDR')
        user.save()
        login(request, user, backend='core.backends.DeviceIDBackend')
        user_serializer = get_tokens(user,request)

        return  Response(user_serializer)
    

class AccountsView(DefaultModelView):
    http_method_names = ['get','post']
    serializer_class = DeviceUserSerializer
    queryset = DeviceUser.objects.filter(is_staff=True)
    @action(detail=False, methods=['post'], url_path='update-fcm-token')
    def update_fcm_token(self, request):
        """
        Update FCM token for a given device_id.
        Example body:
        {
            "device_id": "abc123",
            "fcm_token": "new-token-value"
        }
        """
        device_id = request.data.get('device_id')
        fcm_token = request.data.get('fcm_token')

        if not device_id or not fcm_token:
            return Response(
                {"detail": "device_id and fcm_token are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            device_user = DeviceUser.objects.get(device_id=device_id)
            device_user.fcm_token = fcm_token
            device_user.save()
            return Response(
                {"detail": "FCM token updated successfully."},
                status=status.HTTP_200_OK
            )
        except DeviceUser.DoesNotExist:
            return Response(
                {"detail": "Device not found."},
                status=status.HTTP_404_NOT_FOUND
            )