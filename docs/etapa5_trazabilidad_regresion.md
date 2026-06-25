# Etapa 5 - Trazabilidad de seleccion, regresion y automatizacion


## Objetivo de la Etapa 5

La etapa busca dejar una suite de regresion automatizada para el Bus de Objetos,
ejecutable localmente y en GitHub Actions, que proteja las funcionalidades
criticas sin depender de red TCP, puertos fijos, benchmarks ni condiciones
sensibles a la carga del sistema.

La regresion debe actuar como barrera de cambio en cada `push` y `pull_request`.
Por eso se priorizan pruebas rapidas, deterministicas, atomicas y con fallos
faciles de diagnosticar.

## Criterios de seleccion

| Criterio | Aplicacion en el proyecto |
| --- | --- |
| Funcionalidad critica | Se protegen List, Stack, Tree, Serializer, Dispatcher, Object Server y concurrencia sobre estado compartido. |
| Frecuencia de ejecucion | La suite debe ejecutarse en cada `push` y `pull_request`. |
| Determinismo | Se priorizan pruebas sin TCP, sin puertos fijos y sin benchmarks. |
| Costo-beneficio | Se eligen casos de bajo tiempo de ejecucion y alta capacidad de deteccion. |
| Contrato actual | Se evitan expectativas legacy como codigos `ERROR_NO_EXISTE` si el contrato vigente usa `INSTANCE_NOT_FOUND`. |
| Riesgo historico | Se incluyen limites, estructuras vacias, duplicados, busqueda negativa, mutaciones complejas y concurrencia. |
| Diagnostico | Cada prueba debe apuntar a una responsabilidad concreta para facilitar la correccion. |

## Alcance automatizado

| Grupo | Frecuencia | Bloquea CI | Justificacion |
| --- | --- | --- | --- |
| Regresion sin TCP | Cada push y pull request | Si | Es la barrera principal contra regresiones funcionales. |
| Concurrencia sin TCP | Cada push y pull request | Si | Cubre corrupcion de estado compartido sin depender de sockets. |
| Compilacion con warnings como error | Cada push y pull request | Si | Detecta errores sintacticos y warnings elevados a error. |
| Cobertura | Cada push y pull request | Si | Genera `coverage.xml`, `htmlcov/` y exige umbral minimo. |
| Comprobacion de recursos | Cada push y pull request | Si | Usa `ResourceWarning` como error y `tracemalloc` como equivalente razonable para Python puro. |
| TCP end-to-end | Job separado o pre-release | Preferible separado | Valida flujo real, pero depende de puertos, sockets, arranque y timeouts. |
| Performance | Manual, programada o pre-release | No | Los benchmarks dependen de carga del runner y no deben bloquear cada commit. |

## Suite implementada

La suite ejecutable quedo concentrada en `tests/regression/` y se complementa
con `tests/system/test_concurrency.py` para el target explicito de concurrencia.

| Archivo | Responsabilidad |
| --- | --- |
| `tests/regression/test_regression_list.py` | Operaciones centrales de lista y ciclo de vida via dispatcher. |
| `tests/regression/test_regression_stack.py` | LIFO, errores de pila vacia, `peek` no destructivo y ciclo de vida via dispatcher. |
| `tests/regression/test_regression_tree.py` | Insercion, duplicados, busqueda, delete complejo, inorder, height y dispatcher. |
| `tests/regression/test_regression_serializer.py` | Parseo de solicitudes, rechazo de tramas invalidas, serializacion oficial y ciclo serializer-dispatcher. |
| `tests/regression/test_regression_dispatcher.py` | Errores oficiales y ruteo hacia List, Stack y Tree. |
| `tests/regression/test_regression_concurrency.py` | Concurrencia sin TCP con invariantes finales. |
| `tests/regression/test_regression_transport_adapters.py` | Adaptadores cliente/servidor sin depender de un servidor TCP real como barrera rapida. |
| `tests/system/test_concurrency.py` | Suite de concurrencia sistemica ejecutada por `make test_concurrency`. |

## Trazabilidad de pruebas seleccionadas

### List

