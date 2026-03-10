import os
import sys
import traceback

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'epilots.settings')

try:
    import django
    django.setup()
    print("Django setup OK")
except Exception as e:
    print("DJANGO SETUP ERROR:", e)
    traceback.print_exc()
    sys.exit(1)

try:
    from django.core.management import call_command
    call_command('check')
    print("Django check OK")
except Exception as e:
    print("DJANGO CHECK ERROR:", e)
    traceback.print_exc()
