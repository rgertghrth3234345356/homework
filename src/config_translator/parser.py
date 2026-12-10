"""Синтаксический анализ входного конфигурационного языка."""

from pathlib import Path

from lark import Lark, UnexpectedInput

from .errors import ConfigError

GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
ERROR_CONTEXT_SPAN = 35


def build_parser() -> Lark:
    """Создать LALR-парсер на основе грамматики Lark."""
    grammar = GRAMMAR_PATH.read_text(encoding="utf-8")
    return Lark(grammar, parser="lalr", start="start")


def parse_source(source: str):
    """Разобрать исходный текст и вернуть синтаксическое дерево."""
    try:
        return build_parser().parse(source)
    except UnexpectedInput as error:
        context = error.get_context(source, span=ERROR_CONTEXT_SPAN)
        location = f"строка {error.line}, столбец {error.column}"
        raise ConfigError(
            f"Синтаксическая ошибка ({location}):\n{context}"
        ) from error
