PYTHON ?= python
PYTEST := $(PYTHON) -m pytest
FLAKE8 := $(PYTHON) -m flake8 --jobs=1

.PHONY: compile lint test regresion test_concurrency coverage resource_check valgrind ci run_bus run_web run_app clean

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

run_bus:
	$(PYTHON) -m src.server.bus_server --host 127.0.0.1 --port 8888 --client-timeout 0

run_web:
	$(PYTHON) -m src.web.app --host 0.0.0.0 --port 8000 --bus-host 127.0.0.1 --bus-port 8888

run_app:
	$(PYTHON) -m src.web.app --with-bus --host 0.0.0.0 --port 8000 --bus-host 127.0.0.1 --bus-port 8888

clean:
	$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(p, ignore_errors=True) for p in ['.pytest_cache', 'htmlcov']]; [pathlib.Path(f).unlink(missing_ok=True) for f in ['.coverage', 'coverage.xml']]"
