from chat.filters import RoomFilter
from chat.models import AttachementChat, Room, UserMessages
from .serializers import AttachementChatSerializer, RemoveUserFromRoomSerializer, RoomSerializer, UpdateRoomSerializer, UserMessageSerializer
from core.customizations import  DefaultModelView, DefaultModelViewWithOwner
from core.pagination import DefaultPagination
# from chat.filters import RoomFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from core.response import custom_response
from rest_framework.response import Response


class RoomView(DefaultModelViewWithOwner):
    http_method_names = ['get', 'post','patch']
    serializer_class = RoomSerializer
    def get_serializer_class(self):
        if self.request.method == 'PATCH':
            return UpdateRoomSerializer
        return super().get_serializer_class()
    
    filter_backends = [DjangoFilterBackend, filters.SearchFilter,filters.OrderingFilter]
    filterset_class = RoomFilter
    pagination_class = DefaultPagination
    search_fields = ['name','users__first_name','users__last_name']
    ordering_fields = ['modified']

    queryset = Room.objects.all()
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Room.objects.all()
        else:
            return  Room.objects.filter(
            users=user
        
    )


class RemoveUserFromView(RoomView):
    http_method_names=['patch']
    def get_serializer_class(self):
        return RemoveUserFromRoomSerializer
    


class MessagesView(DefaultModelView):
    http_method_names = ['get']
    serializer_class=UserMessageSerializer
    pagination_class=DefaultPagination
    ordering_fields = ['created']
    def get_queryset(self):
        queryset = UserMessages.objects.filter(room=self.kwargs['room_pk'], user=self.request.user)
        queryset.filter(is_read=False).update(is_read=True)
        return queryset
    
    @action(detail=True, methods=['GET'])
    def make_message_read(self, request, *args, **kwargs):
        message = self.get_object()
        if message.user==request.user:
            message.is_read=True
            message.save()
            return Response(UserMessageSerializer(message).data)
        else:
            return custom_response(
                http_status=404,
                message=_("You are not allowed to read this message"),
                data={}
            )



class AttachementChatView(DefaultModelViewWithOwner):
    serializer_class = AttachementChatSerializer
    queryset = AttachementChat.objects.all()
