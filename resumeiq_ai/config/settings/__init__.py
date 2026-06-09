import os
from split_settings.tools import include

_env = os.environ.get('DJANGO_ENV', 'development')

_base_settings = [
    'base.py',
]

if _env == 'production':
    _base_settings.append('production.py')
else:
    _base_settings.append('development.py')

include(*_base_settings)
