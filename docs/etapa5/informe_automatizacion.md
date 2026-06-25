# Informe de Automatizacion - Etapa 5

## Portada

Proyecto: Bus de Objetos  
Etapa: 5 - Regresion y Automatizacion  
Curso: Pruebas de Software  
Integrantes: PENDIENTE  
Fecha: 2026-06-25

## Integrantes y rotacion de roles

| Integrante | Rol en esta etapa | Evidencia |
| --- | --- | --- |
| PENDIENTE | PENDIENTE | PENDIENTE |
| PENDIENTE | PENDIENTE | PENDIENTE |

## Objetivo y alcance

El objetivo de esta etapa es consolidar una suite de regresion automatizada y un pipeline CI/CD capaz de detectar regresiones en las funcionalidades criticas del Bus de Objetos.

El alcance incluye:

- Suite pytest en `tests/regression/`.
- Concurrencia basica sin servidor TCP.
- Makefile con target `regresion` y flujo `ci`.
- Workflow GitHub Actions.
- Cobertura XML/HTML.
- Equivalente Python de Valgrind mediante `ResourceWarning` y `tracemalloc`.
- Documentacion de criterios y demostracion rojo-verde.

## Adaptacion de C a Python

| Requisito original BOP | Adaptacion implementada |
| --- | --- |
| `tests/test_regresion.c` | `tests/regression/` con pytest. |
| Unity | pytest. |
| `make regresion` | Target `regresion` en `Makefile`. |
| Compilar con `-Werror` | `python -W error -m compileall -q src tests` y flake8 critico. |
| gcov/lcov | pytest-cov con `coverage.xml` y `htmlcov/`. |
| pthread/Helgrind | `threading.Barrier`, locks, timeouts e invariantes. |
| Valgrind | `python -X tracemalloc -W error::ResourceWarning -m pytest`. |

## Inventario de la suite

| Archivo | Cobertura funcional |
| --- | --- |
| `tests/regression/test_regression_list.py` | Append, get, limites, remove, size, contains, create/destroy y clear por dispatcher. |
| `tests/regression/test_regression_stack.py` | Push, pop, LIFO, peek, empty, create/destroy. |
| `tests/regression/test_regression_tree.py` | Insert, search, delete, duplicate, inorder, height, lifecycle. |
| `tests/regression/test_regression_serializer.py` | Solicitudes validas/invalidas, OK, ERROR y ciclo solicitud-respuesta. |
| `tests/regression/test_regression_dispatcher.py` | Rutas felices y errores oficiales. |
| `tests/regression/test_regression_concurrency.py` | Creacion concurrente, misma List/Stack/Tree e instancias separadas. |
| `tests/regression/test_regression_transport_adapters.py` | Procesamiento servidor y cliente sin abrir sockets reales. |

## Matriz BOP_2

| Requisito BOP_2 | Evidencia |
| --- | --- |
| 5 casos criticos List | `test_regression_list.py` contiene 7 casos. |
| 5 casos criticos Stack | `test_regression_stack.py` contiene 7 casos. |
| 5 casos criticos Tree | `test_regression_tree.py` contiene 7 casos. |
| 4 casos Serializer | `test_regression_serializer.py` contiene 7 casos. |
| 4 casos Dispatcher | `test_regression_dispatcher.py` contiene 7 casos. |
| 2 casos concurrencia sin TCP | `test_regression_concurrency.py` contiene 6 casos. |

## Comandos locales

```bash
python -m pip install -r requirements-dev.txt
make compile
make lint
make regresion
make test_concurrency
make coverage
make valgrind
make ci
```

## Pipeline

Workflow: `.github/workflows/python-app.yml`

Orden:

1. Checkout.
2. Setup Python 3.11.
3. Instalacion de dependencias.
4. Compilacion con warnings como error.
5. Lint bloqueante para errores criticos.
6. Regresion.
7. Concurrencia.
8. Cobertura XML/HTML.
9. Publicacion de artefacto.
10. Comprobacion de recursos equivalente a Valgrind.

## Cobertura funcional y de lineas

Cobertura funcional: cubre las funcionalidades criticas de BOP_2 para List, Stack, Tree, Serializer, Dispatcher y concurrencia.

Cobertura de lineas: se genera con:

```bash
make coverage
```

Resultado local final observado:

```text
57 passed
Required test coverage of 80% reached. Total coverage: 80.95%
```

Artefactos generados localmente:

- `coverage.xml`
- `htmlcov/`

## Criterios de seleccion

Documento principal: `docs/etapa5_criterios_automatizacion.md`

Resumen:

- Se automatizan casos deterministas, rapidos y de alto valor.
- Se excluyen del gating rapido pruebas TCP y benchmarks.
- Las pruebas legacy se adaptan al contrato oficial actual.
- La cobertura funcional se documenta separada de la cobertura de lineas.

## Demostracion rojo-verde

Documento principal: `docs/etapa5_demo_regresion.md`

Estado:

- Ciclo local: ejecutado. El defecto temporal en `DynamicStack.pop()` produjo 5 fallos; despues de restaurar, el subconjunto quedo con 14 passed y la suite completa con 52 passed.
- Ciclo remoto GitHub Actions: PENDIENTE.
- Capturas: PENDIENTE.
- Hashes: PENDIENTE.

## Capturas, hashes y enlaces

| Elemento | Valor |
| --- | --- |
| Workflow base verde | PENDIENTE |
| Commit defectuoso | PENDIENTE |
| Workflow rojo | PENDIENTE |
| Commit de revert/correccion | PENDIENTE |
| Workflow verde posterior | PENDIENTE |

## Conclusiones

La Etapa 5 queda preparada con una suite de regresion automatizada, un pipeline CI/CD completo y documentacion de seleccion de pruebas. La decision principal fue separar la regresion rapida de las pruebas TCP y de performance, porque estas ultimas tienen mayor riesgo de fallos no deterministas.

## Limitaciones

- El badge usa placeholders hasta conocer `<usuario>/<repo>`.
- No se inventan capturas ni hashes remotos.
- `make` no esta instalado en el entorno Windows usado para la verificacion local; se ejecutaron manualmente los comandos equivalentes. El workflow Ubuntu mantiene los targets Make.
- La exportacion final a PDF debe hacerse despues de completar roles, capturas y evidencia del workflow real.
