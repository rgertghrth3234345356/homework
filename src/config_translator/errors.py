"""Исключения транслятора."""


class ConfigError(Exception):
    """Базовая ошибка конфигурации."""


class EvaluationError(ConfigError):
    """Ошибка вычисления константы."""
