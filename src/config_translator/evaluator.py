"""Вычисление констант и преобразование дерева в Python-значения."""

import json
import re

from lark import Tree

from .errors import EvaluationError


REFERENCE_PATTERN = re.compile(r"\^\[([a-zA-Z]+)\]")


def evaluate_tree(tree: Tree) -> dict:
    """Вычислить объявления по порядку и вернуть корневой словарь."""
    constants = {}
    root = None
    for node in tree.children:
        if node.data == "declaration":
            _evaluate_declaration(node, constants)
        else:
            root = _evaluate_value(node, constants)
    if root is None:
        raise EvaluationError("Корневой словарь не найден.")
    return root


def _evaluate_declaration(node: Tree, constants: dict) -> None:
    """Вычислить объявление и сохранить значение константы."""
    name = str(node.children[0])
    if name in constants:
        raise EvaluationError(f"Константа '{name}' объявлена повторно.")
    constants[name] = _evaluate_value(node.children[1], constants)


def _evaluate_dictionary(node: Tree, constants: dict) -> dict:
    """Преобразовать пары словаря, проверяя уникальность ключей."""
    result = {}
    for pair in node.children:
        key = str(pair.children[0])
        if key in result:
            raise EvaluationError(f"Ключ '{key}' указан повторно.")
        result[key] = _evaluate_value(pair.children[1], constants)
    return result


def _evaluate_value(node, constants: dict):
    """Преобразовать узел значения в соответствующий объект Python."""
    if not isinstance(node, Tree):
        return _evaluate_token(str(node), constants)
    if node.data == "number":
        return _parse_number(str(node.children[0]))
    if node.data == "string":
        return _parse_string(str(node.children[0]))
    if node.data == "empty_dictionary":
        return {}
    if node.data == "populated_dictionary":
        return _evaluate_dictionary(node, constants)
    if node.data == "reference":
        return _resolve_reference(str(node.children[0]), constants)
    raise EvaluationError(f"Неизвестная конструкция: {node.data}.")


def _resolve_reference(reference: str, constants: dict):
    """Найти ранее объявленную константу по ссылке."""
    match = REFERENCE_PATTERN.fullmatch(reference)
    if not match:
        raise EvaluationError(f"Некорректная ссылка: {reference}.")
    name = match.group(1)
    if name not in constants:
        raise EvaluationError(f"Константа '{name}' не объявлена.")
    return constants[name]


def _parse_number(value: str):
    """Преобразовать числовой токен в число с плавающей точкой."""
    try:
        return float(value)
    except ValueError as error:
        raise EvaluationError(f"Некорректное число: {value}.") from error


def _parse_string(value: str) -> str:
    """Декодировать строковый токен с обработкой escape-последовательностей."""
    content = value[2:-1]
    try:
        return json.loads(f'"{content}"')
    except json.JSONDecodeError as error:
        raise EvaluationError("Некорректная строка.") from error
