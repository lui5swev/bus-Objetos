PYTHON ?= python
PYTEST := $(PYTHON) -m pytest
FLAKE8 := $(PYTHON) -m flake8 --jobs=1

.PHONY: compile lint test regresion test_concurrency coverage resource_check valgrind ci clean

compile:
	$(PYTHON) -W error -m compileall -q src tests

lint:
	$(FLAKE8) src tests/regression tests/system/test_concurrency.py --select=E9,F63,F7,F82

test:
	$(PYTEST) tests/regression -q

regresion:
	$(PYTEST) tests/regression -q

test_concurrency:
	$(PYTEST) tests/system/test_concurrency.py -q

coverage:
	$(PYTEST) tests/regression tests/system/test_concurrency.py --cov=src --cov-report=term-missing --cov-report=xml --cov-report=html --cov-fail-under=80

resource_check:
	$(PYTHON) -X tracemalloc -W error::ResourceWarning -m pytest tests/regression -q

valgrind:
	@echo "Proyecto Python puro: target valgrind delegado a resource_check con ResourceWarning como error y tracemalloc."
	$(MAKE) resource_check

ci: compile lint regresion test_concurrency coverage resource_check

clean:
	$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(p, ignore_errors=True) for p in ['.pytest_cache', 'htmlcov']]; [pathlib.Path(f).unlink(missing_ok=True) for f in ['.coverage', 'coverage.xml']]"
