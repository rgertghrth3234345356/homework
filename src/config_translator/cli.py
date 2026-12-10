"""Интерфейс командной строки транслятора."""

import argparse
import sys
from pathlib import Path

from .errors import ConfigError
from .translator import translate


def _arguments() -> argparse.Namespace:
    """Разобрать пути файлов."""
    parser = argparse.ArgumentParser(
        description="Транслятор варианта №5 в JSON."
    )
    parser.add_argument("input", help="Входная конфигурация")
    parser.add_argument("output", help="Выходной файл JSON")
    return parser.parse_args()


def main() -> int:
    """Выполнить трансляцию и вернуть код завершения."""
    arguments = _arguments()
    try:
        source = Path(arguments.input).read_text(encoding="utf-8")
        result = translate(source)
        Path(arguments.output).write_text(
            result + "\n", encoding="utf-8"
        )
    except (OSError, ConfigError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    print(f"JSON успешно записан: {arguments.output}")
    return 0
