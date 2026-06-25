# Etapa 5 - Criterios de automatizacion

## Fuentes normativas

- `doc/BOP_02_Rubricas.pdf`, pagina 6: exige suite de regresion automatizada, pipeline CI/CD, demostracion de deteccion y criterios documentados.
- `doc/BOP_04_Enunciados.pdf`, paginas 10 y 11: exige pruebas criticas de List, Stack, Tree, Serializer, Dispatcher y concurrencia sin servidor TCP.
- `doc/ETAPA5_PLAN_TRABAJO.md`: adapta los requisitos originales de C a Python.

## Criterios usados

| Componente | Frecuencia de ejecucion | Estabilidad/determinismo | Costo-beneficio | Automatiza | Justificacion |
| --- | --- | --- | --- | --- | --- |
| List | Cada push y pull request | Alta, sin red ni tiempos | Muy alto | Si | Append, get, remove, size, contains y limites son funcionalidad critica y barata de ejecutar. |
| Stack | Cada push y pull request | Alta | Muy alto | Si | LIFO, pop vacio, peek e is_empty son el contrato central de la estructura. |
| Tree | Cada push y pull request | Alta | Alto | Si | Insercion, busqueda, duplicados, delete complejo, inorder y height cubren las reglas principales del BST. |
| Serializer | Cada push y pull request | Alta | Muy alto | Si | El protocolo es frontera critica; mensajes validos e invalidos detectan regresiones con diagnostico claro. |
| Dispatcher | Cada push y pull request | Alta | Muy alto | Si | Une protocolo interno, object server y estructuras. Los errores oficiales evitan volver a codigos legacy. |
| Object Server | Cada push y pull request | Alta | Alto | Si | Creacion, obtencion, eliminacion e IDs duplicados son ciclo de vida critico. |
| Concurrencia sin TCP | Cada push y pull request | Media-alta si usa Barrier y timeout | Alto | Si | Cubre corrupcion de estado compartido sin puertos ni red. |
| End-to-end TCP | Pull request, main o job separado | Media | Medio | No en regresion rapida | Valida flujo real cliente-servidor, pero depende de puertos, arranque y sockets. |
| Robustez TCP | Pull request, main o job separado | Media | Medio | No en regresion rapida | Importante para protocolo real, pero sensible a timeouts y estado de red. |
| Performance | Manual, programada o pre-release | Baja en runners compartidos | Medio | No como gating por commit | Benchmarks dependen de carga del sistema y pueden fallar por ruido externo. |
| Scripts manuales | Bajo demanda | Variable | Bajo para CI | No | `run_tests.py` y `verify_project.py` mezclan muchas capas y no son casos pytest atomicos. |

## Pruebas incluidas

La seleccion detallada esta documentada en `docs/seleccion_pruebas_regresion.md`. La suite ejecutable quedo en `tests/regression/` con:

- `test_regression_list.py`
- `test_regression_stack.py`
- `test_regression_tree.py`
- `test_regression_serializer.py`
- `test_regression_dispatcher.py`
- `test_regression_concurrency.py`
- `test_regression_transport_adapters.py`

Esta division mantiene casos pequenos, independientes y faciles de diagnosticar.

## Pruebas excluidas y razon

| Grupo excluido | Razon |
| --- | --- |
| Casos legacy de `tests/unit/test_dispatcher.py` | Varias pruebas esperan `ERROR_NO_EXISTE`, `ERROR_YA_EXISTE` o `ERROR_OPERACION_INVALIDA`; el contrato actual usa `INSTANCE_NOT_FOUND`, `SERVER_ERROR` e `INVALID_OPERATION`. |
| Casos legacy de `tests/integration/test_interfaces.py` | Algunos esperan formato antiguo `objeto|operacion|id|dato`; la respuesta oficial actual es `OK|dato` o `ERROR|codigo`. |
| `tests/system/test_end_to_end.py` | Usa TCP, servidor real, sockets y orden de arranque. Es valiosa pero no debe bloquear la regresion rapida. |
| `tests/system/test_protocol_robustness.py` | Usa puerto fijo y mensajes crudos por socket. Conviene ejecutarla en job separado o con puerto dinamico. |
| `tests/system/test_performance.py` | Benchmark sensible a carga de CPU, scheduler, latencia y ruido del runner. |
| `run_tests.py` y `verify_project.py` | Scripts amplios, no pruebas atomicas de regresion. |
| `tests/logs/*` | Evidencia historica, no pruebas ejecutables. |

## Analisis de pruebas de red no deterministicas

Las pruebas TCP no son ideales como barrera rapida por commit por estos riesgos:

- Dependencia de puertos: un puerto fijo puede estar ocupado por otro proceso.
- Timeouts: un runner lento puede hacer fallar una prueba correcta.
- Restricciones de sandbox: algunos entornos limitan sockets o loopback.
- Carga del sistema: afecta latencia y orden de ejecucion.
- Orden de arranque: cliente y servidor pueden competir si el servidor aun no escucha.
- Estado compartido: un servidor que no cierra bien puede contaminar la siguiente ejecucion.

Decision: las pruebas TCP deben existir y ejecutarse en job separado, pull request, main o pre-release. La regresion rapida obligatoria usa stubs, dispatcher directo y concurrencia sin TCP.

## Cobertura funcional vs cobertura de lineas

La cobertura funcional mide si las funcionalidades criticas de BOP_2 estan protegidas: List, Stack, Tree, Serializer, Dispatcher y concurrencia. La cobertura de lineas mide cuantas lineas de `src/` fueron ejecutadas por pytest.

Ambas metricas son utiles, pero no equivalentes. Un 80% de lineas no garantiza cubrir operaciones criticas, y una suite funcionalmente fuerte puede dejar sin cubrir codigo CLI o TCP manual. Por eso se reportan ambas: matriz funcional en la documentacion y `coverage.xml`/`htmlcov/` en CI.
