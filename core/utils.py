from rest_framework_simplejwt.tokens import RefreshToken
from datetime import datetime
from accounts.serializers import DeviceUserSerializer
def get_tokens(device,request):
    refresh = RefreshToken.for_user(device)
    user_data = DeviceUserSerializer(device,context={'request': request,'response':True}).data
    access_expiration = datetime.utcfromtimestamp(refresh.access_token['exp'])
    access_rfr = datetime.utcfromtimestamp(refresh['exp'])
    token = {
        'refresh': {
            'token': str(refresh),
            'expire_at': str(access_rfr),
            'token_type': 'refresh'
        },
        'access': {
            'token': str(refresh.access_token),
            'expire_at': str(access_expiration),
            'token_type': 'access'
        },
        "token_type": "Bearer",
        **user_data
    }
    return token