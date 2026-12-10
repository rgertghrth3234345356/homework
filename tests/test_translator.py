"""Проверки грамматики, вычислений и JSON-трансляции."""

import json

import pytest

from config_translator import translate
from config_translator.errors import ConfigError, EvaluationError
from config_translator.parser import parse_source


def test_integer_and_exponent_numbers():
    """Проверить: test integer and exponent numbers."""
    source = '{ count -> 12e+2. ratio -> -2.5e-1. }'
    result = json.loads(translate(source))
    assert result == {"count": 1200.0, "ratio": -0.25}


def test_string_value():
    """Проверить: test string value."""
    result = json.loads(translate('{ title -> @"Привет". }'))
    assert result["title"] == "Привет"


def test_empty_dictionary():
    """Проверить: test empty dictionary."""
    assert json.loads(translate("{}")) == {}


def test_nested_dictionaries():
    """Проверить: test nested dictionaries."""
    source = '{ server -> { host -> @"localhost". port -> 8e1. }. }'
    result = json.loads(translate(source))
    assert result["server"] == {"host": "localhost", "port": 80.0}


def test_constant_number_reference():
    """Проверить: test constant number reference."""
    source = 'const Port = 8e1; { port -> ^[Port]. }'
    assert json.loads(translate(source)) == {"port": 80.0}


def test_constant_string_reference():
    """Проверить: test constant string reference."""
    source = 'const Host = @"127.0.0.1"; { host -> ^[Host]. }'
    assert json.loads(translate(source))["host"] == "127.0.0.1"


def test_constant_dictionary_reference():
    """Проверить: test constant dictionary reference."""
    source = 'const Data = { size -> 4e2. }; { data -> ^[Data]. }'
    assert json.loads(translate(source)) == {"data": {"size": 400.0}}


def test_multiple_constants():
    """Проверить: test multiple constants."""
    source = 'const First = 1e1; const Next = ^[First]; '
    source += '{ value -> ^[Next]. }'
    assert json.loads(translate(source)) == {"value": 10.0}


def test_undefined_constant_fails():
    """Проверить: test undefined constant fails."""
    with pytest.raises(EvaluationError, match="не объявлена"):
        translate('{ value -> ^[Missing]. }')


def test_duplicate_constant_fails():
    """Проверить: test duplicate constant fails."""
    source = 'const Item = 1e0; const Item = 2e0; {}'
    with pytest.raises(EvaluationError, match="повторно"):
        translate(source)


def test_duplicate_dictionary_key_fails():
    """Проверить: test duplicate dictionary key fails."""
    with pytest.raises(EvaluationError, match="повторно"):
        translate('{ item -> 1e0. item -> 2e0. }')


@pytest.mark.parametrize(
    "source",
    [
        '{ item -> 1. }',
        '{ item -> @"text" }',
        '{ item => 1e0. }',
        '{ item -> 1e0, }',
        '{ item1 -> 1e0. }',
        'const item = 1e0 { value -> ^[item]. }',
        '{ value -> ^[bad_name]. }',
    ],
)
def test_invalid_syntax_fails(source):
    """Проверить: test invalid syntax fails."""
    with pytest.raises(ConfigError):
        parse_source(source)


def test_declaration_after_root_is_invalid():
    """Проверить: test declaration after root is invalid."""
    source = '{ value -> ^[Later]. } const Later = 1e0;'
    with pytest.raises(ConfigError):
        parse_source(source)


def test_json_keeps_unicode():
    """Проверить: test json keeps unicode."""
    output = translate('{ city -> @"Москва". }')
    assert "Москва" in output
    assert "\\u" not in output


def test_cli_writes_output(tmp_path):
    """Проверить: test cli writes output."""
    from config_translator.cli import main

    input_path = tmp_path / "input.cfg"
    output_path = tmp_path / "output.json"
    input_path.write_text('{ enabled -> 1e0. }', encoding="utf-8")
    import sys

    old_argv = sys.argv
    sys.argv = ["translator", str(input_path), str(output_path)]
    try:
        assert main() == 0
    finally:
        sys.argv = old_argv
    assert json.loads(output_path.read_text(encoding="utf-8")) == {
        "enabled": 1.0
    }
