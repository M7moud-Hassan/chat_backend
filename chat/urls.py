from rest_framework_nested import routers
from .views import *
router = routers.DefaultRouter()
router.register('room', RoomView , basename='room')
router.register('remove-user-room', RemoveUserFromView , basename='remove-user')
router.register('attachment', AttachementChatView , basename='attachment')
meaages_router = routers.NestedDefaultRouter(router, r'room', lookup='room')
meaages_router.register('messages', MessagesView, basename='messages')
urlpatterns=router.urls+meaages_router.urls