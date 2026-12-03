#!/usr/bin/env python
"""Утилита командной строки для работы с проектом «Ресторан»."""
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "restaurant_project.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Не удалось импортировать Django. Проверьте, что он установлен "
            "и доступен в выбранном интерпретаторе Python."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
