"""Трансляция конфигурации в JSON."""

import json

from .evaluator import evaluate_tree
from .parser import parse_source

JSON_INDENT = 2


def translate(source: str) -> str:
    """Преобразовать конфигурацию в JSON."""
    syntax_tree = parse_source(source)
    result = evaluate_tree(syntax_tree)
    return json.dumps(
        result, ensure_ascii=False, indent=JSON_INDENT, allow_nan=False
    )
