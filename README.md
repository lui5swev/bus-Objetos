# Bus de Objetos

[![Python application CI/CD](https://github.com/lui5swev/bus-Objetos/actions/workflows/python-app.yml/badge.svg)](https://github.com/lui5swev/bus-Objetos/actions/workflows/python-app.yml)

Proyecto Python del Bus de Objetos Distribuido. La pauta original esta escrita para C, Unity, pthreads, gcov/lcov y Valgrind; en esta version se usan equivalentes tecnicamente validos para Python.

## Comandos

Instalar dependencias de desarrollo:

```bash
python -m pip install -r requirements-dev.txt
```

Ejecutar pruebas base de regresion:

```bash
make test
make regresion
```

Ejecutar concurrencia sin servidor TCP:

```bash
make test_concurrency
```

Generar cobertura XML y HTML con umbral minimo:

```bash
make coverage
```

Ejecutar comprobacion de recursos equivalente a Valgrind para Python puro:

```bash
make resource_check
make valgrind
```

Ejecutar el pipeline local completo:

```bash
make ci
```

En GitHub Actions, el pipeline publica los artefactos `coverage-report` y `ci-logs` en cada ejecucion. Los logs se generan por etapa para diagnosticar con precision fallos de compilacion, regresion, concurrencia, cobertura o comprobacion de recursos.

Limpiar artefactos locales:

```bash
make clean
```

## Adaptacion de C a Python

| Requisito BOP en C | Equivalente usado aqui |
| --- | --- |
| `tests/test_regresion.c` + Unity | Suite pytest en `tests/regression/`. |
| `make regresion` | Target `regresion` del `Makefile`. |
| Compilar con `-Werror` | `python -W error -m compileall -q src tests` y flake8 bloqueante para errores criticos. |
| gcov/lcov | `pytest-cov` con reporte terminal, `coverage.xml` y `htmlcov/`. |
| pthread/Helgrind | `threading`, `Barrier`, captura de excepciones, `join(timeout)` e invariantes finales. |
| Valgrind | `ResourceWarning` como error y `tracemalloc`. Valgrind real solo aplicaria si se agregan extensiones nativas. |

El workflow de GitHub Actions se ejecuta en `push` y `pull_request`, y el badge apunta al repositorio `lui5swev/bus-Objetos`.
