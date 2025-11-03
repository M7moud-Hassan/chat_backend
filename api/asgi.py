import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
import chat.routing
from core.middleware import JWTWebSocketMiddleware

print("ASGI server starting...")
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings.test' if os.getenv('DJANGO_ENV')=='test' else 'api.settings.prod' if os.getenv('DJANGO_ENV')=='prod' else 'api.settings.dev')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": JWTWebSocketMiddleware(
        URLRouter(
            chat.routing.websocket_urlpatterns
        )
    ),
})