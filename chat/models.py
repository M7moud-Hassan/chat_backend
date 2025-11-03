import os
import uuid
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models
from core.basic.model import BaseModel
from django.utils.translation import gettext_lazy as _
User = get_user_model()

class UserMessages(BaseModel):
    class Meta:
        ordering = ['-created']
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='users_messages')
    room=models.ForeignKey('Room',on_delete=models.CASCADE,related_name='room_messages')
    message=models.ForeignKey('Message',on_delete=models.CASCADE,related_name='message_users',null=True,blank=True)
    is_read=models.BooleanField(default=False)
    def save(self, *args, **kwargs):
        self.room.num_messages = models.F('num_messages') + 1
        self.room.save()
        return super().save(*args, **kwargs)
    def __str__(self):
        return f'{self.user} : [{self.created}]'


def upload_to(instance, filename):
    ext = filename.split('.')[-1]
    new_filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('uploads', 'rooms', new_filename)
class Room(BaseModel):
    class Meta:
        ordering = ['-modified']
    owner=models.ForeignKey(User, on_delete=models.CASCADE,related_name='owner_rooms', null=True, blank=True)
    id=models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name=models.CharField(max_length=255, null=True, blank=True)
    users=models.ManyToManyField(User, related_name='users_rooms', blank=True)
    image=models.ImageField(upload_to=upload_to,default=os.path.join(settings.MEDIA_ROOT, 'rooms', 'default_room_image.png'))
    num_messages=models.BigIntegerField(default=0)
    assign_to=models.ForeignKey(User,on_delete=models.CASCADE,related_name='assign_to', null=True, blank=True)

    def __str__(self):
        return str(self.id)

    
class Message(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE,related_name='owner')
    content = models.TextField(null=True,blank=True)
    attachment = models.ForeignKey('AttachementChat', on_delete=models.CASCADE, null=True, blank=True)
    def clean(self):
        if not self.content and not self.attachment:
            raise ValueError(_("Either 'content' or 'attachment' must be provided."))
    def __str__(self):
        return f'{self.user}: {self.content} [{self.created}]'
    
def upload_to_uuid(instance, filename):
    ext = filename.split('.')[-1]
    new_filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('uploads', 'attachments', new_filename)

class AttachementChat(BaseModel):
    file=models.FileField(upload_to=upload_to_uuid)
    owner=models.ForeignKey(User, on_delete=models.CASCADE,related_name='owner_attachment', null=True, blank=True)

