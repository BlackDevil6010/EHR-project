"""
Django settings for MediLink EHR project.
Hardened for production safety, environment configuration, secure secrets, and strict CORS.
"""

from pathlib import Path
import os
import sys
from datetime import timedelta
from django.core.exceptions import ImproperlyConfigured

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent

# Load environment variables from .env file (check backend/.env then root .env)
try:
    from dotenv import load_dotenv
    env_paths = [BASE_DIR / '.env', ROOT_DIR / '.env']
    for p in env_paths:
        if p.exists():
            load_dotenv(p)
            break
except ImportError:
    pass

# Determine Environment & Debug
ENVIRONMENT = os.environ.get('ENVIRONMENT', 'development').lower()
DEBUG_STR = os.environ.get('DEBUG', 'True' if ENVIRONMENT == 'development' else 'False')
DEBUG = DEBUG_STR.strip().lower() in ('true', '1', 'yes')

# Secret Key Management
DEFAULT_DEV_SECRET = 'django-insecure-(n7m+a3*p6=5$&xlk=$%yv@)#$i^r39zm67cp2#x5rzxjz@w@t'
SECRET_KEY = os.environ.get('SECRET_KEY')

if not SECRET_KEY:
    if not DEBUG or ENVIRONMENT == 'production':
        raise ImproperlyConfigured("CRITICAL: SECRET_KEY environment variable is required and must not be empty in production.")
    SECRET_KEY = DEFAULT_DEV_SECRET
elif SECRET_KEY == DEFAULT_DEV_SECRET and (not DEBUG or ENVIRONMENT == 'production'):
    raise ImproperlyConfigured("CRITICAL: Insecure development SECRET_KEY detected in production configuration. Rotate immediately.")

# Allowed Hosts
ALLOWED_HOSTS_ENV = os.environ.get('ALLOWED_HOSTS')
if ALLOWED_HOSTS_ENV:
    ALLOWED_HOSTS = [h.strip() for h in ALLOWED_HOSTS_ENV.split(',') if h.strip()]
elif DEBUG:
    ALLOWED_HOSTS = ['localhost', '127.0.0.1', '[::1]']
else:
    raise ImproperlyConfigured("CRITICAL: ALLOWED_HOSTS environment variable must be explicitly defined when DEBUG=False.")

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'users',
    'patients',
    'records',
    'consent',
    'audit',
    'fhir',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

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

WSGI_APPLICATION = 'config.wsgi.application'

# Database Configuration
if os.environ.get('DATABASE_URL'):
    import dj_database_url
    DATABASES = {
        'default': dj_database_url.config(
            default=os.environ.get('DATABASE_URL'),
            conn_max_age=600,
            ssl_require=True,
        )
    }
elif os.environ.get('DB_HOST'):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': os.environ.get('DB_NAME', 'medilink'),
            'USER': os.environ.get('DB_USER', 'root'),
            'PASSWORD': os.environ.get('DB_PASSWORD', 'root'),
            'HOST': os.environ.get('DB_HOST', 'mysql'),
            'PORT': os.environ.get('DB_PORT', '3306'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# Strict CORS & CSRF Configuration
CORS_ALLOW_ALL_ORIGINS = False

cors_origins_env = os.environ.get('CORS_ALLOWED_ORIGINS')
if cors_origins_env:
    CORS_ALLOWED_ORIGINS = [o.strip() for o in cors_origins_env.split(',') if o.strip()]
else:
    # Explicit trusted local dev origins
    CORS_ALLOWED_ORIGINS = [
        'http://localhost:5173',
        'http://127.0.0.1:5173',
    ]

CORS_ALLOW_CREDENTIALS = True

from corsheaders.defaults import default_headers
CORS_ALLOW_HEADERS = list(default_headers) + [
    "x-csrftoken",
    "x-doctor-id",  # Permitted in CORS preflight for cached clients; ignored server-side in favor of JWT identity
]

csrf_origins_env = os.environ.get('CSRF_TRUSTED_ORIGINS')
if csrf_origins_env:
    CSRF_TRUSTED_ORIGINS = [o.strip() for o in csrf_origins_env.split(',') if o.strip()]
else:
    CSRF_TRUSTED_ORIGINS = list(dict.fromkeys([
        'http://localhost:5173',
        'http://127.0.0.1:5173',
        'http://localhost:8000',
        'http://127.0.0.1:8000',
        *CORS_ALLOWED_ORIGINS,
    ]))

# Service-to-Service Internal Authentication Key
DEFAULT_DEV_INTERNAL_KEY = 'medilink-dev-internal-service-key'
INTERNAL_SERVICE_KEY = os.environ.get('INTERNAL_SERVICE_KEY')
if not INTERNAL_SERVICE_KEY:
    if not DEBUG or ENVIRONMENT == 'production':
        raise ImproperlyConfigured("CRITICAL: INTERNAL_SERVICE_KEY environment variable is required in production.")
    INTERNAL_SERVICE_KEY = DEFAULT_DEV_INTERNAL_KEY
elif INTERNAL_SERVICE_KEY == DEFAULT_DEV_INTERNAL_KEY and (not DEBUG or ENVIRONMENT == 'production'):
    raise ImproperlyConfigured("CRITICAL: Default development INTERNAL_SERVICE_KEY cannot be used in production.")

# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'users.authentication.BlacklistAwareJWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
}

CELERY_BROKER_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')

# Security Headers & Cookie Flags
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'
SECURE_CONTENT_TYPE_NOSNIFF = True

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# HTTPS configuration if ENABLE_HTTPS=True is set
ENABLE_HTTPS = os.environ.get('ENABLE_HTTPS', 'False').lower() in ('true', '1', 'yes')
if ENABLE_HTTPS:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# Password validation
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

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
AUTH_USER_MODEL = 'users.User'
