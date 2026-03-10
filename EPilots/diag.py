import sys
import os

try:
    import django
    print(f"Django found: {django.get_version()}")
except ImportError:
    print("Django NOT found")

print(f"Python version: {sys.version}")
print(f"Current Directory: {os.getcwd()}")
