
import uuid
from rest_framework import serializers
from chat.models import AttachementChat, Message, Room, UserMessages
from core.customizations import CustomizeSerializer
from accounts.serializers import  DeviceUserSerializer as UserInfoSerializer
from drf_spectacular.utils import extend_schema_field
from django.utils.translation import gettext_lazy as _


class CommaSeparatedUUIDField(serializers.ListField):
    def to_internal_value(self, value):
        from accounts.models import DeviceUser as User
        if ',' in value[0]:
            data=value[0]
            data = data.strip('“”"\' ')
            uuids = data.split(',')
            users = []
            for uid in uuids:
                stripped_uid = uid.strip()
                try:
                    uuid.UUID(stripped_uid)
                    user = User.objects.get(id=stripped_uid)
                    users.append(user)
                except User.DoesNotExist:
                    raise serializers.ValidationError(_(f"User with ID {stripped_uid} does not exist."))
                except ValueError:
                    raise serializers.ValidationError(_(f"{stripped_uid} is not a valid UUID."))
            return users
        else:
            return super().to_internal_value(value)
    

class AttachementChatSerializer(CustomizeSerializer):
    class Meta:
        model = AttachementChat
        fields = ['id', 'file']
        read_only_fields = ['id']

class LastMessageSerializer(CustomizeSerializer):
    attachment=AttachementChatSerializer(read_only=True, context={'response': True})
    class Meta:
        model = Message
        fields = ['id', 'content','attachment','created']

class UserLastMessageSerializer(CustomizeSerializer):
    message=LastMessageSerializer(read_only=True, context={'response': True})
    class Meta:
        model = UserMessages
        fields = ['id','message', 'is_read',]

class RoomSerializer(CustomizeSerializer):
    users = UserInfoSerializer(many=True, read_only=True, context={'response': True})
    last_message=serializers.SerializerMethodField()
    num_messages_not_seen=serializers.SerializerMethodField()
    class Meta:
        model = Room
        fields = ['id', 'users','name','last_message','num_messages_not_seen','image','assign_to']
        read_only_fields = ['id']


    
    @extend_schema_field(UserLastMessageSerializer)
    def get_last_message(self, obj):
        last_message = obj.room_messages.order_by('-created').first()
        return UserLastMessageSerializer(last_message, context={'response': True,'request':self.context['request']}).data if last_message else None
    @extend_schema_field(serializers.IntegerField)
    def get_num_messages_not_seen(self,obj):
        user= self.context['request'].user
        message = obj.room_messages.filter(is_read=False,user=user).count()
        return message
    

class UpdateRoomSerializer(RoomSerializer):
    class Meta:
        model = Room
        fields = ['id','name','image','assign_to']
        read_only_fields = ['id']
    
class RemoveUserFromRoomSerializer(RoomSerializer):
    class Meta:
        model = Room
        fields = ['id','users']
        read_only_fields = ['id']

    def update(self, instance, validated_data):
        users = validated_data.pop('users')
        room = super().update(instance, validated_data)
        for user in users:
            if user == self.context['request'].user.id:
                raise serializers.ValidationError(_("You cannot remove yourself from the room."))
            if user not in room.users.values_list('id', flat=True):
                raise serializers.ValidationError(_(f"User {user} is not in the room."))
        room.users.remove(*users)
        return room



class RoomInfoSerializer(RoomSerializer):
    class Meta:
        model = Room
        fields = ['id', 'name','image','last_message','num_messages_not_seen']
        read_only_fields = ['id']




class MessageSerializer(CustomizeSerializer):
    user=UserInfoSerializer(read_only=True, context={'response': True})
    room=RoomInfoSerializer(read_only=True, context={'response': True})
    attachment=AttachementChatSerializer(read_only=True, context={'response': True})
    class Meta:
        model = Message
        fields = ['id','user', 'room', 'content','attachment','created']
        read_only_fields = ['user', 'room','content','created','attachment']


class UserMessageSerializer(CustomizeSerializer):
    message=MessageSerializer(read_only=True, context={'response': True})
    room=RoomInfoSerializer(read_only=True, context={'response': True})
    class Meta:
        model = UserMessages
        fields = ['id','message', 'is_read','room']
        read_only_fields = ['id','user', 'room']