| Prueba implementada | Riesgo cubierto | Trazabilidad de seleccion |
| --- | --- | --- |
| `test_list_append_first_value` | Insercion base en lista vacia | Cubre el flujo minimo que habilita el resto de operaciones de lista. |
| `test_list_append_multiple_values_preserves_order` | Inserciones sucesivas y orden | Protege crecimiento de la estructura y conservacion de enlaces. |
| `test_list_get_valid_boundaries` | Lectura en limites validos | Cubre indice `0` y `size - 1`, puntos tipicos de errores de frontera. |
| `test_list_get_rejects_out_of_bounds_indexes` | Rechazo de indices invalidos | Protege el contrato `OUT_OF_BOUNDS`. |
| `test_list_remove_head_and_middle_keeps_links_consistent` | Remocion de cabeza y nodo intermedio | Detecta corrupcion de enlaces en mutaciones criticas. |
| `test_list_size_and_contains` | Tamano, busqueda positiva y negativa | Evita perdidas de estado y falsos positivos de busqueda. |
| `test_list_lifecycle_and_clear_through_dispatcher` | Ciclo de vida via dispatcher | Agrega la cobertura `create`/`destroy` que la estructura directa no expone. |

### Stack

| Prueba implementada | Riesgo cubierto | Trazabilidad de seleccion |
| --- | --- | --- |
| `test_stack_push_first_value` | Push inicial | Valida que la pila acepta el primer dato y deja de estar vacia. |
| `test_stack_lifo_with_multiple_values` | Orden LIFO | Protege el contrato central de la pila. |
| `test_stack_pop_empty_returns_official_error` | Pop en estructura vacia | Valida el error oficial `EMPTY_STRUCTURE`. |
| `test_stack_peek_does_not_remove_value` | Peek no destructivo | Detecta regresiones donde observar remueve accidentalmente el tope. |
| `test_stack_peek_empty_returns_official_error` | Peek en pila vacia | Protege error sin mutar estado. |
| `test_stack_empty_state_transitions` | Transiciones vacia/no vacia | Cubre estado inicial, posterior a push y posterior a pop. |
| `test_stack_lifecycle_through_dispatcher` | Ciclo de vida y operaciones via dispatcher | Conecta Stack con el flujo real de comandos internos. |

### Tree

| Prueba implementada | Riesgo cubierto | Trazabilidad de seleccion |
| --- | --- | --- |
| `test_tree_insert_root` | Creacion de raiz | Caso minimo para iniciar el arbol. |
| `test_tree_rejects_duplicate_values` | Duplicados | Protege la regla de unicidad. |
| `test_tree_multiple_levels_inorder_sorted` | Insercion multinivel e inorder | Verifica ubicacion izquierda/derecha y propiedad ordenada del BST. |
| `test_tree_search_existing_and_missing_values` | Busqueda positiva y negativa | Evita falsos negativos y falsos positivos. |
| `test_tree_delete_node_with_two_children` | Eliminacion compleja | Cubre la mutacion de mayor riesgo estructural. |
| `test_tree_height_for_balanced_shape` | Altura en varios niveles | Protege una consulta derivada de la forma del arbol. |
| `test_tree_lifecycle_through_dispatcher` | Operaciones de arbol via dispatcher | Valida conversion de datos y ruteo por contrato interno. |

### Serializer

| Prueba implementada | Riesgo cubierto | Trazabilidad de seleccion |
| --- | --- | --- |
| `test_serializer_deserializes_valid_request` | Parseo de solicitud valida | El serializer es la frontera de entrada del protocolo. |
| `test_serializer_rejects_missing_newline` | Mensaje sin terminador | Cubre una frontera relevante de tramas. |
| `test_serializer_rejects_incomplete_or_extra_fields` | Campos incompletos o sobrantes | Evita aceptar mensajes ambiguos o corruptos. |
| `test_serializer_rejects_empty_required_fields` | Campos obligatorios vacios | Protege `object`, `operation` e `id`. |
| `test_serializer_accepts_empty_data_field` | Data vacia valida | Cubre operaciones como `pop`, `peek`, `create` y `destroy`. |
| `test_serializer_serializes_official_ok_and_error_responses` | Respuestas oficiales | Verifica formato `OK|dato` y `ERROR|codigo`. |
| `test_serializer_dispatcher_response_cycle` | Ciclo serializer-dispatcher | Cubre solicitud valida, despacho y respuesta final. |

### Dispatcher y Object Server

