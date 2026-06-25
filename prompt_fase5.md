# Implementacion corregida de la Etapa 5: Regresion y Automatizacion

Necesito implementar la Etapa 5 del proyecto "Bus de Objetos": Regresion y Automatizacion.

Antes de realizar cambios, revisa como fuentes normativas existentes en este repositorio:

- `doc/BOP_01_Plantilla_v2.pdf`;
- `doc/BOP_02_Rubricas.pdf`, especialmente la pagina 6;
- `doc/BOP_03_Guia Estudiante.pdf`;
- `doc/BOP_04_Enunciados.pdf`, especialmente las paginas 10 y 11;
- `doc/ETAPA4_INFORME.md`;
- `doc/ETAPA5_PLAN_TRABAJO.md`.

Los documentos BOP fueron redactados para C, pero este proyecto esta implementado en Python. Debes conservar el objetivo de prueba de cada requisito y usar un equivalente tecnicamente valido en Python. No traslades herramientas de C de forma literal cuando no demuestren el mismo riesgo.

## Validacion de rutas de este repositorio

- La documentacion base existente esta en `doc/`, no en `docs/`.
- `.gitignore` ignora `doc/`. Para entregables nuevos de Etapa 5 que deban versionarse, crea `docs/` como carpeta nueva.
- Existe un workflow previo en `.github/workflows/python-app.yml`. Actualizalo ahi, salvo que decidas renombrarlo a `.github/workflows/ci.yml`; si lo renombras, elimina referencias obsoletas y actualiza el badge.
- No existe `README.md` en la raiz; por tanto, crealo si hace falta documentar comandos y badge.
- No existen `Makefile`, `requirements-dev.txt`, `tests/regression/` ni `scripts/` en la raiz; deben crearse si son necesarios.
- La prueba de concurrencia existente es `tests/system/test_concurrency.py`. No referencies `tests/system/test_concurrency_CORRECCION.py`.

## Contexto del proyecto

- Es un proyecto Python 3.
- Implementa un Bus de Objetos Distribuido sobre TCP.
- Componentes principales existentes:

  - `src/objects/list.py`
  - `src/objects/stack.py`
  - `src/objects/tree.py`
  - `src/protocol/serializer.py`
  - `src/server/dispatcher.py`
  - `src/server/object_server.py`
  - `src/server/bus_server.py`
  - `src/client/bus_client.py`

- Ya existen pruebas en:

  - `tests/unit/`
  - `tests/integration/`
  - `tests/system/`

- El contrato actual usa errores normalizados como:

  - `INVALID_MESSAGE`
  - `INVALID_OBJECT`
  - `INVALID_OPERATION`
  - `INSTANCE_NOT_FOUND`
  - `EMPTY_STRUCTURE`
  - `OUT_OF_BOUNDS`
  - `DUPLICATE_VALUE`
  - `NOT_FOUND`
  - `SERVER_ERROR`
  - `SERVER_TIMEOUT`

Algunas pruebas antiguas existentes aun esperan errores heredados como `ERROR_NO_EXISTE`, `ERROR_YA_EXISTE` o `ERROR_OPERACION_INVALIDA`. No reviertas la implementacion a esos codigos antiguos. El `Serializer` actual tiene alias para varios errores legacy; usa esos alias solo como compatibilidad de serializacion y actualiza las pruebas de regresion para reflejar el contrato oficial actual.

## Notas de API reales del proyecto

