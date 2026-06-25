# Seleccion de pruebas para regresion - Etapa 5 BOP_2

## Objetivo

Este documento explica que pruebas existentes del repositorio se consideran mas importantes y utiles para la etapa de regresion del proyecto Bus de Objetos, de acuerdo con la rubrica BOP_2 para regresion y automatizacion.

El criterio principal no fue incluir la mayor cantidad posible de pruebas, sino seleccionar una suite que sea rapida, repetible, deterministica y capaz de detectar regresiones en funcionalidades criticas. La regresion debe servir como barrera de cambio en cada push o pull request, por lo que se priorizan pruebas sin red TCP, sin puertos fijos, sin benchmarks y sin dependencias de carga del sistema.

## Criterios de seleccion aplicados

| Criterio | Aplicacion en este repositorio |
| --- | --- |
| Funcionalidad critica | Se seleccionan pruebas de List, Stack, Tree, Serializer, Dispatcher, Object Server e invariantes basicas de concurrencia. |
| Frecuencia de ejecucion | La suite seleccionada debe ejecutarse en cada commit, push y pull request. |
| Determinismo | Se priorizan pruebas unitarias, de integracion sin red y concurrencia sin TCP. |
| Costo-beneficio | Se eligen casos que cubren operaciones centrales con bajo tiempo de ejecucion y fallos faciles de diagnosticar. |
| Contrato actual | Se excluyen o adaptan pruebas que validan codigos legacy y no el contrato oficial actual del proyecto. |
| Riesgo historico | Se incluyen limites, estructuras vacias, duplicados, busqueda negativa, borrados complejos y concurrencia sobre estado compartido. |

## Pruebas seleccionadas para integrar la regresion

### List

| Test seleccionado | Riesgo cubierto | Justificacion |
| --- | --- | --- |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_01_insertar_valor_valido` | Insercion base en lista vacia | Es el flujo minimo que habilita todas las demas operaciones de lista. Si falla, la estructura queda inutilizable. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_02_insertar_multiples_valores` | Inserciones sucesivas | Protege enlaces entre nodos y crecimiento de la lista. Tiene alto valor porque detecta perdida de estado entre operaciones. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_06_obtener_posicion_cero_limite` | Lectura en limite inferior valido | Cubre el indice inicial, punto tipico de errores de frontera. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_08_obtener_posicion_superior_limite` | Lectura en limite superior valido | Detecta errores off-by-one en `size - 1`. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_09_obtener_fuera_rango_inferior_limite` | Rechazo de indice negativo | Protege el contrato de errores `OUT_OF_BOUNDS` ante indices invalidos. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_10_obtener_fuera_rango_superior_limite` | Rechazo de indice igual o mayor al tamano | Cubre el limite superior invalido, critico para evitar lecturas inexistentes. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_11_remover_cabeza_limite` | Remocion del primer nodo | Es una mutacion critica porque cambia la cabeza de la lista. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_13_remover_medio` | Remocion de nodo intermedio | Verifica que los enlaces previos y siguientes quedan consistentes. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_18_tamano_multiples_elementos` | Conteo tras varias inserciones | Protege la metrica de tamano usada por cliente, dispatcher y validaciones. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_21_contiene_existente_cabeza` | Busqueda positiva | Cubre `contains` con coincidencia existente. |
| `tests/unit/test_list.py::TestDoublyLinkedList::test_cp_lista_23_contiene_inexistente` | Busqueda negativa | Evita falsos positivos al consultar datos ausentes. |

Estos casos superan el minimo BOP_2 de cinco pruebas criticas para List y cubren insercion, acceso, limites, remocion, tamano y busqueda. Para regresion completa se debe agregar tambien ciclo de vida `create`/`destroy` mediante `Despachador` o `ServidorObjetos`, porque `DoublyLinkedList` no expone esos metodos directamente.

### Stack

