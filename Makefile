.PHONY: install run test check

install:
	python3 -m pip install -e '.[dev]'

run:
	uvicorn app.main:app --reload

test:
	pytest

check:
	python3 -m compileall -q app tests
	pytest
