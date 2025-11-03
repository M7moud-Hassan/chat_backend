from accounts.models import Notification
from firebase_admin import messaging
from celery import shared_task
from accounts.serializers import NotificationSerializer
from core.logs import logs
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
channel_layer = get_channel_layer()
import json

def sendNotification(title, description, url, fci_token, data):
    try:
        json_payload = json.dumps(data, ensure_ascii=False)

        message = messaging.Message(
            token=fci_token,
            apns=messaging.APNSConfig(
                payload=messaging.APNSPayload(
                    aps=messaging.Aps(
                        alert=messaging.ApsAlert(
                            title=title,
                            body=description,
                        ),
                        sound="default",
                    )
                ),
                headers={
                    "apns-push-type": "alert",
                    "apns-priority": "10",
                }
            ),
            notification=messaging.Notification(
                title=title,
                body=description,
                image=url,
            ),
            data={
                "payload": json_payload
            },  # ✅ safe here now
        )

        response = messaging.send(message)
        print('✅ Successfully sent message:', response)

    except Exception as e:
        logs.log_info("Error sending notification: " + str(e))
        print('❌ Error sending message:', e)



@shared_task
def send_notification(pk):
    noti = Notification.objects.get(pk=pk)
    # if noti.owner:
    #     for token in noti.owner.fcm_tokens.all():
    sendNotification(title=noti.title,description=noti.description,data={'data':noti.data,'id_notification':noti.pk},fci_token=noti.owner.fcm_token,url="")
    message=NotificationSerializer(instance=noti).data
    topic=f"public" if noti.type_notification=='c' else f"user_{noti.owner.pk}_private"
    async_to_sync(channel_layer.group_send)(
        topic,
        {
            "type": "notify.notification",
            "message": message
        }
    )