| Prueba implementada | Riesgo cubierto | Trazabilidad de seleccion |
| --- | --- | --- |
| `test_dispatcher_rejects_invalid_object_on_create` | Objeto invalido | Adapta escenario legacy al contrato `INVALID_OBJECT`. |
| `test_dispatcher_rejects_invalid_operation` | Operacion invalida | Protege `INVALID_OPERATION`. |
| `test_dispatcher_rejects_missing_instance` | Instancia inexistente | Protege `INSTANCE_NOT_FOUND`. |
| `test_dispatcher_rejects_invalid_data` | Dato invalido | Evita conversiones silenciosas incorrectas. |
| `test_dispatcher_routes_list_operations` | Rutas felices List | Valida append, size, get, remove y contains. |
| `test_dispatcher_routes_stack_operations` | Rutas felices Stack | Valida push, pop, peek e isempty. |
| `test_dispatcher_routes_tree_operations` | Rutas felices Tree | Valida insert, search, delete, inorder y height. |
| `test_object_server_limits_invalid_type_and_process_cmd` | Tipo invalido y limite de objetos | Complementa ciclo de vida y manejo de errores del servidor de objetos. |

### Concurrencia

| Prueba implementada | Riesgo cubierto | Trazabilidad de seleccion |
| --- | --- | --- |
| `test_concurrent_creation_with_distinct_ids` | Creacion concurrente sin colision | Valida registro de instancias independientes. |
| `test_concurrent_creation_competing_for_same_id` | Competencia por el mismo ID | Protege exclusion mutua y rechazo de duplicados. |
| `test_concurrent_operations_on_same_list_preserve_size` | Escritura concurrente en List | Verifica que no se pierden inserciones ni tamano final. |
| `test_concurrent_operations_on_same_stack_preserve_count` | Escritura concurrente en Stack | Verifica que el conteo recuperado por pops sea consistente. |
| `test_concurrent_operations_on_same_tree_preserve_inorder` | Insercion concurrente en Tree | Protege propiedad ordenada final. |
| `test_concurrent_operations_on_separate_instances_are_isolated` | Aislamiento entre IDs | Evita contaminacion entre instancias concurrentes. |
| `tests/system/test_concurrency.py::test_conc_01_creacion_masiva_competitiva` | Competencia sistemica por ID | Refuerza el caso en una suite dedicada. |
| `tests/system/test_concurrency.py::test_conc_02_escritura_concurrente_misma_lista` | Lista compartida | Refuerza invariantes de lista bajo hilos. |
| `tests/system/test_concurrency.py::test_conc_03_apilado_concurrente_misma_pila` | Pila compartida | Refuerza integridad de push/pop bajo hilos. |
| `tests/system/test_concurrency.py::test_conc_04_insercion_concurrente_arbol` | Arbol compartido | Refuerza recorrido final ordenado. |
| `tests/system/test_concurrency.py::test_conc_05_aislamiento_operaciones_independientes` | Instancias separadas | Refuerza aislamiento entre objetos. |

### Adaptadores de transporte

| Prueba implementada | Riesgo cubierto | Trazabilidad de seleccion |
| --- | --- | --- |
| `test_bus_server_processes_valid_command_without_tcp` | Comando valido sin socket real | Mantiene cobertura del servidor evitando fragilidad TCP. |
| `test_bus_server_rejects_malformed_command_without_tcp` | Trama malformada | Protege rechazo oficial sin depender de puerto. |
| `test_bus_client_parses_official_ok_and_error_responses` | Parseo cliente | Valida contrato `OK`/`ERROR`. |
| `test_bus_client_high_level_methods_with_stubbed_transport` | API cliente con transporte stub | Cubre flujo de usuario sin red real. |
| `test_serializer_aliases_legacy_error_to_official_wire_code` | Compatibilidad controlada de errores | Evita que codigos legacy vuelvan a dominar el contrato. |
| `test_bus_client_connect_send_receive_and_close` | Ciclo basico de cliente | Cubre conexion, envio, recepcion y cierre mediante dobles controlados. |
| `test_bus_client_connect_failure_and_send_without_socket` | Fallos de conexion/uso | Verifica errores diagnosticos. |
| `test_bus_client_send_command_timeout_and_generic_error` | Timeout y error generico | Cubre fallos esperados de transporte. |
| `test_bus_server_handle_client_success_timeout_and_error_paths` | Caminos de cliente en servidor | Valida exito, timeout y error sin servidor TCP externo. |
| `test_bus_server_stop_closes_socket` | Liberacion de socket | Protege cierre de recurso. |

## Pruebas revisadas pero no seleccionadas como barrera rapida

