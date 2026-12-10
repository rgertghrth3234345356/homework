# Транслятор учебного конфигурационного языка — вариант №5

## 1. Назначение

Консольная программа читает конфигурацию на учебном языке из входного
файла, выполняет синтаксический разбор, вычисляет константы и записывает
эквивалентный документ JSON в выходной файл. Синтаксический анализ
выполняется специализированной библиотекой **Lark** (алгоритм LALR), а не
регулярными выражениями или ручным разбором текста.

## 2. Реализованный язык

Грамматика соответствует варианту №5 из методических указаний:

| Конструкция | Правило |
|---|---|
| Число | `[+-]?\d+\.?\d*[eE][+-]?\d+` |
| Словарь | `{ имя -> значение. имя -> значение. }` |
| Имя | `[a-zA-Z]+` |
| Строка | `@"Это строка"` |
| Объявление константы | `const имя = значение;` |
| Подстановка константы | `^[имя]` |
| Типы значений | число, строка, словарь |

Корневым значением документа является словарь. В словарях допускаются
вложенные словари. Объявления констант располагаются перед корневым
словарём; ссылка доступна после объявления. Повторные имена констант,
повторные ключи и ссылки на необъявленные константы приводят к ошибке.

Пробелы и переводы строк между конструкциями игнорируются. Комментарии,
массивы и дополнительные типы не добавляются: они не предусмотрены
синтаксисом варианта №5.

## 3. Структура проекта

```text
variant5-project/
├── README.md
├── .gitignore
├── Makefile
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── run.sh
├── run.bat
├── src/
│   └── config_translator/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── errors.py
│       ├── evaluator.py
│       ├── grammar.lark
│       ├── parser.py
│       └── translator.py
├── tests/
│   ├── conftest.py
│   └── test_translator.py
└── examples/
    ├── it_infrastructure.cfg
    ├── banking.cfg
    └── warehouse.cfg
```

## 4. Функции и настройки

- `parser.build_parser()` загружает грамматику Lark и создаёт LALR-парсер.
- `parser.parse_source(source)` разбирает текст и формирует дерево; ошибки
  содержат строку и столбец.
- `evaluator.evaluate_tree(tree)` последовательно вычисляет объявления
  констант и преобразует корневой словарь в Python-объекты.
- `translator.translate(source)` выполняет полный цикл и возвращает JSON.
- `cli.main()` обрабатывает аргументы командной строки и файлы.
- `grammar.lark` — отдельное описание грамматики учебного языка.

JSON формируется с отступом в два пробела, сохраняет символы Unicode и
завершается переводом строки. Кодировка входного и выходного файлов — UTF-8.

## 5. Установка

Требуется Python 3.10 или новее.

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

Linux/macOS:

```bash
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

## 6. Сборка и запуск

Компиляция в отдельный исполняемый файл не требуется: Python запускает
пакет непосредственно.

```bash
python -m config_translator INPUT.cfg OUTPUT.json
```

Windows из корня проекта:

```bat
run.bat examples\it_infrastructure.cfg result.json
```

Linux/macOS:

```bash
./run.sh examples/it_infrastructure.cfg result.json
```

Если пакет запускается напрямую, укажите `PYTHONPATH=src` либо используйте
скрипты `run.sh` и `run.bat`.

## 7. Примеры использования

Входной файл `examples/it_infrastructure.cfg`:

```text
const ApiPort = 8e3;
const ServiceHost = @"api.example.local";
{
  service -> {
    name -> @"catalog-api".
    host -> ^[ServiceHost].
    port -> ^[ApiPort].
  }.
}
```

Запуск:

```bash
./run.sh examples/it_infrastructure.cfg result.json
```

Результат:

```json
{
  "service": {
    "name": "catalog-api",
    "host": "api.example.local",
    "port": 8000.0
  }
}
```

Дополнительные предметные области представлены в `examples/banking.cfg`
(банковская система) и `examples/warehouse.cfg` (складской учёт).

## 8. Тестирование и контроль качества

Установка инструментов и запуск тестов:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

Проверка стиля и документации:

```bash
python -m ruff check src tests
```

Либо все проверки одной командой:

```bash
make check
```

Тесты проверяют числа, строки, пустые и вложенные словари, константы
разных типов, последовательные ссылки, ошибки синтаксиса, повторные ключи,
повторные объявления, необъявленные константы, Unicode и запись файла CLI.

## 9. Коды завершения

- `0` — успешная трансляция.
- `1` — ошибка чтения/записи файла, синтаксиса или вычисления.

Сообщения об ошибках выводятся в стандартный поток ошибок.

## 10. История изменений

В локальном Git-репозитории уже создана история из отдельных этапов разработки.
Все сообщения соответствуют Conventional Commits:

- `feat(parser): add Lark grammar and syntax diagnostics`
- `feat(evaluator): resolve constants and nested dictionaries`
- `feat(cli): write translated configuration to JSON files`
- `test(translator): cover grammar evaluation and command line`
- `docs(project): add usage guide and domain examples`
- `style(project): align Python formatting and imports`

Перед публикацией проверьте, что репозиторий публичный, содержит историю
коммитов и не содержит виртуального окружения, кэшей, архивов или файлов
редактора.
