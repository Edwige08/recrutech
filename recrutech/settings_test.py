from .settings import *

# Désactive debug_toolbar pendant les tests —
# son middleware interfère avec le client de test pytest
INSTALLED_APPS = [app for app in INSTALLED_APPS if app != 'debug_toolbar']
MIDDLEWARE = [m for m in MIDDLEWARE if 'debug_toolbar' not in m]

# Active les logs de requêtes SQL sans debug_toolbar
DEBUG = True