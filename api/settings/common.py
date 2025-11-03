from pathlib import Path
from decouple import Config, RepositoryEnv
import os
import firebase_admin
from firebase_admin import credentials

from datetime import timedelta
BASE_DIR = Path(__file__).resolve().parent.parent.parent

ENV_FILE = '.prod.env' if os.getenv('DJANGO_ENV') == 'prod' else '.dev.env'
env_config = Config(RepositoryEnv(ENV_FILE))
SECRET_KEY=env_config('SECRET_KEY')
DEBUG=env_config('DEBUG', cast=bool)
ALLOWED_HOSTS=env_config('ALLOWED_HOSTS', cast=lambda v: [s.strip() for s in v.split(',')])

CUSTOM_APPS = [
    'accounts',
    'chat',
]

INSTALLED_APPS = [
    'daphne',
    'channels',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'drf_spectacular',
    'corsheaders',
    'celery',
    'django_celery_beat',
    'rest_framework',
    'rest_framework_simplejwt'
]+CUSTOM_APPS

ASGI_APPLICATION = 'api.asgi.application'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'api.urls'


TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


WSGI_APPLICATION = 'api.wsgi.application'
AUTH_USER_MODEL = 'accounts.DeviceUser'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / env_config('DB_NAME', default='db.sqlite3'),
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

AUTHENTICATION_BACKENDS = [
    'core.backends.DeviceIDBackend',
    'django.contrib.auth.backends.ModelBackend',
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema', 
}

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True

STATIC_URL = 'static/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


MEDIA_URL = '/media/'
MEDIA_ROOT = '/usr/src/app/media/'

IS_MONOLINGUAL=False

LOGGING_PREFIX_URLS = "/api/v1"
LOG_VIEWER_FILES_PATTERN = "*.log*"
LOG_VIEWER_FILES_DIR = os.path.join(MEDIA_ROOT, "logging/")
LOG_VIEWER_PAGE_LENGTH = 10
LOG_VIEWER_MAX_READ_LINES = 1000
LOG_VIEWER_FILE_LIST_MAX_ITEMS_PER_PAGE = 10
patterns = r"\]\d{3},\d{2}:\d{2}:\d{2} \d{2}-\d{2}-\d{4}\["
LOG_VIEWER_PATTERNS = patterns[::-1]
LOG_VIEWER_EXCLUDE_TEXT_PATTERN = None
LOG_VIEWER_FILE_LIST_TITLE = "Logging"
LOG_DIR = os.path.join(MEDIA_ROOT, 'logging')
os.makedirs(LOG_DIR, exist_ok=True)
# LOGGING = {
#         "version": 1,
#         "disable_existing_loggers": False,
#         "formatters": {
#             "verbose": {
#                 "format": "[{asctime}] ({levelname}) [{name}:{lineno}] {message}",
#                 "style": "{",
#             },
#         },
#         "handlers": {
#             "console": {
#                 "class": "logging.StreamHandler",
#                 "formatter": "verbose",
#             },
#             "api_file": {
#                 "class": "logging.handlers.TimedRotatingFileHandler",
#                 "filename": os.path.join(MEDIA_ROOT, "logging/api_debug.log"),
#                 "when": "D",
#                 "interval": 1,
#                 "formatter": "verbose",
#             },
#             "db_file": {
#                 "class": "logging.handlers.TimedRotatingFileHandler",
#                 "filename": os.path.join(MEDIA_ROOT, "logging/db_debug.log"),
#                 "when": "D",
#                 "interval": 1,
#                 "formatter": "verbose",
#             },
#         },
#         "root": {
#             "level": "WARNING",
#             "handlers": ["console"],
#         },
#         "loggers": {
#             "django": {
#                 "handlers": ["api_file"],
#                 "level": "WARNING",
#             },
#             "django.db.backends": {
#                 "handlers": ["db_file"],
#                 "level": "WARNING",
#                 "propagate": False,
#             },
#             "api_logging": {
#                 "handlers": ["api_file"],
#                 "level": "INFO",
#                 "propagate": False,
#             },
#         },
#     }


FCM_CREDENTIALS_PATH = env_config("FCM_CREDENTIALS_PATH", "")
firebase_json_path = os.path.join(BASE_DIR, 'firebase.json')
firebase_admin.initialize_app(credentials.Certificate(firebase_json_path))

#https
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = True
USE_X_FORWARDED_PORT = True

#swagger
SPECTACULAR_SETTINGS = {
    'TITLE': 'Caht API',
    'DESCRIPTION': 'Caht API',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'SCHEMA_PATH_PREFIX': '/api/v1/',
    'DEFAULT_SCHEMA_CLASS': 'core.custom_filter_Inspector.CustomAutoSchema',
    'COMPONENT_NO_READ_ONLY_REQUIRED': True,
    'AUTHENTICATION_WHITELIST': [
    'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'SWAGGER_UI_SETTINGS': {
        'deepLinking': True,
        'persistAuthorization': True, 
        'displayRequestDuration': True,
        'filter': True,
    },
    'SECURITY': [
        {
            'bearerAuth': [],
        }
    ],
    'SECURITY_DEFINITIONS': {
        'bearerAuth': {
            'type': 'http',
            'scheme': 'bearer',
            'bearerFormat': 'JWT',
        }
    },
}


APPEND_SLASH=False

# CELERY_BROKER_URL = f'redis://redis:6379/0'
# CELERY_RESULT_BACKEND = 'redis://redis:6379/0'
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/0"
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'
CELERY_TIMEZONE = 'UTC'

CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            # "hosts": [("redis://redis:6379/1")],
             "hosts": [("localhost", 6379)],
        },
    },
}


BASEURL=env_config("BASEURL", default="http://192.168.1.3:8000")



SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=60), 
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": True,
    "ALGORITHM": "HS256",
    "SIGNING_KEY": SECRET_KEY,
    "VERIFYING_KEY": None,
    "AUTH_HEADER_TYPES": ("Bearer",),
    "AUTH_HEADER_NAME": "HTTP_AUTHORIZATION",
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
}