| Test seleccionado | Riesgo cubierto | Justificacion |
| --- | --- | --- |
| `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_01_apilar_valor_valido_vacia` | Push inicial | Comprueba que la pila acepta el primer dato y deja de estar vacia. |
| `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_02_apilar_multiples_valores` | Push sucesivo | Verifica que el tope se actualiza al apilar mas de un elemento. |
| `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_06_desapilar_elemento_unico_limite` | Pop del unico elemento | Cubre el borde entre pila con un elemento y pila vacia. |
| `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_07_desapilar_elementos_LIFO` | Orden LIFO | Es el contrato central de la pila. Una regresion aqui rompe la semantica principal. |
| `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_08_desapilar_pila_vacia_limite` | Pop en estructura vacia | Valida el error `EMPTY_STRUCTURE`, clave para cliente y dispatcher. |
| `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_12_observar_no_altera_pila` | Peek no destructivo | Detecta regresiones donde observar remueve accidentalmente el tope. |
| `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_13_observar_pila_vacia_limite` | Peek en pila vacia | Protege el manejo de error sin modificar estado. |
| `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_16_vacia_inicialmente` | Estado inicial | Asegura que una pila nueva parte en estado consistente. |
| `tests/unit/test_stack.py::TestDynamicStack::test_cp_pila_18_vacia_tras_pop` | Estado posterior a pop | Cubre transicion a vacio tras remover el unico dato. |

La seleccion cubre push, pop, LIFO, peek, errores e invariantes de vacio. Es de muy bajo costo y alto valor para una suite por commit.

### Tree

| Test seleccionado | Riesgo cubierto | Justificacion |
| --- | --- | --- |
| `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_01_insertar_raiz` | Creacion de raiz | Es el caso minimo para iniciar el arbol y detectar errores de estructura vacia. |
| `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_04_insertar_duplicado_excepcion` | Duplicados | Protege la regla de unicidad de valores. |
| `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_06_insertar_multiples_niveles` | Insercion en varios niveles | Verifica ubicacion izquierda/derecha y estructura multinivel. |
| `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_08_buscar_raiz` | Busqueda positiva | Cubre la busqueda de un valor existente. |
| `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_10_buscar_inexistente` | Busqueda negativa | Evita falsos positivos. |
| `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_14_eliminar_nodo_con_dos_hijos` | Eliminacion compleja | Es una de las mutaciones mas riesgosas en un BST porque requiere reestructuracion. |
| `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_20_inorden_ordenado` | Recorrido ordenado | Comprueba la propiedad fundamental del arbol binario de busqueda. |
| `tests/unit/test_tree.py::TestArbolBinarioBusqueda::test_cp_arbol_26_altura_balanceado` | Calculo de altura | Protege una operacion consultiva derivada de la estructura. |

Estos tests cubren operaciones felices, errores y propiedades estructurales. Se consideran mas utiles que probar todas las variantes equivalentes de insercion o recorrido en la regresion rapida.

### Serializer

| Test seleccionado | Riesgo cubierto | Justificacion |
| --- | --- | --- |
| `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_01_deserializar_valido` | Parseo de solicitud valida | Es el punto de entrada del protocolo. |
| `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_02_deserializar_sin_salto_linea` | Mensaje sin terminador | Valida una frontera importante del protocolo de tramas. |
| `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_03_deserializar_faltan_campos` | Campos incompletos | Evita aceptar mensajes ambiguos o corruptos. |
| `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_04_deserializar_campos_vacios` | Campos obligatorios vacios | Protege validaciones minimas de `object`, `operation` e `id`. |
| `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_06_deserializar_datos_vacios_valido` | Data vacia permitida | Cubre operaciones como `pop`, `peek`, `create` y `destroy`. |
| `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_07_serializar_exito_completo` | Respuesta OK | Verifica que una respuesta exitosa se emite con formato oficial. |
| `tests/unit/test_serializer.py::TestSerializer::test_cp_serializador_08_serializar_error` | Respuesta ERROR | Verifica la conversion a `ERROR|codigo`. |

Ademas de estos tests existentes, la regresion debe incluir un caso nuevo de ciclo completo: solicitud valida, `Serializer.deserialize`, `Despachador.procesar_comando`, `Serializer.serialize` y respuesta final. No corresponde usar `deserialize(serialize(x)) == x` porque solicitudes y respuestas tienen formatos diferentes.

### Dispatcher y Object Server sin TCP

