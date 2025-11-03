from accounts.models import DeviceUser
from asgiref.sync import sync_to_async
from rest_framework_simplejwt.authentication import JWTAuthentication

from chat.models import Room
from channels.db import database_sync_to_async
def get_user(user_id):
        return DeviceUser.objects.filter(device_id=user_id,is_active=True).first()
        

@database_sync_to_async
def get_room(room_uuid):
    try:
        return Room.objects.get(id=room_uuid)
    except Room.DoesNotExist:
        return None
    


from  api.settings.common import env_config
class JWTWebSocketMiddleware:
    def __init__(self, app):
        self.app = app


    async def __call__(self, scope, receive, send):
        if scope['type'] != 'websocket':
            await send({"type": "websocket.close"})
            return
        subprotocols = scope.get("subprotocols", [])
        token = None
        for protocol in subprotocols:
            if protocol.startswith("token-"):
                token = protocol.split("token-")[1]
                scope['token']=token

                break

        if not token:
            await send({"type": "websocket.close", "code": 4403}) #not authorized
            return

        try:
            authenticator = JWTAuthentication()
            validated_token = await sync_to_async(authenticator.get_validated_token)(token)
            user = await sync_to_async(authenticator.get_user)(validated_token)
            if user is None:
                await send({"type": "websocket.close", "code": 4403})   #not authorized
                return
            scope['user'] = user
        except Exception as e:
            await send({"type": "websocket.close", "code": 4403})  #not authorized
            return
        try:
            params = scope['path'].split('/')[-2]
        except IndexError:
            await send({"type": "websocket.close", "code": 4400})  #not room not found
            return
        try:
            room = await get_room(params)
        except Exception as e:
            await send({"type": "websocket.close", "code": 4400}) #not room not found
            return
        scope['room'] = room
        return await self.app(scope, receive, send)
    
