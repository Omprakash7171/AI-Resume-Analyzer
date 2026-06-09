#!/usr/bin/env python
import os
import sys

GTK_DIR = os.path.join(os.environ.get('SystemDrive', 'C:'), os.sep, 'GTK', 'bin')
if os.path.isdir(GTK_DIR):
    os.add_dll_directory(GTK_DIR)

def main():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'resumeiq_ai'))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    os.environ.setdefault('DJANGO_ENV', 'development')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django."
        ) from exc
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