| Grupo excluido | Decision | Motivo |
| --- | --- | --- |
| Variantes unitarias redundantes de List, Stack y Tree | Mantener en suites completas | Aportan cobertura adicional, pero no todas son necesarias en la barrera rapida. |
| Casos legacy de Dispatcher | Adaptar antes de bloquear CI | Varias pruebas esperaban codigos antiguos como `ERROR_NO_EXISTE` o `ERROR_OPERACION_INVALIDA`. |
| Casos legacy de integracion Serializer-Dispatcher | Adaptar antes de bloquear CI | Algunas pruebas usaban formato antiguo `object|operation|id|data` como respuesta. |
| `tests/system/test_end_to_end.py` | Ejecutar en job separado | Depende de servidor TCP, sockets, puertos, orden de arranque y timeouts. |
| `tests/system/test_protocol_robustness.py` | Ejecutar en job separado o programado | Usa mensajes crudos por socket y puede ser sensible al entorno. |
| `tests/system/test_performance.py` | Manual, programada o pre-release | El resultado depende de CPU, scheduler y carga del runner. |
| `run_tests.py` y `verify_project.py` | Uso manual | Son scripts amplios, no pruebas pytest atomicas de regresion. |
| `tests/logs/*` | Evidencia historica | Son bitacoras, no pruebas ejecutables. |



## Automatizacion en GitHub Actions

El workflow `.github/workflows/python-app.yml` se ejecuta en `push` y
`pull_request`. Cada etapa queda separada para que el fallo sea atribuible al
paso exacto:

| Paso | Comando | Log generado |
| --- | --- | --- |
| Install dependencies | `python -m pip install ...` | `ci-logs/install-dependencies.log` |
| Compile with warnings as errors | `make compile` | `ci-logs/compile.log` |
| Lint critical errors | `make lint` | `ci-logs/lint.log` |
| Regression suite | `make regresion` | `ci-logs/regresion.log` |
| Concurrency tests | `make test_concurrency` | `ci-logs/test_concurrency.log` |
| Coverage | `make coverage` | `ci-logs/coverage.log` |
| Python resource check | `make valgrind` | `ci-logs/resource-check.log` |

Cada comando usa `set -euo pipefail` y `tee`, por lo que la salida queda
registrada sin ocultar errores. Si una etapa falla, el job falla. Los logs se
suben siempre como artefacto `ci-logs` y la cobertura como `coverage-report`
cuando los archivos existen.

## Demostracion de deteccion de regresion

La regresion deliberada elegida es romper `DynamicStack.pop()` para que retorne
un valor incorrecto, por ejemplo `return "0"`, en lugar del elemento real. Esta
opcion se conserva porque es deterministica, facil de revertir y ataca una
propiedad central de Stack: LIFO.

Pruebas que deben detectar el defecto:

| Prueba | Razon |
| --- | --- |
| `tests/regression/test_regression_stack.py::test_stack_lifo_with_multiple_values` | Espera que los pops devuelvan los valores en orden LIFO real. |
| `tests/regression/test_regression_stack.py::test_stack_peek_does_not_remove_value` | Detecta inconsistencias entre peek y pop. |
| `tests/regression/test_regression_stack.py::test_stack_empty_state_transitions` | Detecta transiciones rotas despues de remover. |
| `tests/regression/test_regression_stack.py::test_stack_lifecycle_through_dispatcher` | Valida el defecto a traves del flujo de dispatcher. |
| `tests/regression/test_regression_dispatcher.py::test_dispatcher_routes_stack_operations` | Confirma que el error se propaga en el ruteo de Stack. |

Evidencia local conservada de la demostracion:

```text
Defecto temporal en DynamicStack.pop(): 5 failed, 9 passed
Primera asercion observada: assert '0' == 'C'
Tras restaurar la implementacion: 14 passed
Suite completa de regresion restaurada: 52 passed
```



## Evidencia de estado verde actual

Validacion local ejecutada con entorno virtual:

```bash
make PYTHON=.venv/bin/python ci
```

Resultado observado:

```text
Regresion: 52 passed
Concurrencia sistemica: 5 passed
Coverage: 57 passed
Cobertura total: 80.95%
Umbral de cobertura: 80%
Resource check: 52 passed
```

## Conclusiones

La suite seleccionada cubre las funcionalidades criticas de BOP_2 sin convertir
la regresion en una ejecucion lenta o fragil. La trazabilidad queda conectada
desde criterio de seleccion hasta prueba implementada, comando local y paso de
CI.

Las pruebas no seleccionadas no se descartan por inutiles. Se clasifican fuera
de la barrera rapida porque son redundantes, dependen de contrato legacy, usan
TCP real, miden rendimiento o funcionan mejor como chequeos manuales o jobs
separados.

La decision central de la etapa es proteger el contrato vigente del Bus de
Objetos: respuestas oficiales, estructuras correctas, dispatcher alineado,
concurrencia sin corrupcion y evidencia reproducible en CI.