- `src/objects/list.py` expone `DoublyLinkedList` con `append`, `get`, `remove`, `get_size` y `contains`; no tiene metodo directo `clear`, `destroy` ni un `insert` posicional. En el `Dispatcher`, la operacion `insert` se comporta como alias de `append`.
- `src/objects/stack.py` expone `DynamicStack` con `push`, `pop`, `peek`, `is_empty` e `is_empty_unlocked`.
- `src/objects/tree.py` expone `ArbolBinarioBusqueda` con metodos internos en espanol: `insertar`, `buscar`, `eliminar`, `inorden` y `altura`. Las operaciones de protocolo/dispatcher usan nombres en ingles: `insert`, `search`, `delete`, `inorder` y `height`.
- El ciclo de vida `create`/`destroy` se prueba a traves de `ServidorObjetos` o `Despachador`, no como metodos directos de las estructuras.
- `src/protocol/serializer.py` serializa respuestas oficiales como `OK|dato\n` o `ERROR|codigo\n`; las solicitudes siguen el formato `Object|Operation|ID|Data\n`.

## Objetivo

Implementar completamente la Etapa 5: "Regresion y Automatizacion".

## Entregables obligatorios

1. Suite de pruebas de regresion automatizada.
2. Pipeline CI/CD completo.
3. Demostracion documentada y ejecutada de deteccion de regresion.
4. Criterios documentados de seleccion de pruebas automatizadas.
5. Informe consolidado de automatizacion preparado para exportar a PDF, como exige `BOP_04_Enunciados.pdf`.

## Criterios de evaluacion

- La suite de regresion debe cubrir al menos el 80% de las funcionalidades criticas:

  - List
  - Stack
  - Tree
  - Serializer
  - Dispatcher
  - concurrencia basica

- La suite maestra debe incluir, como minimo:

  - 5 casos criticos independientes para List;
  - 5 casos criticos independientes para Stack;
  - 5 casos criticos independientes para Tree;
  - 4 casos criticos para Serializer;
  - 4 casos criticos para Dispatcher;
  - 2 casos de concurrencia de `ServidorObjetos` sin TCP.

- El comando `make regresion` debe ejecutar todo sin intervencion y mostrar un resumen claro de resultados.
- El pipeline debe:

  - verificar sintaxis y errores estaticos con tratamiento bloqueante;
  - ejecutar regresion;
  - ejecutar `test_concurrency`;
  - generar cobertura XML y HTML;
  - publicar la cobertura como artefacto;
  - ejecutar una comprobacion de recursos equivalente a Valgrind para Python;
  - fallar correctamente ante error en cualquier paso;
  - incluir badge de estado en `README.md`.

- Debe documentarse y ejecutarse una demostracion de regresion:

  - introducir cambio deliberado;
  - hacer push a una rama temporal;
  - capturar el fallo del pipeline;
  - identificar la prueba exacta que detecto el defecto;
  - revertir o restaurar;
  - capturar el pipeline nuevamente en verde;
  - documentar el ciclo completo con hashes, enlaces y capturas.

- Deben documentarse los criterios de seleccion de pruebas:

  - frecuencia de ejecucion;
  - estabilidad/determinismo;
  - costo-beneficio;
  - justificacion de pruebas excluidas;
  - analisis de pruebas de red no deterministicas.
  - la documentacion de la seleccion de pruebas debe ser específica y detallada.
  - debe mensionar la prueba seleccionada y la justificacion de por que se eligió.
  - también las que no se escogieron.

## Seleccion explicita de pruebas para regresion segun BOP_2

Para cumplir la etapa de regresion indicada por `BOP_02_Rubricas.pdf`, la suite de regresion debe construirse a partir de pruebas rapidas, deterministicas y de alto valor funcional. Usa como base los siguientes tests existentes del repositorio, copiandolos o adaptandolos en `tests/regression/` cuando sea necesario para que usen el contrato oficial actual (`OK|dato\n` y `ERROR|codigo\n`, con codigos como `INSTANCE_NOT_FOUND`, `INVALID_OBJECT`, `INVALID_OPERATION`, `EMPTY_STRUCTURE`, `OUT_OF_BOUNDS`, `DUPLICATE_VALUE` y `NOT_FOUND`).

