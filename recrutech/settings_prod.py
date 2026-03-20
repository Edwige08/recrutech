from .settings import *
import os

# Sécurité
DEBUG = False
SECRET_KEY     = os.environ['SECRET_KEY']
ALLOWED_HOSTS  = os.environ.get('ALLOWED_HOSTS', '').split(',')

# Base de données PostgreSQL (Azure)
DATABASES = {
    'default': {
        'ENGINE':   'django.db.backends.postgresql',
        'NAME':     os.environ['DB_NAME'],
        'USER':     os.environ['DB_USER'],
        'PASSWORD': os.environ['DB_PASSWORD'],
        'HOST':     os.environ['DB_HOST'],
        'PORT':     os.environ.get('DB_PORT', '5432'),
        'OPTIONS':  {'sslmode': 'require'},  # obligatoire sur Azure
    }
}

# Fichiers statiques via WhiteNoise
MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')
STATIC_ROOT    = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Sécurité HTTPS
# SECURE_SSL_REDIRECT         = True
SECURE_HSTS_SECONDS         = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SESSION_COOKIE_SECURE       = True
CSRF_COOKIE_SECURE          = True