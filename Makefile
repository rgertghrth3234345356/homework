.PHONY: install test lint check

install:
	python -m pip install -r requirements-dev.txt

test:
	python -m pytest

lint:
	python -m ruff check src tests

check: lint test