No incluyas pruebas que solo validen codigos legacy como `ERROR_NO_EXISTE`, `ERROR_YA_EXISTE`, `ERROR_OPERACION_INVALIDA`, `ERROR_EMPTY_STRUCTURE`, `ERROR_VALOR_DUPLICADO` o respuestas serializadas antiguas. Si una prueba existente tiene buena intencion de cobertura pero expectativas legacy, reutiliza su escenario y actualiza la asercion en la nueva suite de regresion.

### Tests seleccionados como nucleo de regresion

#### List

- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_01_insertar_valor_valido`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_02_insertar_multiples_valores`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_06_obtener_posicion_cero_limite`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_08_obtener_posicion_superior_limite`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_09_obtener_fuera_rango_inferior_limite`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_10_obtener_fuera_rango_superior_limite`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_11_remover_cabeza_limite`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_13_remover_medio`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_18_tamano_multiples_elementos`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_21_contiene_existente_cabeza`
- `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_23_contiene_inexistente`

Estos casos cubren insercion, lectura, limites, remocion, tamano y busqueda. Para el requisito de ciclo de vida `create`/`destroy`, agrega en `tests/regression/` casos con `Despachador` o `ServidorObjetos`, no metodos directos inexistentes de `DoublyLinkedList`.

#### Stack

- `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_01_apilar_valor_valido_vacia`
- `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_02_apilar_multiples_valores`
- `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_06_desapilar_elemento_unico_limite`
- `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_07_desapilar_elementos_LIFO`
- `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_08_desapilar_pila_vacia_limite`
- `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_12_observar_no_altera_pila`
- `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_13_observar_pila_vacia_limite`
- `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_16_vacia_inicialmente`
- `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_18_vacia_tras_pop`

Estos casos protegen push, pop, LIFO, peek no destructivo, estructura vacia e invariantes de estado.

#### Tree

- `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_01_insertar_raiz`
- `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_04_insertar_duplicado_excepcion`
- `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_06_insertar_multiples_niveles`
- `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_08_buscar_raiz`
- `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_10_buscar_inexistente`
- `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_14_eliminar_nodo_con_dos_hijos`
- `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_20_inorden_ordenado`
- `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_26_altura_balanceado`

Estos casos cubren insercion, duplicados, busqueda positiva y negativa, eliminacion compleja, recorrido ordenado y altura.

#### Serializer

- `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_01_deserializar_valido`
- `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_02_deserializar_sin_salto_linea`
- `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_03_deserializar_faltan_campos`
- `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_04_deserializar_campos_vacios`
- `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_06_deserializar_datos_vacios_valido`
- `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_07_serializar_exito_completo`
- `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_08_serializar_error`

Ademas crea un caso nuevo de regresion para el ciclo real `solicitud -> deserialize -> Despachador -> serialize -> respuesta`. No uses `deserialize(serialize(x)) == x`, porque solicitudes y respuestas tienen formatos distintos.

#### Dispatcher y Object Server sin TCP

- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_01_create_ok`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_04_destroy_ok`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_11_lista_append`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_12_lista_size`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_13_lista_get`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_14_lista_remove`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_15_lista_contains`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_16_pila_push`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_17_pila_pop`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_18_pila_peek`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_19_pila_isempty`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_21_arbol_insert`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_22_arbol_search`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_23_arbol_delete`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_24_arbol_inorder`
- `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_25_arbol_height`
- `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_01_crear_lista`
- `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_02_crear_pila`
- `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_03_crear_arbol`
- `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_04_crear_duplicado`
- `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_07_obtener_existente`
- `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_12_eliminar_existente`
- `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_16_eliminar_aislamiento`

Para errores del `Despachador`, crea o adapta casos que esperen codigos oficiales actuales: objeto invalido -> `INVALID_OBJECT`, operacion invalida -> `INVALID_OPERATION`, instancia inexistente -> `INSTANCE_NOT_FOUND`, dato invalido -> `INVALID_OPERATION` o el codigo oficial que corresponda.

#### Integracion sin red y concurrencia

- `tests/integration/test_interfaces.py::TestIntegracionInterfaces::test_integ_disp_estructuras_01_pila_vacia`
- `tests/integration/test_interfaces.py::TestIntegracionInterfaces::test_integ_disp_estructuras_02_lista_fuera_rango`
- `tests/integration/test_interfaces.py::TestIntegracionInterfaces::test_integ_disp_estructuras_04_flujo_completo_mutacion`
- `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_01_creacion_masiva_competitiva`
- `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_02_escritura_concurrente_misma_lista`
- `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_03_apilado_concurrente_misma_pila`
- `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_04_insercion_concurrente_arbol`
- `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_05_aislamiento_operaciones_independientes`

Antes de hacer gating obligatorio de concurrencia, refuerza estos casos con `threading.Barrier`, captura de excepciones de trabajadores, `join(timeout)` y fallo si algun hilo queda vivo.

### Tests revisados pero no seleccionados para la regresion rapida

- `tests/system/test_performance.py::*`: no deben bloquear cada commit porque dependen de carga del sistema, latencia, scheduler y umbrales temporales. Ejecutalos en job programado, pre-release o manual.
- `tests/system/test_protocol_robustness.py::*` y `tests/system/test_end_to_end.py::*`: son valiosos, pero usan TCP, puertos, arranque de servidor, timeouts y estado de red. Ejecutalos en un job separado de sistema, no en la regresion rapida obligatoria.
- `run_tests.py` y `verify_project.py`: son scripts de verificacion/integracion, no casos pytest atomicos. Pueden citarse como apoyo manual, pero no reemplazan la suite de regresion BOP_2.
- `tests/logs/*`: son evidencia historica, no pruebas ejecutables.
- Casos existentes de `tests/unit/test_dispatcher.py` o `tests/integration/test_interfaces.py` que esperan errores legacy deben excluirse como pruebas directas y reescribirse con el contrato oficial actual si cubren un riesgo importante.

## Adaptacion obligatoria de C a Python

Usa estas equivalencias:

| Requisito BOP para C | Equivalente exigido en Python |
| --- | --- |
| `tests/test_regresion.c` y Unity | Suite pytest con casos independientes y nombres descriptivos, preferentemente en `tests/regression/`. |
| Compilar con `-Werror` | `python -W error -m compileall -q src tests` mas lint bloqueante para errores criticos. |
| gcov/lcov | pytest-cov con reporte de terminal, `coverage.xml`, `htmlcov/` y umbral de 80%. |
| pthread/Helgrind | `threading`, `Barrier`, captura de excepciones, `join` con timeout e invariantes finales. |
| Valgrind | En Python puro: `ResourceWarning` como error y `tracemalloc`. Ejecutar Valgrind real solo si existen extensiones nativas en C. |

El target debe conservar el nombre `valgrind` por compatibilidad con la pauta, pero en este proyecto Python puro debe delegar en la comprobacion de recursos Python y explicar la equivalencia. No instales ni ejecutes Valgrind sobre el interprete CPython como si eso demostrara ausencia de fugas en las estructuras Python.

## Tareas concretas

### 1. Dependencias de desarrollo

Crear `requirements-dev.txt` en la raiz con:

- pytest;
- pytest-cov;
- flake8 u otra herramienta de lint solo si se usa como barrera bloqueante.

Agrega otras dependencias unicamente si son estrictamente necesarias. Usa rangos o versiones reproducibles. No dependas de `doc/etc/requirements.txt` para el pipeline principal salvo que migres su contenido de forma explicita.

### 2. Carpeta de regresion

Crear:

`tests/regression/`

La suite rapida no debe depender de red TCP real, puertos fijos, benchmarks ni tiempos de espera arbitrarios.

### 3. Pruebas de regresion deterministicas

Implementar casos claros e independientes para:

#### List

- create, mediante `ServidorObjetos` o `Despachador`;
- append;
- insert como alias de append si se prueba por `Despachador`;
- get;
- remove;
- size mediante `get_size` o `Despachador`;
- contains;
- clear mediante `Despachador`, porque `DoublyLinkedList` no expone `clear`;
- indice inferior fuera de rango;
- indice superior fuera de rango;
- destroy o ciclo de vida de instancia mediante `ServidorObjetos` o `Despachador`.

Debe haber al menos cinco casos pytest visibles, no una sola funcion con todas las aserciones.

#### Stack

- create, mediante `ServidorObjetos` o `Despachador`;
- push;
- pop;
- LIFO con varios valores;
- peek sin remover;
- is_empty;
- pop en pila vacia;
- peek en pila vacia;
- destroy o ciclo de vida.

Debe haber al menos cinco casos pytest visibles.

#### Tree

- create, mediante `ServidorObjetos` o `Despachador`;
- insert, usando `insertar` si se prueba la clase directa o `insert` si se prueba el `Despachador`;
- search existente;
- search inexistente;
- delete;
- delete de nodo con dos hijos;
- inorder;
- height;
- duplicados;
- valor no encontrado;
- destroy o ciclo de vida.

Debe haber al menos cinco casos pytest visibles.

#### Serializer

- mensaje valido;
- mensaje sin salto de linea;
- mensaje con campos incompletos;
- mensaje con campos extra;
- mensaje vacio;
- serializacion OK;
- serializacion ERROR;
- ciclo compatible solicitud -> deserializacion -> despacho -> serializacion -> respuesta.

No uses `deserialize(serialize(x)) == x`, porque las solicitudes y las respuestas tienen formatos distintos.

#### Dispatcher

- objeto invalido;
- operacion invalida;
- instancia inexistente;
- dato invalido;
- rutas felices basicas para List, Stack y Tree.

#### Concurrencia basica

- creacion simultanea con IDs explicitos distintos;
- competencia por el mismo ID;
- operaciones concurrentes sobre una misma List;
- operaciones concurrentes sobre una misma Stack;
- operaciones concurrentes sobre un mismo Tree;
- operaciones concurrentes sobre instancias separadas;
- validar que no haya corrupcion ni perdida de estado.

Todas las pruebas de hilos deben:

- sincronizar el inicio con `threading.Barrier` o equivalente;
- capturar y propagar excepciones de los trabajadores;
- usar `join(timeout)`;
- fallar si queda un hilo vivo;
- verificar invariantes finales;
- evitar `sleep()` como mecanismo principal de sincronizacion.

### 4. Reutilizacion de pruebas

Reutiliza pruebas existentes cuando sea conveniente, pero asegurate de que `tests/regression/` tenga casos claros, rapidos y estables. No incluyas pruebas legacy unicamente para aumentar cobertura. Si se excluyen, documenta que protegen una interfaz obsoleta y no el contrato oficial actual.

### 5. Makefile

Crear un `Makefile` con, al menos, estos targets:

- `compile`;
- `lint`;
- `test`;
- `regresion`;
- `test_concurrency`;
- `coverage`;
- `valgrind`;
- `resource_check`;
- `ci`;
- `clean`.

Requisitos:

- `make regresion` debe ejecutar la suite de regresion completa sin intervencion.
- Debe imprimir un resumen claro al final mediante pytest.
- `make coverage` debe generar cobertura sobre `src`, producir XML y HTML y fallar si baja de 80%.
- `make test_concurrency` debe ejecutar `tests/system/test_concurrency.py` o, si creaste una copia corregida con sufijo, el archivo corregido y documentado.
- `make valgrind` debe conservar la interfaz BOP y ejecutar la comprobacion de recursos Python mientras no existan extensiones nativas.
- `make resource_check` debe ejecutar pytest con `-X tracemalloc` y `-W error::ResourceWarning`.
- `make ci` debe ejecutar, en orden, compilacion, lint, regresion, concurrencia, cobertura y recursos.
- Los comandos deben ser portables; prefiere `python -W error` frente a la asignacion POSIX `PYTHONWARNINGS=error` cuando el proyecto tambien se usa en Windows.

### 6. Equivalente de "compilar con -Werror"

En Python usa:

```bash
python -W error -m compileall -q src tests
```

Anade una comprobacion estatica bloqueante, sin `--exit-zero`, para errores que puedan romper la ejecucion, por ejemplo:

```bash
python -m flake8 src tests/regression tests/system/test_concurrency.py --select=E9,F63,F7,F82
```

Si decides crear `tests/system/test_concurrency_CORRECCION.py`, actualiza este comando, el `Makefile` y el workflow para apuntar al mismo archivo real. No dejes referencias a archivos inexistentes.

Esto debe estar representado en el Makefile y en pasos visibles del pipeline.

### 7. Workflow de GitHub Actions

Actualizar el workflow existente:

`.github/workflows/python-app.yml`

Opcionalmente puedes renombrarlo a:

`.github/workflows/ci.yml`

Si renombraras el archivo, actualiza el badge del README y evita mantener dos workflows inconsistentes.

El workflow debe:

- ejecutarse en `push` y `pull_request`;
- usar `ubuntu-latest`;
- usar permisos minimos, normalmente `contents: read`;
- instalar Python 3;
- instalar dependencias de `requirements-dev.txt`;
- ejecutar compilacion y lint;
- ejecutar regresion;
- ejecutar concurrencia en un paso separado;
- generar cobertura XML/HTML;
- publicar cobertura con `actions/upload-artifact`;
- ejecutar la comprobacion de recursos Python;
- tener timeout;
- fallar si cualquier comando falla;
- no usar `--exit-zero` en pasos bloqueantes;
- no crear commits ni hacer push automatico de logs.

No instales Valgrind con apt en este proyecto Python puro. Si en el futuro aparecen extensiones nativas, agrega un paso condicional y ejecuta Valgrind con `--error-exitcode=1` sobre el componente nativo.

### 8. README

Crear o actualizar `README.md`:

- agregar badge del workflow CI con el usuario, repositorio y nombre de workflow correctos;
- documentar:

  - `make test`;
  - `make regresion`;
  - `make coverage`;
  - `make test_concurrency`;
  - `make valgrind`;
  - `make resource_check`;
  - `make ci`;
  - `make clean`;

- explicar la adaptacion de C a Python;
- no afirmar que GitHub Actions esta verde si el run no fue observado;
- si no puedes conocer el usuario/repo, usa el placeholder correspondiente al workflow real.

Para el workflow existente:

`https://github.com/<usuario>/<repo>/actions/workflows/python-app.yml/badge.svg`

Si renombraste el workflow a `ci.yml`, usa:

`https://github.com/<usuario>/<repo>/actions/workflows/ci.yml/badge.svg`

### 9. Criterios de automatizacion

Crear la carpeta `docs/` si no existe y luego crear:

`docs/etapa5_criterios_automatizacion.md`

Debe incluir una tabla por componente con:

- componente;
- frecuencia de ejecucion;
- estabilidad/determinismo;
- costo-beneficio;
- si se automatiza o no;
- justificacion.

Debe incluir explicitamente analisis de pruebas de red no deterministicas:

- dependencia de puertos;
- timeouts;
- restricciones de sandbox;
- carga del sistema;
- orden de arranque servidor/cliente;
- estado compartido entre ejecuciones;
- por que algunas pruebas TCP/performance no deben ser gating obligatorio en cada commit;
- en que job o frecuencia si deben ejecutarse.

Debe diferenciar cobertura funcional critica de cobertura de lineas.

### 10. Demostracion de regresion

Crear:

`docs/etapa5_demo_regresion.md`

Debe explicar y evidenciar un ciclo completo:

- rama sugerida;
- estado verde base;
- cambio deliberado sugerido;
- comando para ejecutar localmente;
- fallo local observado;
- commit y push a rama temporal;
- evidencia del pipeline fallido;
- nombre de la prueba que detecto el defecto;
- revert o restauracion;
- evidencia del pipeline corregido;
- conclusion.

Usa como cambio deliberado recomendado romper `stack_pop` o el `Serializer`, porque son regresiones deterministicas. En este codigo, la ruta real de pila pasa por `DynamicStack.pop`, `Despachador._procesar_pila` y `BusClient.stack_pop`; elige una sola alteracion deliberada y documentala. Menciona que eliminar un mutex tambien sirve, pero puede producir fallas no deterministicas.

No presentes "evidencia esperada" como si fuera evidencia observada. Cuando falten hashes, enlaces o capturas, marca `PENDIENTE`.

### 11. Script opcional de demostracion

Crear la carpeta `scripts/` si no existe y, solo si ayuda:

`scripts/demo_regresion_stack_pop.sh`

El script debe:

- mostrar el bloque objetivo;
- aplicar el defecto solo si el archivo no tiene cambios locales;
- marcar el cambio deliberado;
- restaurar unicamente su propia sustitucion;
- no usar `git checkout --` ni descartar cambios del usuario;
- no ejecutarse automaticamente en CI;
- documentar los comandos de prueba y el flujo remoto.

### 12. Informe consolidado

Crear la carpeta `docs/etapa5/` si no existe y luego crear el borrador:

`docs/etapa5/informe_automatizacion.md`

Debe contener:

- portada;
- integrantes y rotacion de roles;
- objetivo y alcance;
- adaptacion de C a Python;
- inventario y matriz de la suite;
- comandos locales;
- pipeline;
- cobertura funcional y de lineas;
- criterios de seleccion;
- demostracion rojo-verde;
- capturas, hashes y enlaces;
- conclusiones y limitaciones.

No exportes una version final a PDF con datos inventados. Si faltan roles o capturas, deja el borrador marcado como incompleto y exporta cuando se incorporen.

## Verificacion antes de finalizar

Ejecuta localmente:

```bash
python -W error -m compileall -q src tests
python -m flake8 src tests/regression tests/system/test_concurrency.py --select=E9,F63,F7,F82
make regresion
make coverage
make test_concurrency
make valgrind
make ci
```

Si `make` no esta disponible en Windows, ejecuta manualmente los comandos equivalentes de cada target y documenta exactamente esa limitacion. El workflow Ubuntu debe seguir usando Make.

Ademas:

- no ocultes fallos;
- no elimines pruebas existentes sin justificacion;
- no reduzcas cobertura artificialmente;
- no marques benchmarks o pruebas TCP inestables como gating rapido;
- no afirmes que un workflow remoto paso si no fue observado;
- conserva los originales y crea archivos corregidos con el mismo nombre base mas el sufijo `_CORRECCION` solo cuando esa sea la instruccion explicita o cuando sea necesario preservar una version historica; si actualizas archivos existentes, manten los comandos apuntando a esos archivos reales.

## Resultado esperado

Al terminar, el repositorio debe contener:

- suite de regresion estable con las cantidades minimas BOP;
- concurrencia sobre List, Stack, Tree e instancias separadas;
- `make regresion` funcional;
- cobertura minima de 80%;
- reportes XML y HTML;
- workflow CI/CD actualizado en `.github/workflows/python-app.yml` o renombrado coherentemente a `.github/workflows/ci.yml`;
- target `valgrind` adaptado y comprobacion de recursos Python;
- `README.md` con badge correcto;
- documentacion completa de criterios de automatizacion;
- documentacion de demostracion con evidencia local real;
- campos pendientes claramente marcados para evidencia remota y roles;
- borrador del informe de automatizacion listo para completar y exportar a PDF.