| Test seleccionado | Riesgo cubierto | Justificacion |
| --- | --- | --- |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_01_create_ok` | Creacion por dispatcher | Protege el ciclo de vida inicial desde el comando. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_04_destroy_ok` | Eliminacion por dispatcher | Protege liberacion de instancia y ciclo de vida. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_11_lista_append` | Ruta feliz List append | Valida enrutamiento hacia List. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_12_lista_size` | Ruta feliz List size | Verifica consulta derivada tras mutacion. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_13_lista_get` | Ruta feliz List get | Protege conversion de indice y respuesta. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_14_lista_remove` | Ruta feliz List remove | Cubre mutacion de lista via dispatcher. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_15_lista_contains` | Ruta feliz List contains | Protege busqueda via dispatcher. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_16_pila_push` | Ruta feliz Stack push | Valida enrutamiento hacia Stack. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_17_pila_pop` | Ruta feliz Stack pop | Es clave para detectar la regresion demostrable recomendada. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_18_pila_peek` | Ruta feliz Stack peek | Asegura consulta no destructiva por dispatcher. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_19_pila_isempty` | Ruta feliz Stack isempty | Cubre estado de pila por protocolo interno. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_21_arbol_insert` | Ruta feliz Tree insert | Valida conversion de dato y enrutamiento. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_22_arbol_search` | Ruta feliz Tree search | Protege consulta de arbol. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_23_arbol_delete` | Ruta feliz Tree delete | Cubre mutacion de arbol por dispatcher. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_24_arbol_inorder` | Ruta feliz Tree inorder | Verifica serializacion interna del recorrido. |
| `tests/unit/test_dispatcher.py::TestDespachador::test_cp_despachador_25_arbol_height` | Ruta feliz Tree height | Cubre consulta derivada del arbol. |
| `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_01_crear_lista` | Registro de List | Asegura creacion de tipo correcto. |
| `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_02_crear_pila` | Registro de Stack | Asegura creacion de tipo correcto. |
| `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_03_crear_arbol` | Registro de Tree | Asegura creacion de tipo correcto. |
| `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_04_crear_duplicado` | IDs duplicados | Protege no sobrescribir instancias existentes. |
| `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_07_obtener_existente` | Obtencion con lock | Verifica que el servidor entrega instancia y cerrojo asociado. |
| `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_12_eliminar_existente` | Eliminacion de registro | Protege ciclo de vida y limpieza de estado. |
| `tests/unit/test_object_server.py::TestServidorObjetos::test_cp_servidor_16_eliminar_aislamiento` | Aislamiento entre objetos | Asegura que eliminar una instancia no afecta otras. |

Tambien se deben crear o adaptar pruebas de error del dispatcher para el contrato actual: objeto invalido, operacion invalida, instancia inexistente y dato invalido. En los tests actuales varios de esos escenarios existen, pero esperan codigos legacy, por eso no se seleccionan directamente.

### Integracion sin red

| Test seleccionado | Riesgo cubierto | Justificacion |
| --- | --- | --- |
| `tests/integration/test_interfaces.py::TestIntegracionInterfaces::test_integ_disp_estructuras_01_pila_vacia` | Error desde estructura a dispatcher | Verifica propagacion de `EMPTY_STRUCTURE` sin usar TCP. |
| `tests/integration/test_interfaces.py::TestIntegracionInterfaces::test_integ_disp_estructuras_02_lista_fuera_rango` | Error de rango por dispatcher | Verifica propagacion de `OUT_OF_BOUNDS` sin red. |
| `tests/integration/test_interfaces.py::TestIntegracionInterfaces::test_integ_disp_estructuras_04_flujo_completo_mutacion` | Mutacion y verificacion cruzada | Valida que Dispatcher y Object Server mantienen estado coherente. |

Se seleccionan solo las pruebas de integracion que no dependen del formato legacy de respuesta serializada y que ejercitan interfaces internas estables.

### Concurrencia

| Test seleccionado | Riesgo cubierto | Justificacion |
| --- | --- | --- |
| `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_01_creacion_masiva_competitiva` | Competencia por el mismo ID | Protege la exclusion mutua del registro global. |
| `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_02_escritura_concurrente_misma_lista` | Escrituras concurrentes en List | Verifica que no se pierden inserciones ni se corrompe el tamano. |
| `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_03_apilado_concurrente_misma_pila` | Escrituras concurrentes en Stack | Verifica integridad del conteo recuperado por pops. |
| `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_04_insercion_concurrente_arbol` | Inserciones concurrentes en Tree | Protege consistencia del recorrido inorden final. |
| `tests/system/test_concurrency.py::TestConcurrenciaSistema::test_conc_05_aislamiento_operaciones_independientes` | Instancias separadas | Asegura que operaciones concurrentes no contaminan otros IDs. |

Estas pruebas cumplen el espiritu BOP_2 de concurrencia basica sin depender de TCP. Antes de convertirlas en gating obligatorio deben fortalecerse con `threading.Barrier`, captura y propagacion de excepciones de hilos, `join(timeout)` y fallo explicito si queda algun hilo vivo.

## Pruebas revisadas pero no seleccionadas

### List no seleccionadas

| Tests no seleccionados | Motivo |
| --- | --- |
| `test_cp_lista_03_insertar_cadena_vacia` | Es util, pero menos critica que insercion normal, multiples inserciones y limites. Puede quedar en suite completa, no en nucleo minimo. |
| `test_cp_lista_04_insertar_cadena_larga` | Aporta valor de frontera, pero puede incrementar costo sin cubrir una regla distinta del append basico. Candidata a ejecucion completa o programada. |
| `test_cp_lista_05_insertar_valor_nulo_invalido` | Importante para robustez interna, pero la regresion BOP_2 prioriza contrato funcional y errores de protocolo. Puede agregarse si el tiempo de suite lo permite. |
| `test_cp_lista_07_obtener_posicion_intermedia_valida` | Redundante frente a lectura en indice 0, lectura en `size - 1` y remocion intermedia. |
| `test_cp_lista_12_remover_cola_limite` | Valioso, pero se priorizaron remocion de cabeza y medio por mayor riesgo estructural. |
| `test_cp_lista_14_remover_fuera_rango_inferior`, `test_cp_lista_15_remover_fuera_rango_superior` | Cubren limites invalidos de remove; se consideran secundarios porque ya se cubre `OUT_OF_BOUNDS` con get y remove feliz. |
| `test_cp_lista_16_tamano_vacia`, `test_cp_lista_17_tamano_un_elemento`, `test_cp_lista_19_tamano_tras_remover`, `test_cp_lista_20_tamano_remover_invalido` | Variantes utiles, pero redundantes frente a tamano con multiples elementos y operaciones de remove seleccionadas. |
| `test_cp_lista_22_contiene_existente_cola`, `test_cp_lista_24_contiene_en_lista_vacia`, `test_cp_lista_25_contiene_valor_nulo_invalido` | Casos complementarios de `contains`; no son el nucleo minimo porque ya se cubre existencia y ausencia. |

### Stack no seleccionadas

| Tests no seleccionados | Motivo |
| --- | --- |
| `test_cp_pila_03_apilar_cadena_vacia` | Caso de dato limite, menos relevante que LIFO y estructura vacia. |
| `test_cp_pila_04_apilar_cadena_larga` | Mas cercano a robustez/performance que a regresion funcional critica. |
| `test_cp_pila_05_apilar_valor_nulo_invalido` | Util para validacion interna, pero secundario frente a contrato LIFO y errores `EMPTY_STRUCTURE`. |
| `test_cp_pila_09_desapilar_tras_vaciar` | Redundante con pop del unico elemento y pop en pila vacia. |
| `test_cp_pila_10_desapilar_intercalado_push` | Buen escenario combinado, pero la regresion rapida prefiere casos atomicos de diagnostico simple. |
| `test_cp_pila_11_observar_elemento_unico`, `test_cp_pila_14_observar_tras_multiples_push`, `test_cp_pila_15_observar_tras_pop` | Variantes de peek cubiertas suficientemente por peek no destructivo y peek vacio. |
| `test_cp_pila_17_no_vacia_con_elemento`, `test_cp_pila_19_no_vacia_multiples_elementos`, `test_cp_pila_20_estado_consistente_tras_error` | Variantes de estado. Pueden quedar en suite unitaria completa, no son obligatorias para el nucleo BOP_2. |

### Tree no seleccionadas

| Tests no seleccionados | Motivo |
| --- | --- |
| `test_cp_arbol_02_insertar_menor_izquierdo`, `test_cp_arbol_03_insertar_mayor_derecho` | Cubren ramas individuales, pero multiples niveles ya comprueba izquierda y derecha en conjunto. |
| `test_cp_arbol_05_insertar_nulo_excepcion` | Validacion de entrada interna, secundaria frente a estructura, busqueda, duplicados y eliminacion. |
| `test_cp_arbol_07_buscar_en_arbol_vacio` | Caso limite util, pero menos critico que busqueda existente e inexistente con arbol poblado. |
| `test_cp_arbol_09_buscar_hoja`, `test_cp_arbol_11_buscar_valores_negativos` | Variantes de busqueda cubiertas por raiz e inexistente; negativas pueden quedar en suite completa. |
| `test_cp_arbol_12_eliminar_hoja`, `test_cp_arbol_13_eliminar_nodo_con_un_hijo`, `test_cp_arbol_15_eliminar_raiz` | Son utiles, pero se eligio eliminar nodo con dos hijos por ser el caso de mayor riesgo estructural. |
| `test_cp_arbol_16_eliminar_inexistente`, `test_cp_arbol_17_eliminar_en_arbol_vacio` | Casos de error complementarios; pueden incluirse si se amplia la regresion. |
| `test_cp_arbol_18_inorden_vacio`, `test_cp_arbol_19_inorden_un_elemento`, `test_cp_arbol_21_inorden_cadenas`, `test_cp_arbol_22_inorden_tras_eliminar` | Variantes de recorrido; el inorden ordenado numerico cubre la propiedad central. |
| `test_cp_arbol_23_altura_vacio`, `test_cp_arbol_24_altura_raiz`, `test_cp_arbol_25_altura_lineal`, `test_cp_arbol_27_altura_tras_eliminar` | Variantes de altura; se priorizo altura balanceada porque valida calculo sobre varios niveles. |
| `test_cp_arbol_28_buscar_valor_nulo_lanza_error` | Validacion defensiva interna; no es parte del nucleo minimo de regresion funcional. |

### Serializer no seleccionadas

| Tests no seleccionados | Motivo |
| --- | --- |
| `test_cp_serializador_05_deserializar_nulo` | Prueba de tipo incorrecto interno; util, pero menos representativa del flujo real de red, que entrega strings. |
| `test_cp_serializador_09_serializar_diccionario_incompleto` | Caso tolerante de diccionario incompleto; no representa respuesta normal del dispatcher. |
| `test_cp_serializador_10_serializar_diccionario_vacio` | Similar al anterior, tiene bajo valor como regresion critica. |
| `test_cp_serializador_11_serializar_diccionario_nulo` | Valida una excepcion de uso incorrecto del API interno; no debe ser nucleo por commit. |

### Dispatcher no seleccionado directamente

| Tests no seleccionados | Motivo |
| --- | --- |
| `test_cp_despachador_02_create_ya_existe` | Espera `ERROR_YA_EXISTE`, codigo legacy. El escenario es importante, pero debe adaptarse al contrato oficial actual. |
| `test_cp_despachador_03_create_tipo_desconocido` | Espera `ERROR_TIPO_DESCONOCIDO`, legacy. Debe reescribirse esperando `INVALID_OBJECT`. |
| `test_cp_despachador_05_destroy_no_existe` | Espera `ERROR_NO_EXISTE`, legacy. Debe adaptarse a `INSTANCE_NOT_FOUND`. |
| `test_cp_despachador_06_comando_vacio` | Escenario ambiguo: comando incompleto no representa bien el contrato de entrada tras `Serializer.deserialize`. Debe definirse como `INVALID_MESSAGE` en el borde de protocolo o adaptarse con expectativa oficial. |
| `test_cp_despachador_07_objeto_no_existe` | Espera `ERROR_NO_EXISTE`, legacy. El escenario debe mantenerse, pero con `INSTANCE_NOT_FOUND`. |
| `test_cp_despachador_08_tipo_incoherente_al_despachar` | Espera `ERROR_TIPO_DESCONOCIDO`, legacy. Debe adaptarse a `INVALID_OBJECT`. |
| `test_cp_despachador_09_operacion_desconocida` | Espera `ERROR_OPERACION_INVALIDA`, legacy. Debe adaptarse a `INVALID_OPERATION`. |
| `test_cp_despachador_10_captura_excepcion_generica` | Usa mock para forzar falla interna. Es util para robustez, pero menos representativo del flujo funcional normal. Si se usa, debe esperar `SERVER_ERROR`. |
| `test_cp_despachador_20_pila_vacia_pop` | Espera `ERROR_EMPTY_STRUCTURE`, legacy. Debe adaptarse a `EMPTY_STRUCTURE`. |
| `test_cp_despachador_26_arbol_duplicado` | Espera `ERROR_VALOR_DUPLICADO`, legacy. Debe adaptarse a `DUPLICATE_VALUE`. |
| `test_cp_despachador_27_arbol_valor_invalido` | Espera `ERROR_VALOR_INVALIDO`, legacy. Debe adaptarse a `INVALID_OPERATION`. |
| `test_cp_despachador_28_arbol_eliminar_inexistente` | Espera `ERROR_VALOR_NO_ENCONTRADO`, legacy. Debe adaptarse a `NOT_FOUND`. |
| `test_cp_despachador_29_arbol_conflicto_tipos` | Espera `ERROR_TIPO_INVALIDO`, legacy/no oficial. Debe redefinirse segun contrato actual. |
| `test_cp_despachador_30_pila_rechazar_negativos` | Espera `ERROR_VALOR_NEGATIVO`, legacy/no oficial. Ademas el contrato actual no prohibe explicitamente negativos para stack. |

### Object Server no seleccionado

| Tests no seleccionados | Motivo |
| --- | --- |
| `test_cp_servidor_05_crear_tipo_desconocido` | Valido como robustez, pero el dispatcher ya debe mapear tipos invalidos a codigo oficial. |
| `test_cp_servidor_06_crear_case_insensitive` | Complementario, no critico para detectar regresiones principales. |
| `test_cp_servidor_08_obtener_inexistente` | Cubierto indirectamente por errores de instancia inexistente en dispatcher. |
| `test_cp_servidor_09_obtener_independencia_locks`, `test_cp_servidor_10_obtener_consistencia_instancia`, `test_cp_servidor_11_obtener_tras_creacion_masiva` | Buenos para suite completa, pero mas internos que funcionales. |
| `test_cp_servidor_13_eliminar_inexistente`, `test_cp_servidor_14_eliminar_recrear`, `test_cp_servidor_15_eliminar_vacio` | Casos complementarios de ciclo de vida; no son nucleo minimo. |
| `test_cp_servidor_17_crear_objeto_id_vacio_lanza_error` | En la implementacion actual el servidor no valida explicitamente ID vacio; debe revisarse antes de usar como regresion. |
| `test_cp_servidor_18_crear_objeto_limite_capacidad` | Puede depender de configuracion de `max_objects`; util, pero no esencial para cada commit. |

### Integracion no seleccionada

| Tests no seleccionados | Motivo |
| --- | --- |
| `test_integ_ser_disp_01_flujo_normal` | Espera formato serializado antiguo `object|operation|id|data`. Debe adaptarse a `OK|id` o `ERROR|codigo` para el contrato actual. |
| `test_integ_ser_disp_02_trama_malformada` | Espera serializacion antigua del error. El escenario es valioso, pero debe reescribirse con `ERROR|INVALID_MESSAGE`. |
| `test_integ_ser_disp_03_operacion_desconocida` | Espera respuesta serializada legacy. Debe adaptarse a `ERROR|INVALID_OPERATION`. |
| `test_integ_disp_server_01_creacion_destruccion` | Es correcto, pero queda cubierto por pruebas seleccionadas de dispatcher y object server. Puede permanecer en suite de integracion completa. |
| `test_integ_disp_server_02_id_inexistente` | Espera `ERROR_NO_EXISTE`, legacy. Debe adaptarse a `INSTANCE_NOT_FOUND`. |
| `test_integ_disp_server_03_colision_ids` | Espera `ERROR_YA_EXISTE`, legacy. Debe adaptarse al contrato actual. |
| `test_integ_disp_estructuras_03_arbol_duplicado` | Espera `ERROR_VALOR_DUPLICADO`, legacy. Debe adaptarse a `DUPLICATE_VALUE`. |

### Sistema TCP no seleccionado para regresion rapida

| Archivo o tests | Motivo |
| --- | --- |
| `tests/system/test_end_to_end.py::*` | Son pruebas valiosas de usuario final, pero dependen de servidor TCP, puerto, orden de arranque, sockets y timeouts. Deben ejecutarse en job separado de sistema, no como barrera rapida de cada commit. |
| `tests/system/test_protocol_robustness.py::*` | Validan robustez real de red, pero usan socket TCP y puerto fijo. Deben moverse a job separado con puerto dinamico o ejecucion nocturna/pre-release. |
| `tests/system/test_performance.py::*` | Son benchmarks. Su resultado depende de CPU, carga del runner, scheduler, latencia y umbrales. No deben bloquear cada commit; conviene ejecutarlos manualmente, por release o como workflow programado. |
| `tests/system/test_runner.py` | Es un runner auxiliar, no una prueba atomica de regresion. Puede usarse para informes manuales de sistema. |

### Otros elementos no seleccionados

| Elemento | Motivo |
| --- | --- |
| `run_tests.py` | Script de integracion manual que ejecuta cliente contra servidor. No es una prueba pytest atomica ni deterministica para CI rapido. |
| `verify_project.py` | Script amplio de verificacion. Mezcla importaciones, estructuras, dispatcher y TCP; sirve como chequeo manual, pero no reemplaza casos de regresion independientes. |
| `tests/logs/*` | Son bitacoras historicas de ejecucion, no pruebas ejecutables. |

## Recomendacion de estructura para la regresion

La suite BOP_2 deberia quedar en `tests/regression/` con pruebas copiadas o adaptadas de las seleccionadas. La organizacion recomendada es:

| Archivo sugerido | Contenido |
| --- | --- |
| `tests/regression/test_regression_list.py` | Casos seleccionados de List mas ciclo de vida por dispatcher. |
| `tests/regression/test_regression_stack.py` | Casos seleccionados de Stack y pop/peek vacio. |
| `tests/regression/test_regression_tree.py` | Casos seleccionados de Tree, duplicados y delete complejo. |
| `tests/regression/test_regression_serializer.py` | Casos seleccionados de Serializer y ciclo completo solicitud-respuesta. |
| `tests/regression/test_regression_dispatcher.py` | Rutas felices y errores oficiales actuales del Dispatcher. |
| `tests/regression/test_regression_concurrency.py` | Concurrencia sin TCP con barrera, timeout e invariantes finales. |

## Frecuencia recomendada

| Tipo de prueba | Frecuencia | Bloquea CI |
| --- | --- | --- |
| Regresion seleccionada sin TCP | Cada push y pull request | Si |
| Concurrencia sin TCP fortalecida | Cada push y pull request | Si |
| Unitarias completas | Cada push o al menos pull request | Si, si estan alineadas al contrato actual |
| Integracion TCP | Pull request o job separado | Preferible separado |
| Robustez TCP | Pull request, main o programada | Preferible separado |
| Performance | Manual, programada o pre-release | No en cada commit |

## Conclusion

La seleccion propuesta cubre mas del 80% de las funcionalidades criticas solicitadas por BOP_2 sin convertir la regresion en una suite lenta o inestable. Las pruebas no seleccionadas no se descartan por ser inutiles: muchas deben conservarse en suites completas, jobs separados o ejecuciones manuales. La diferencia es que no todas tienen el mismo valor como barrera rapida de regresion.

La accion mas importante antes de automatizar es adaptar los escenarios legacy al contrato oficial actual del proyecto. Mantener pruebas que esperan codigos antiguos haria que la regresion mida compatibilidad obsoleta en vez de proteger el comportamiento vigente del Bus de Objetos.
