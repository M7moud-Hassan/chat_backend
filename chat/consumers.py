import json
from channels.generic.websocket import AsyncWebsocketConsumer
from accounts.models import Notification
from chat.models import AttachementChat, Message, UserMessages
from channels.db import database_sync_to_async
from chat.serializers import MessageSerializer, UserMessageSerializer
from django.contrib.auth import get_user_model
from asgiref.sync import sync_to_async
from django.conf import settings
from core.response import custom_response
from django.utils.translation import gettext_lazy as _

User = get_user_model()

class WebSocketRequest:
    def build_absolute_uri(self, url):
        return f"{settings.BASEURL}{url}"


@database_sync_to_async
def is_user_in_room(user, room):
    return room.users.filter(pk=user.pk).exists()

@database_sync_to_async
def store_message(user, room, message, file):
    attachment = None
    if file:
        attachment = AttachementChat.objects.filter(pk=file, owner=user).first()
    message = Message.objects.create(user=user, content=message, attachment=attachment)
    for use in room.users.all():
        # Fetch fresh user instance from DB to get latest status
        user_instance = User.objects.get(id=use.id)
        is_read = user_instance.open_messagener
        user_message = UserMessages.objects.create(
            user=user_instance,
            room=room,
            message=message,
            is_read=is_read
        )
        if not is_read and user_instance != user:
            mock_request = WebSocketRequest()
            mock_request.user=user_instance
            Notification.objects.create(
                owner=user_instance,
                title=_(f"رسالة جديدة "),
                description=message.content,
                type_notification='p',
                type_data='c',
                data=UserMessageSerializer(user_message, context={'response': True, 'request': mock_request}).data,
            )
    return message

@database_sync_to_async
def update_read_message(user, room):
    UserMessages.objects.filter(user=user, room=room, is_read=False).update(is_read=True)

class ChatConsumer(AsyncWebsocketConsumer):
    token = None
    
    async def check_authentication(self):
        if self.scope["user"].is_anonymous:
            await self.close(code=4001)
            return
        self.token = self.scope['token']

    async def connect(self):
        await self.check_authentication()
        self.room_uuid = self.scope['url_route']['kwargs']['room_uuid']
        self.room_group_name = f'chat_{self.room_uuid}'
        self.room = self.scope['room']
        self.user = self.scope['user']
        
        if not self.room or not self.user.is_authenticated or not await is_user_in_room(self.user, self.room):
            await self.close()
            return
            
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await update_read_message(self.user, self.room)
        await self.update_user_status(True)  # Update DB immediately
        await self.accept(subprotocol=f"token-{self.token}")
    
    async def get_user(self, user_id):
        return await User.objects.aget(id=user_id)

    async def disconnect(self, close_code):
        await self.update_user_status(False)  # Update DB immediately
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        try:
            await self.check_authentication()
            text_data_json = json.loads(text_data)
            message = text_data_json.get('message')
            file = text_data_json.get('attachment')
            
            if not message and not file:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'error_message',
                        'error': custom_response(
                            message=_('Either a message or an attachment must be provided.'),
                            http_status=404,
                            is_serilzer=True
                        ),
                    }
                )
                return

            # Get fresh user instance before storing message
            self.user = await self.get_user(self.user.id)
            stored_message = await store_message(self.user, self.room, message, file)
            
            mock_request = WebSocketRequest()
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': MessageSerializer(
                        stored_message, 
                        context={'response': True, 'request': mock_request}
                    ).data,
                }
            )
        except Exception as e:
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'error_message',
                    'error': custom_response(
                        message=str(e), 
                        http_status=500, 
                        is_serilzer=True
                    ),
                }
            )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({'message': event['message']}))

    async def error_message(self, event):
        await self.send(text_data=json.dumps({'error': event['error']}))

    @sync_to_async
    def update_user_status(self, online_status):
        """Properly update user status in database"""
        User.objects.filter(id=self.user.id).update(open_messagener=online_status)

class PushNotification(AsyncWebsocketConsumer):
    token = None
    
    async def connect(self):
        self.user = self.scope['user']
        self.user_group_name1 = None
        self.user_group_name2 = 'public'
        
        if self.user.is_authenticated:
            await self.update_user_status(True)
            self.token = self.scope['token']
            self.user_group_name1 = f"user_{self.user.pk}_private"
            await self.accept(subprotocol=f"token-{self.token}")
        else:
            await self.accept()
            
        if self.user_group_name1:
            await self.channel_layer.group_add(
                self.user_group_name1,
                self.channel_name
            )

        await self.channel_layer.group_add(
            self.user_group_name2,
            self.channel_name
        )

    async def disconnect(self, close_code):
        if self.user.is_authenticated:
            await self.update_user_status(False)

    @sync_to_async
    def update_user_status(self, online_status):
        """Properly update online status in database"""
        User.objects.filter(id=self.user.id).update(online=online_status)
    

    async def notify_notification(self, event):
        await self.send(text_data=json.dumps(event['message']))