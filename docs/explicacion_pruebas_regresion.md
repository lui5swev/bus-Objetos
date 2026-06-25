# Explicacion detallada de las pruebas de regresion

## Proposito del documento

Este documento explica, en lenguaje sencillo, que hace cada archivo y cada prueba de la suite ubicada en:

```text
tests/regression/
```

La idea es que una persona con conocimiento minimo del proyecto pueda entender por que existe cada prueba, que comportamiento protege y que tipo de error podria detectar.

## Que es una prueba de regresion

Una prueba de regresion sirve para comprobar que algo que antes funcionaba no se rompio despues de hacer cambios en el codigo.

En este proyecto, la regresion protege las partes mas importantes del Bus de Objetos:

- `List`: lista doblemente enlazada.
- `Stack`: pila dinamica.
- `Tree`: arbol binario de busqueda.
- `Serializer`: convierte mensajes de texto en comandos y respuestas.
- `Dispatcher`: recibe comandos ya interpretados y decide que operacion ejecutar.
- `Object Server`: guarda las instancias de objetos.
- Concurrencia: verifica que varios hilos puedan operar sin corromper el estado.
- Adaptadores de cliente/servidor: comprueban partes de la capa TCP sin depender de una red real.

## Archivo `tests/regression/conftest.py`

Este archivo no contiene pruebas directas, pero define herramientas que usan varias pruebas.

### Fixture `object_server`

Esta fixture crea un `ServidorObjetos` nuevo para cada prueba que lo necesite.

Que significa:

- Un `ServidorObjetos` es el componente que guarda las instancias creadas, por ejemplo una lista con ID `lista1` o una pila con ID `stack1`.
- Crear uno nuevo por prueba evita que una prueba contamine a otra.

Por que importa:

- Si dos pruebas compartieran el mismo servidor, una podria dejar objetos creados y alterar el resultado de la siguiente.
- La regresion necesita pruebas independientes y repetibles.

### Fixture `dispatcher`

Esta fixture crea un `Despachador` conectado al `ServidorObjetos`.

Que significa:

- El `Despachador` recibe comandos como "crea una lista", "haz pop a una pila" o "busca un valor en un arbol".
- Luego llama al objeto correcto dentro del servidor.

Por que importa:

- Muchas pruebas no prueban solo la estructura directa, sino el flujo real del sistema: comando -> dispatcher -> objeto.

### Funcion auxiliar `dispatch`

Esta funcion simplifica el envio de comandos al dispatcher.

En vez de escribir siempre un diccionario completo como:

```python
{"object": "list", "operation": "append", "id": "list1", "data": "A"}
```

la prueba puede escribir:

```python
dispatch(dispatcher, "list", "append", "list1", "A")
```

La funcion retorna solo el campo `data` de la respuesta.

Por que importa:

- Hace que las pruebas sean mas faciles de leer.
- Permite concentrarse en el resultado esperado, por ejemplo `OK`, `EMPTY_STRUCTURE` o `INSTANCE_NOT_FOUND`.

### Funcion auxiliar `run_threads_concurrently`

Esta funcion ejecuta varias tareas al mismo tiempo usando hilos.

Hace cuatro cosas importantes:

1. Usa una `Barrier` para que todos los hilos empiecen casi al mismo tiempo.
2. Captura excepciones que ocurran dentro de los hilos.
3. Usa `join(timeout)` para evitar que una prueba quede colgada para siempre.
4. Falla si algun hilo queda vivo o si alguno lanzo una excepcion.

Por que importa:

- Las pruebas de concurrencia deben ser exigentes, pero tambien controladas.
- Sin una barrera, los hilos podrian ejecutarse uno despues de otro y no probar realmente competencia.
- Sin timeout, un error podria dejar el pipeline detenido.

## Archivo `tests/regression/test_regression_list.py`

Este archivo prueba la estructura `DoublyLinkedList`, es decir, una lista doblemente enlazada. Tambien prueba algunas operaciones de lista pasando por el `Dispatcher`.

Una lista doblemente enlazada guarda elementos en nodos. Cada nodo apunta al siguiente y al anterior. Por eso, operaciones como insertar, obtener y remover deben mantener bien esos enlaces.

### `test_list_append_first_value`

Objetivo:

Verificar que se puede insertar el primer valor en una lista vacia.

Pasos:

1. Crea una lista vacia.
2. Agrega el valor `"Data1"`.
3. Revisa que el tamano sea `1`.
4. Revisa que el valor en la posicion `0` sea `"Data1"`.

Resultado esperado:

- La lista debe tener exactamente un elemento.
- El primer elemento debe ser el valor insertado.

Por que importa:

- Insertar el primer elemento es un caso especial porque la lista no tiene cabeza ni cola antes de la operacion.
- Si esta prueba falla, operaciones basicas de lista estan rotas.

Que regresion detectaria:

- Que `append` no aumente el tamano.
- Que `append` no guarde el valor.
- Que `get(0)` no lea el primer nodo correctamente.

### `test_list_append_multiple_values_preserves_order`

Objetivo:

Verificar que al insertar varios valores, la lista conserva el orden de insercion.

Pasos:

1. Crea una lista vacia.
2. Inserta `"Data1"`.
3. Inserta `"Data2"`.
4. Revisa que el tamano sea `2`.
5. Revisa que la posicion `0` sea `"Data1"`.
6. Revisa que la posicion `1` sea `"Data2"`.

Resultado esperado:

- La lista debe contener dos valores.
- Los valores deben estar en el mismo orden en que fueron agregados.

Por que importa:

- Una lista debe mantener secuencia.
- Tambien prueba que el enlace entre primer y segundo nodo se construya bien.

Que regresion detectaria:

- Que el segundo nodo no se conecte.
- Que el orden se invierta accidentalmente.
- Que el tamano no se actualice correctamente.

### `test_list_get_valid_boundaries`

Objetivo:

Comprobar que se pueden leer correctamente los indices validos de los extremos: primero y ultimo.

Pasos:

1. Crea una lista.
2. Inserta `"A"` y `"B"`.
3. Lee la posicion `0`.
4. Lee la posicion `size - 1`, que corresponde al ultimo elemento.

Resultado esperado:

- La posicion `0` debe devolver `"A"`.
- La ultima posicion valida debe devolver `"B"`.

Por que importa:

- Los errores de limite son comunes en listas.
- Este caso protege tanto el borde inferior como el borde superior valido.

Que regresion detectaria:

- Errores de indice inicial.
- Errores de tipo "off by one", por ejemplo tratar `size - 1` como invalido.

### `test_list_get_rejects_out_of_bounds_indexes`

Objetivo:

Verificar que la lista rechaza indices fuera de rango.

Pasos:

1. Crea una lista.
2. Inserta `"A"`.
3. Intenta leer la posicion `-1`.
4. Intenta leer la posicion `1`.

Resultado esperado:

- Ambos accesos deben devolver `OUT_OF_BOUNDS`.

Por que importa:

- Con una lista de un elemento, solo el indice `0` es valido.
- `-1` esta antes del inicio.
- `1` esta justo despues del final.

Que regresion detectaria:

- Que la lista acepte indices negativos.
- Que la lista permita leer fuera del tamano real.
- Que no se use el codigo de error oficial.

### `test_list_remove_head_and_middle_keeps_links_consistent`

Objetivo:

Verificar que remover elementos mantiene la lista internamente consistente.

Pasos:

1. Crea una lista con `"A"`, `"B"`, `"C"` y `"D"`.
2. Remueve la posicion `0`, que contiene `"A"`.
3. Luego remueve la posicion `1`.
4. Despues de remover `"A"`, la lista queda `"B"`, `"C"`, `"D"`, asi que la posicion `1` contiene `"C"`.
5. Comprueba que quedan dos elementos.
6. Comprueba que los valores restantes son `"B"` y `"D"`.

Resultado esperado:

- Primero se remueve `"A"`.
- Luego se remueve `"C"`.
- La lista queda con `"B"` y `"D"` en ese orden.

Por que importa:

- Remover la cabeza cambia el inicio de la lista.
- Remover un nodo del medio obliga a reconectar los nodos vecinos.

Que regresion detectaria:

- Que la cabeza no se actualice.
- Que los enlaces `next` y `prev` queden rotos.
- Que el tamano quede incorrecto.

### `test_list_size_and_contains`

Objetivo:

Verificar que la lista calcula bien su tamano y que puede buscar valores.

Pasos:

1. Crea una lista.
2. Inserta `"A"`, `"B"` y `"C"`.
3. Comprueba que el tamano sea `3`.
4. Comprueba que `"A"` esta en la lista.
5. Comprueba que `"Z"` no esta en la lista.

Resultado esperado:

- `get_size()` debe devolver `3`.
- `contains("A")` debe ser `True`.
- `contains("Z")` debe ser `False`.

Por que importa:

- El tamano se usa para validar indices y reportar estado.
- `contains` debe distinguir entre valores existentes y ausentes.

Que regresion detectaria:

- Conteo incorrecto de nodos.
- Busquedas que siempre devuelven verdadero.
- Busquedas que no recorren toda la lista.

### `test_list_lifecycle_and_clear_through_dispatcher`

Objetivo:

Probar la lista como la usa el sistema real, es decir, mediante comandos enviados al `Dispatcher`.

Pasos:

1. Crea una lista con ID `"list-life"`.
2. Agrega `"A"` usando `append`.
3. Agrega `"B"` usando `insert`.
4. Revisa que el tamano sea `2`.
5. Revisa que la lista contenga `"B"`.
6. Limpia la lista con `clear`.
7. Revisa que el tamano sea `0`.
8. Destruye la lista.
9. Intenta hacer `get` sobre la lista destruida.

Resultado esperado:

- Crear, insertar, consultar, limpiar y destruir deben responder `OK` cuando corresponde.
- Luego de destruir, cualquier operacion sobre esa instancia debe devolver `INSTANCE_NOT_FOUND`.

Por que importa:

- No solo prueba la clase `DoublyLinkedList`; prueba la integracion con el dispatcher.
- Tambien valida el ciclo de vida: crear, usar, limpiar y destruir.

Que regresion detectaria:

- Que `insert` deje de funcionar como alias de `append`.
- Que `clear` no vacie la lista.
- Que `destroy` no elimine la instancia.
- Que el sistema use codigos de error antiguos en vez de `INSTANCE_NOT_FOUND`.

## Archivo `tests/regression/test_regression_stack.py`

Este archivo prueba la pila `DynamicStack`.

Una pila funciona con la regla LIFO: "last in, first out", o sea, el ultimo elemento que entra debe ser el primero que sale.

### `test_stack_push_first_value`

Objetivo:

Verificar que se puede apilar el primer valor.

Pasos:

1. Crea una pila vacia.
2. Hace `push("A")`.
3. Mira el tope con `peek()`.
4. Comprueba que la pila ya no esta vacia.

Resultado esperado:

- `peek()` debe devolver `"A"`.
- `is_empty()` debe ser `False`.

Por que importa:

- Apilar el primer valor cambia la pila de vacia a no vacia.
- Es el caso base de funcionamiento.

Que regresion detectaria:

- Que `push` no guarde el valor.
- Que `peek` no lea el tope.
- Que `is_empty` no refleje el estado real.

### `test_stack_lifo_with_multiple_values`

Objetivo:

Verificar la regla LIFO.

Pasos:

1. Crea una pila.
2. Apila `"A"`, luego `"B"`, luego `"C"`.
3. Hace `pop()` tres veces.

Resultado esperado:

- El primer `pop()` debe devolver `"C"`.
- El segundo debe devolver `"B"`.
- El tercero debe devolver `"A"`.

Por que importa:

- Esta es la propiedad principal de una pila.
- Si se rompe, la pila deja de ser una pila.

Que regresion detectaria:

- Que `pop` devuelva el elemento incorrecto.
- Que la pila funcione como cola en vez de pila.
- Que `stack_pop` devuelva basura, como `"0"`.

### `test_stack_pop_empty_returns_official_error`

Objetivo:

Verificar que hacer `pop` en una pila vacia devuelve el error oficial.

Pasos:

1. Crea una pila vacia.
2. Ejecuta `pop()`.

Resultado esperado:

- Debe devolver `EMPTY_STRUCTURE`.

Por que importa:

- El sistema debe manejar estructuras vacias sin fallar.
- El codigo de error debe ser el contrato oficial actual.

Que regresion detectaria:

- Que `pop` lance una excepcion inesperada.
- Que devuelva `None`.
- Que use un codigo legacy en vez de `EMPTY_STRUCTURE`.

### `test_stack_peek_does_not_remove_value`

Objetivo:

Verificar que `peek` permite mirar el tope sin sacarlo.

Pasos:

1. Crea una pila.
2. Apila `"A"`.
3. Ejecuta `peek()`.
4. Comprueba que la pila sigue sin estar vacia.
5. Ejecuta `pop()`.

Resultado esperado:

- `peek()` debe devolver `"A"`.
- La pila debe seguir con el elemento.
- `pop()` tambien debe devolver `"A"`.

Por que importa:

- `peek` y `pop` no son lo mismo.
- `peek` es una consulta, no una mutacion.

Que regresion detectaria:

- Que `peek` elimine accidentalmente el elemento.
- Que el tope cambie sin razon.

### `test_stack_peek_empty_returns_official_error`

Objetivo:

Verificar que `peek` en una pila vacia devuelve el error correcto.

Pasos:

1. Crea una pila vacia.
2. Ejecuta `peek()`.

Resultado esperado:

- Debe devolver `EMPTY_STRUCTURE`.

Por que importa:

- Consultar una pila vacia debe ser seguro.
- Debe usar el mismo error oficial que `pop` en pila vacia.

Que regresion detectaria:

- Que `peek` falle con excepcion.
- Que devuelva un valor falso o ambiguo.

### `test_stack_empty_state_transitions`

Objetivo:

Verificar que el estado "vacia/no vacia" cambia correctamente.

Pasos:

1. Crea una pila vacia.
2. Comprueba que esta vacia.
3. Apila `"A"`.
4. Comprueba que ya no esta vacia.
5. Hace `pop()`.
6. Comprueba que vuelve a estar vacia.

Resultado esperado:

- La pila empieza vacia.
- Despues de `push`, no esta vacia.
- Despues de sacar el unico elemento, vuelve a estar vacia.

Por que importa:

- Muchas operaciones dependen de saber si la pila esta vacia.

Que regresion detectaria:

- Que `is_empty` quede desactualizado.
- Que `pop` no elimine realmente el nodo.

### `test_stack_lifecycle_through_dispatcher`

Objetivo:

Probar el ciclo de vida de una pila mediante el `Dispatcher`.

Pasos:

1. Crea una pila con ID `"stack-life"`.
2. Hace `push` del valor `"10"`.
3. Revisa el tope con `peek`.
4. Saca el valor con `pop`.
5. Vuelve a hacer `pop` para comprobar pila vacia.
6. Destruye la pila.
7. Intenta hacer `peek` sobre la pila destruida.

Resultado esperado:

- Las operaciones validas devuelven `OK` o el dato esperado.
- El segundo `pop` devuelve `EMPTY_STRUCTURE`.
- Despues de destruir, `peek` devuelve `INSTANCE_NOT_FOUND`.

Por que importa:

- Comprueba que Stack funciona dentro del flujo real del sistema.
- Protege la ruta `Dispatcher -> DynamicStack`.

Que regresion detectaria:

- Que el dispatcher llame mal a las operaciones de pila.
- Que `pop` devuelva un valor incorrecto.
- Que destruir no elimine la instancia.

## Archivo `tests/regression/test_regression_tree.py`

Este archivo prueba el arbol binario de busqueda `ArbolBinarioBusqueda`.

En un arbol binario de busqueda, los valores menores van a la izquierda y los mayores a la derecha. El recorrido inorden debe devolver los valores ordenados.

### `test_tree_insert_root`

Objetivo:

Verificar que insertar el primer valor crea la raiz del arbol.

Pasos:

1. Crea un arbol vacio.
2. Inserta `10`.
3. Comprueba que existe una raiz.
4. Comprueba que la raiz vale `10`.

Resultado esperado:

- La raiz no debe ser `None`.
- La raiz debe guardar el valor insertado.

Por que importa:

- El primer nodo es un caso especial porque no hay nada con que compararlo.

Que regresion detectaria:

- Que la insercion inicial no cree la raiz.
- Que se guarde un valor incorrecto.

### `test_tree_rejects_duplicate_values`

Objetivo:

Verificar que el arbol no acepta valores duplicados.

Pasos:

1. Crea un arbol.
2. Inserta `10`.
3. Intenta insertar `10` otra vez.

Resultado esperado:

- Debe lanzarse `ExcepcionValorDuplicado`.

Por que importa:

- El arbol implementa una regla de valores unicos.

Que regresion detectaria:

- Que se permitan duplicados.
- Que se lance una excepcion incorrecta.

### `test_tree_multiple_levels_inorder_sorted`

Objetivo:

Verificar que el arbol ubica correctamente valores en varios niveles.

Pasos:

1. Crea un arbol.
2. Inserta `[10, 5, 15, 3, 7, 12, 18]`.
3. Ejecuta `inorden()`.
4. Compara el resultado con la lista ordenada.

Resultado esperado:

- El recorrido debe ser `[3, 5, 7, 10, 12, 15, 18]`.

Por que importa:

- El recorrido inorden es una forma directa de comprobar que el arbol mantiene la regla de busqueda.

Que regresion detectaria:

- Inserciones mal ubicadas.
- Recorrido inorden mal implementado.
- Enlaces incorrectos entre nodos.

### `test_tree_search_existing_and_missing_values`

Objetivo:

Verificar busquedas exitosas y busquedas fallidas.

Pasos:

1. Crea un arbol.
2. Inserta `20`, `10` y `30`.
3. Busca `20`.
4. Busca `15`.

Resultado esperado:

- Buscar `20` debe devolver `True`.
- Buscar `15` debe devolver `False`.

Por que importa:

- Una busqueda debe distinguir claramente entre valores presentes y ausentes.

Que regresion detectaria:

- Que `buscar` siempre devuelva verdadero.
- Que `buscar` no recorra correctamente el arbol.

### `test_tree_delete_node_with_two_children`

Objetivo:

Verificar el caso mas complejo de eliminacion: borrar un nodo que tiene dos hijos.

Pasos:

1. Crea un arbol.
2. Inserta `[10, 5, 15, 12, 18, 13]`.
3. Elimina `15`.
4. Comprueba que `15` ya no existe.
5. Comprueba el recorrido inorden final.

Resultado esperado:

- `buscar(15)` debe ser `False`.
- El inorden debe quedar `[5, 10, 12, 13, 18]`.

Por que importa:

- Eliminar un nodo con dos hijos requiere reorganizar el arbol.
- Es mas riesgoso que eliminar una hoja.

Que regresion detectaria:

- Que el nodo no se elimine.
- Que se pierdan nodos hijos.
- Que el arbol deje de estar ordenado.

### `test_tree_height_for_balanced_shape`

Objetivo:

Verificar que el arbol calcula correctamente su altura.

Pasos:

1. Crea un arbol.
2. Inserta `[10, 5, 15, 3, 7, 12, 18]`.
3. Ejecuta `altura()`.

Resultado esperado:

- La altura debe ser `3`.

Por que importa:

- La altura mide cuantos niveles tiene el arbol.
- Es una propiedad estructural importante.

Que regresion detectaria:

- Calculo incorrecto de profundidad.
- Recursion de altura mal implementada.

### `test_tree_lifecycle_through_dispatcher`

Objetivo:

Probar operaciones de arbol usando el `Dispatcher`.

Pasos:

1. Crea un arbol con ID `"tree-life"`.
2. Inserta `"50"`, `"30"`, `"70"`, `"20"` y `"40"`.
3. Busca `"40"`.
4. Busca `"99"`.
5. Pide el recorrido inorden.
6. Pide la altura.
7. Elimina `"30"`.
8. Comprueba que `"30"` ya no existe.
9. Destruye el arbol.

Resultado esperado:

- Las inserciones deben devolver `OK`.
- Buscar `"40"` debe devolver `"True"`.
- Buscar `"99"` debe devolver `"False"`.
- El inorden debe ser `"20,30,40,50,70"`.
- La altura debe ser `"3"`.
- Despues de eliminar `"30"`, buscarlo debe devolver `"False"`.
- Destruir debe devolver `OK`.

Por que importa:

- Prueba el arbol dentro del flujo real del sistema.
- Tambien comprueba conversion de datos de texto a numeros dentro del dispatcher.

Que regresion detectaria:

- Que el dispatcher no enrute bien operaciones de arbol.
- Que `insert`, `search`, `delete`, `inorder` o `height` fallen.
- Que los datos numericos lleguen como texto y no se procesen correctamente.

## Archivo `tests/regression/test_regression_serializer.py`

Este archivo prueba el `Serializer`, que convierte mensajes de texto en diccionarios internos y convierte respuestas internas en texto para enviar por protocolo.

El formato de solicitud es:

```text
Objeto|Operacion|ID|Dato\n
```

El formato de respuesta oficial es:

```text
OK|dato\n
ERROR|codigo\n
```

### `test_serializer_deserializes_valid_request`

Objetivo:

Verificar que un mensaje valido se interpreta correctamente.

Pasos:

1. Recibe el texto `"List|Append|Req123|HelloWorld\n"`.
2. Lo pasa a `Serializer.deserialize`.
3. Compara el diccionario resultante.

Resultado esperado:

Debe devolver:

```python
{
    "object": "List",
    "operation": "Append",
    "id": "Req123",
    "data": "HelloWorld",
}
```

Por que importa:

- El serializer es la puerta de entrada del protocolo.
- Si interpreta mal el mensaje, todo lo demas puede fallar.

Que regresion detectaria:

- Separador incorrecto.
- Campos mal asignados.
- Perdida del dato.

### `test_serializer_rejects_missing_newline`

Objetivo:

Verificar que un mensaje sin salto de linea final se rechaza.

Pasos:

1. Intenta deserializar `"List|Append|Req123|HelloWorld"`.
2. No incluye `\n` al final.

Resultado esperado:

- Debe devolver `INVALID_MESSAGE`.

Por que importa:

- El salto de linea marca el fin de un mensaje en el protocolo.

Que regresion detectaria:

- Que se acepten mensajes incompletos.
- Que el protocolo pierda su delimitador.

### `test_serializer_rejects_incomplete_or_extra_fields`

Objetivo:

Verificar que el serializer rechaza mensajes con cantidad incorrecta de campos.

Pasos:

1. Prueba un mensaje con campos incompletos: `"List|Append|Req123\n"`.
2. Prueba un mensaje con campos extra: `"List|Append|Req123|Data|Extra\n"`.

Resultado esperado:

- Ambos deben devolver `INVALID_MESSAGE`.

Por que importa:

- El protocolo espera exactamente cuatro campos.

Que regresion detectaria:

- Que se acepten mensajes ambiguos.
- Que campos extra sean ignorados sin control.

### `test_serializer_rejects_empty_required_fields`

Objetivo:

Verificar que campos obligatorios vacios se rechazan.

Pasos:

1. Prueba mensaje sin objeto.
2. Prueba mensaje sin operacion.
3. Prueba mensaje sin ID.

Resultado esperado:

- Todos deben devolver `INVALID_MESSAGE`.

Por que importa:

- Sin objeto, operacion o ID no se puede saber que ejecutar.

Que regresion detectaria:

- Que el sistema acepte comandos incompletos.
- Que falle mas adelante en el dispatcher por falta de datos.

### `test_serializer_accepts_empty_data_field`

Objetivo:

Verificar que el campo `data` puede estar vacio cuando la operacion no necesita dato.

Pasos:

1. Deserializa `"Stack|Pop|Req1|\n"`.
2. Comprueba que no sea `INVALID_MESSAGE`.
3. Comprueba que `data` sea `""`.

Resultado esperado:

- El mensaje debe ser valido.
- El campo de datos debe quedar vacio.

Por que importa:

- Operaciones como `pop`, `peek`, `create`, `destroy` o `size` pueden no necesitar dato.

Que regresion detectaria:

- Que el serializer rechace operaciones validas sin data.

### `test_serializer_serializes_official_ok_and_error_responses`

Objetivo:

Verificar que las respuestas internas se transforman al formato oficial.

Pasos:

1. Serializa una respuesta `OK` de `create`.
2. Serializa una respuesta `OK` de `append`.
3. Serializa un error `EMPTY_STRUCTURE`.

Resultado esperado:

- Crear debe devolver `"OK|abc\n"` porque el dato importante es el ID creado.
- Append exitoso debe devolver `"OK|\n"` porque no necesita dato.
- Error de pila vacia debe devolver `"ERROR|EMPTY_STRUCTURE\n"`.

Por que importa:

- El formato oficial de salida debe ser consistente.

Que regresion detectaria:

- Que se vuelva al formato antiguo `obj|op|id|data`.
- Que errores salgan como `OK`.
- Que se pierda el ID al crear.

### `test_serializer_dispatcher_response_cycle`

Objetivo:

Probar un ciclo completo sin usar TCP real.

Pasos:

1. Crea un `ServidorObjetos`.
2. Crea un `Despachador`.
3. Deserializa el mensaje `"list|create|cycle-list|\n"`.
4. El dispatcher procesa el comando.
5. El serializer convierte la respuesta a texto.

Resultado esperado:

- La respuesta final debe ser `"OK|cycle-list\n"`.

Por que importa:

- Prueba la integracion entre serializer y dispatcher.
- No usa `deserialize(serialize(x))`, porque las solicitudes y las respuestas tienen formatos distintos.

Que regresion detectaria:

- Que el serializer o dispatcher no encajen entre si.
- Que crear una lista no retorne el ID esperado.

## Archivo `tests/regression/test_regression_dispatcher.py`

Este archivo prueba el `Dispatcher`, que es el componente que recibe un comando ya interpretado y decide que operacion ejecutar.

### `test_dispatcher_rejects_invalid_object_on_create`

Objetivo:

Verificar que el dispatcher rechaza tipos de objeto no soportados.

Pasos:

1. Intenta crear un objeto tipo `"queue"`.

Resultado esperado:

- Debe devolver `INVALID_OBJECT`.

Por que importa:

- El sistema solo soporta `list`, `stack` y `tree`.

Que regresion detectaria:

- Que se acepten tipos inexistentes.
- Que se use un codigo legacy en vez del codigo oficial.

### `test_dispatcher_rejects_invalid_operation`

Objetivo:

Verificar que una operacion no existente se rechaza.

Pasos:

1. Crea una lista.
2. Intenta ejecutar `"reverse"`, que no es una operacion soportada.

Resultado esperado:

- Crear debe devolver `OK`.
- La operacion invalida debe devolver `INVALID_OPERATION`.

Por que importa:

- El dispatcher debe proteger las estructuras de operaciones desconocidas.

Que regresion detectaria:

- Que operaciones no implementadas pasen como validas.
- Que se devuelva un error antiguo o incorrecto.

### `test_dispatcher_rejects_missing_instance`

Objetivo:

Verificar que no se puede operar sobre un ID que no existe.

Pasos:

1. Intenta hacer `pop` a una pila con ID `"ghost"`.

Resultado esperado:

- Debe devolver `INSTANCE_NOT_FOUND`.

Por que importa:

- El servidor puede tener muchas instancias, y el ID identifica cual usar.
- Si el ID no existe, el sistema debe responder claramente.

Que regresion detectaria:

- Que se cree una instancia accidentalmente.
- Que se devuelva un codigo legacy como `ERROR_NO_EXISTE`.

### `test_dispatcher_rejects_invalid_data`

Objetivo:

Verificar que datos invalidos se rechazan.

Pasos:

1. Crea una lista.
2. Intenta hacer `get` usando `"not-an-index"` como indice.

Resultado esperado:

- Crear debe devolver `OK`.
- El `get` invalido debe devolver `INVALID_OPERATION`.

Por que importa:

- `get` necesita un indice numerico.
- Un texto no convertible a numero debe producir error controlado.

Que regresion detectaria:

- Que el sistema lance una excepcion sin capturar.
- Que trate un dato invalido como valido.

### `test_dispatcher_routes_list_operations`

Objetivo:

Verificar que el dispatcher enruta correctamente operaciones de lista.

Pasos:

1. Crea una lista.
2. Agrega `"A"` con `append`.
3. Agrega `"B"` con `insert`.
4. Lee la posicion `0`.
5. Busca `"B"` con `contains`.
6. Remueve la posicion `0`.
7. Consulta el tamano.

Resultado esperado:

- Crear e insertar deben devolver `OK`.
- `get(0)` debe devolver `"A"`.
- `contains("B")` debe devolver `"True"`.
- `remove(0)` debe devolver `OK`.
- El tamano final debe ser `"1"`.

Por que importa:

- Comprueba varias operaciones de lista usando la ruta real del dispatcher.

Que regresion detectaria:

- Que `insert` deje de comportarse como append.
- Que el dispatcher llame al metodo equivocado.
- Que el tamano final sea incorrecto.

### `test_dispatcher_routes_stack_operations`

Objetivo:

Verificar que el dispatcher enruta correctamente operaciones de pila.

Pasos:

1. Crea una pila.
2. Apila `"A"`.
3. Consulta el tope con `peek`.
4. Saca el valor con `pop`.
5. Consulta si esta vacia.

Resultado esperado:

- `peek` debe devolver `"A"`.
- `pop` debe devolver `"A"`.
- `isempty` debe devolver `"True"`.

Por que importa:

- Protege la ruta `Dispatcher -> DynamicStack`.
- Es una de las pruebas que detecta si `stack_pop` devuelve basura.

Que regresion detectaria:

- Que el dispatcher use otro metodo.
- Que `pop` devuelva un valor incorrecto.
- Que la pila no quede vacia despues de sacar su unico elemento.

### `test_dispatcher_routes_tree_operations`

Objetivo:

Verificar que el dispatcher enruta correctamente operaciones de arbol.

Pasos:

1. Crea un arbol.
2. Inserta `"5"`, `"3"` y `"8"`.
3. Busca `"3"`.
4. Pide el recorrido inorden.
5. Pide la altura.
6. Elimina `"3"`.
7. Vuelve a buscar `"3"`.

Resultado esperado:

- La busqueda inicial de `"3"` debe ser `"True"`.
- El inorden debe ser `"3,5,8"`.
- La altura debe ser `"2"`.
- Despues de eliminar, buscar `"3"` debe ser `"False"`.

Por que importa:

- Comprueba varias operaciones del arbol desde el dispatcher.
- Tambien valida que los datos de texto se conviertan adecuadamente a numeros.

Que regresion detectaria:

- Que el dispatcher no convierta los datos.
- Que delete no elimine.
- Que inorder o height fallen.

## Archivo `tests/regression/test_regression_concurrency.py`

Este archivo prueba concurrencia sin usar servidor TCP. Es decir, varios hilos ejecutan operaciones al mismo tiempo sobre el servidor de objetos y el dispatcher.

La funcion `run_threads_concurrently` hace que los hilos empiecen juntos y controla errores.

### `test_concurrent_creation_with_distinct_ids`

Objetivo:

Verificar que varios hilos pueden crear objetos con IDs distintos al mismo tiempo.

Pasos:

1. Crea un servidor y un dispatcher.
2. Prepara 12 trabajadores.
3. Cada trabajador crea una lista con ID distinto: `list-0`, `list-1`, etc.
4. Ejecuta todos los trabajadores concurrentemente.
5. Revisa las respuestas.
6. Revisa el tamano del registro interno.

Resultado esperado:

- Todas las respuestas deben ser `OK`.
- El servidor debe tener 12 objetos registrados.

Por que importa:

- Crear objetos en paralelo es una operacion comun en un servidor multiusuario.

Que regresion detectaria:

- Perdida de creaciones por condiciones de carrera.
- Registro global no protegido correctamente.

### `test_concurrent_creation_competing_for_same_id`

Objetivo:

Verificar que si muchos hilos intentan crear el mismo ID, solo uno gana.

Pasos:

1. Crea un servidor y dispatcher.
2. Prepara 12 trabajadores.
3. Todos intentan crear una pila con ID `"same-id"`.
4. Ejecuta todos al mismo tiempo.

Resultado esperado:

- Exactamente una respuesta debe ser `OK`.
- Las otras 11 deben ser `SERVER_ERROR`, porque el ID ya existe.
- El registro debe contener solo un objeto.

Por que importa:

- Evita sobrescribir objetos existentes.
- Protege la unicidad de IDs.

Que regresion detectaria:

- Que dos hilos creen el mismo ID simultaneamente.
- Que se pierda el bloqueo del registro.

### `test_concurrent_operations_on_same_list_preserve_size`

Objetivo:

Verificar que muchas escrituras concurrentes sobre la misma lista no pierden datos.

Pasos:

1. Crea una lista llamada `"shared-list"`.
2. Prepara 8 trabajadores.
3. Cada trabajador agrega 25 elementos.
4. Ejecuta los trabajadores al mismo tiempo.
5. Consulta el tamano final.

Resultado esperado:

- El tamano debe ser `200`, porque `8 * 25 = 200`.

Por que importa:

- Si la lista no maneja bien concurrencia, algunas inserciones podrian perderse.

Que regresion detectaria:

- Corrupcion de enlaces internos.
- Perdida de inserciones.
- Falta de bloqueo en operaciones compartidas.

### `test_concurrent_operations_on_same_stack_preserve_count`

Objetivo:

Verificar que muchas operaciones `push` concurrentes sobre una misma pila conservan la cantidad correcta de elementos.

Pasos:

1. Crea una pila llamada `"shared-stack"`.
2. Prepara 10 trabajadores.
3. Cada trabajador hace 20 `push`.
4. Ejecuta todos al mismo tiempo.
5. Luego hace `pop` hasta que la pila quede vacia.
6. Cuenta cuantos elementos salieron.

Resultado esperado:

- Deben salir 200 elementos, porque `10 * 20 = 200`.

Por que importa:

- La pila debe soportar operaciones concurrentes sin perder nodos.

Que regresion detectaria:

- Perdida de pushes.
- Corrupcion del tope de la pila.
- Pop que no avanza correctamente.

### `test_concurrent_operations_on_same_tree_preserve_inorder`

Objetivo:

Verificar que inserciones concurrentes sobre un mismo arbol mantienen el orden correcto.

Pasos:

1. Crea un arbol llamado `"shared-tree"`.
2. Prepara trabajadores con rangos distintos:
   - uno inserta 0 a 9;
   - otro 10 a 19;
   - y asi hasta 99.
3. Ejecuta los trabajadores al mismo tiempo.
4. Pide el recorrido inorden.

Resultado esperado:

- El inorden debe contener los numeros de `0` a `99` en orden.

Por que importa:

- El arbol debe mantener la propiedad de busqueda incluso bajo inserciones concurrentes.

Que regresion detectaria:

- Nodos perdidos.
- Arbol desordenado.
- Falta de bloqueo al modificar la estructura.

### `test_concurrent_operations_on_separate_instances_are_isolated`

Objetivo:

Verificar que operaciones concurrentes en objetos distintos no se mezclan.

Pasos:

1. Crea 10 listas: `isolated-0` a `isolated-9`.
2. Cada trabajador trabaja solo sobre una lista.
3. Cada trabajador inserta 15 elementos.
4. Al final, se revisa cada lista.

Resultado esperado:

- Cada lista debe tener tamano `15`.

Por que importa:

- El servidor maneja muchas instancias.
- Operar sobre una instancia no debe alterar otra.

Que regresion detectaria:

- Estado compartido incorrectamente entre objetos.
- Locks aplicados al objeto equivocado.
- Mezcla de IDs.

## Archivo `tests/regression/test_regression_transport_adapters.py`

Este archivo prueba partes del cliente y servidor que normalmente estarian relacionadas con TCP, pero sin abrir conexiones reales de red. Para eso usa objetos falsos o stubs.

Esto es importante porque las pruebas de red real pueden ser mas inestables por puertos ocupados, timeouts o diferencias del sistema operativo.

### `test_bus_server_processes_valid_command_without_tcp`

Objetivo:

Verificar que `BusServer` procesa comandos validos sin usar sockets reales.

Pasos:

1. Crea un `BusServer`.
2. Procesa directamente `"LIST|CREATE|direct-list|"`.
3. Procesa `"LIST|APPEND|direct-list|A"`.
4. Procesa `"LIST|GET|direct-list|0"`.

Resultado esperado:

- Crear debe responder `"OK|direct-list\n"`.
- Append debe responder `"OK|\n"`.
- Get debe responder `"OK|A\n"`.

Por que importa:

- Prueba el nucleo de procesamiento del servidor sin depender de TCP.

Que regresion detectaria:

- Que el servidor no integre serializer y dispatcher correctamente.
- Que el formato de respuesta cambie.

### `test_bus_server_rejects_malformed_command_without_tcp`

Objetivo:

Verificar que el servidor rechaza mensajes mal formados.

Pasos:

1. Crea un `BusServer`.
2. Procesa `"LISTCREATE0"`, que no tiene separadores `|`.

Resultado esperado:

- Debe responder `"ERROR|INVALID_MESSAGE\n"`.

Por que importa:

- El servidor debe protegerse contra mensajes invalidos.

Que regresion detectaria:

- Que mensajes corruptos se acepten.
- Que el servidor falle en vez de devolver error controlado.

### `test_bus_client_parses_official_ok_and_error_responses`

Objetivo:

Verificar que el cliente entiende respuestas `OK` y `ERROR`.

Pasos:

1. Crea un `BusClient`.
2. Prueba una respuesta `"OK|value"`.
3. Prueba una respuesta `"ERROR|EMPTY_STRUCTURE"`.
4. Prueba una respuesta legacy de cuatro campos.
5. Prueba una respuesta invalida `"bad"`.
6. Prueba respuesta `None`.

Resultado esperado:

- `OK|value` debe considerarse exito y su dato debe ser `"value"`.
- `ERROR|EMPTY_STRUCTURE` no debe considerarse exito y no debe entregar dato.
- El formato legacy debe poder interpretarse por compatibilidad.
- Respuestas invalidas o `None` deben manejarse sin excepciones.

Por que importa:

- El cliente es quien transforma respuestas del servidor en valores utilizables.

Que regresion detectaria:

- Que el cliente trate errores como exitos.
- Que no pueda leer el formato oficial.
- Que se rompa compatibilidad con formato antiguo.

### `test_bus_client_high_level_methods_with_stubbed_transport`

Objetivo:

Verificar los metodos de alto nivel del cliente sin usar red real.

Pasos:

1. Crea un `BusClient`.
2. Define respuestas falsas para cada comando.
3. Reemplaza `_make_command` por una funcion falsa.
4. Ejecuta operaciones de List, Stack y Tree:
   - crear;
   - insertar;
   - leer;
   - buscar;
   - eliminar;
   - destruir.

Resultado esperado:

- Cada metodo de alto nivel debe traducir correctamente la respuesta.
- Por ejemplo:
  - `list_get` debe devolver `7` como numero;
  - `stack_pop` debe devolver `5.0`;
  - `tree_height` debe devolver `1`;
  - operaciones exitosas deben devolver `True`.

Por que importa:

- Prueba la logica del cliente sin depender de sockets.
- Comprueba conversiones de texto a tipos Python.

Que regresion detectaria:

- Que `list_size` no convierta a entero.
- Que `stack_pop` no convierta a numero.
- Que operaciones exitosas devuelvan falso.
- Que se envie un nombre de operacion incorrecto al transporte.

### `test_serializer_aliases_legacy_error_to_official_wire_code`

Objetivo:

Verificar que errores legacy se convierten al codigo oficial del protocolo.

Pasos:

1. Crea una respuesta interna con `ERROR_EMPTY_STRUCTURE`.
2. La serializa.

Resultado esperado:

- Debe devolver `"ERROR|EMPTY_STRUCTURE\n"`.

Por que importa:

- El proyecto conserva compatibilidad con algunos nombres antiguos, pero hacia afuera debe usar codigos oficiales actuales.

Que regresion detectaria:

- Que vuelva a aparecer `ERROR_EMPTY_STRUCTURE` en la respuesta externa.
- Que se rompa la tabla de alias.

### Clases `FakeClientSocket` y `ConnectableSocket`

Estas clases no son pruebas por si solas. Son objetos falsos que simulan un socket.

`FakeClientSocket` puede:

- guardar datos enviados;
- devolver datos simulados al recibir;
- lanzar excepciones simuladas;
- registrar si fue cerrado.

`ConnectableSocket` agrega un metodo `connect`, para simular conexion exitosa.

Por que importan:

- Permiten probar cliente y servidor sin abrir una conexion TCP real.
- Hacen las pruebas mas rapidas y deterministicas.

### `test_bus_client_connect_send_receive_and_close`

Objetivo:

Verificar que el cliente puede conectarse, enviar un comando, recibir respuesta y cerrar.

Pasos:

1. Crea un socket falso que devuelve `b"OK|done\n"`.
2. Usa `patch` para que `socket.socket` entregue ese socket falso.
3. Crea un cliente.
4. Ejecuta `connect`.
5. Envia un comando `LIST CREATE`.
6. Desconecta.
7. Revisa que el socket recibio el texto correcto.
8. Revisa que el socket fue cerrado.

Resultado esperado:

- `connect()` debe devolver `True`.
- La respuesta debe ser `"OK|done"`.
- El comando enviado debe ser `b"LIST|CREATE|1|\n"`.
- El cliente debe quedar con `running` en `False`.

Por que importa:

- Prueba el flujo normal de red del cliente sin usar red real.

Que regresion detectaria:

- Que el cliente forme mal el mensaje.
- Que no lea hasta el salto de linea.
- Que no cierre la conexion.

### `test_bus_client_connect_failure_and_send_without_socket`

Objetivo:

Verificar que el cliente maneja fallos de conexion y envio sin conexion.

Pasos:

1. Define un socket falso que falla al conectar.
2. Comprueba que `connect()` devuelve `False`.
3. Crea otro cliente sin socket.
4. Intenta enviar un comando.

Resultado esperado:

- La conexion fallida debe devolver `False`.
- Enviar sin conexion debe devolver `None`.

Por que importa:

- El cliente debe fallar de forma controlada si el servidor no esta disponible.

Que regresion detectaria:

- Excepciones no controladas en conexion.
- Intentos de enviar usando socket inexistente.

### `test_bus_client_send_command_timeout_and_generic_error`

Objetivo:

Verificar que el cliente responde correctamente a errores al enviar comandos.

Pasos:

1. Usa un socket falso que lanza `socket.timeout`.
2. Comprueba que el cliente devuelve `"ERROR|SERVER_TIMEOUT\n"`.
3. Usa otro socket falso que lanza `OSError`.
4. Comprueba que el cliente devuelve `"ERROR|SERVER_ERROR\n"`.

Resultado esperado:

- Timeout debe producir `SERVER_TIMEOUT`.
- Error generico debe producir `SERVER_ERROR`.

Por que importa:

- La red puede fallar.
- El cliente debe convertir fallas tecnicas en errores del protocolo.

Que regresion detectaria:

- Que un timeout se confunda con otro error.
- Que una excepcion no controlada corte el cliente.

### `test_bus_server_handle_client_success_timeout_and_error_paths`

Objetivo:

Probar el metodo que atiende a un cliente en el servidor.

Pasos:

1. Crea un servidor.
2. Simula un cliente que envia `"LIST|CREATE|socket-list|\n"` y luego cierra.
3. Comprueba que el servidor responde `"OK|socket-list\n"`.
4. Simula un cliente que produce timeout.
5. Comprueba que responde `"ERROR|SERVER_TIMEOUT\n"`.
6. Simula un cliente que lanza un error inesperado.
7. Comprueba que responde `"ERROR|SERVER_ERROR\n"`.

Resultado esperado:

- Flujo normal, timeout y error generico deben manejarse de forma controlada.

Por que importa:

- El servidor real atiende clientes en sockets.
- Aunque aqui no se usa red real, se prueba la logica de atencion.

Que regresion detectaria:

- Que el servidor no envie respuesta.
- Que no cierre el socket.
- Que un error de cliente haga caer el servidor.

### `test_bus_server_stop_closes_socket`

Objetivo:

Verificar que detener el servidor cierra su socket.

Pasos:

1. Crea un servidor.
2. Le asigna un socket falso.
3. Marca `running` como `True`.
4. Ejecuta `stop()`.

Resultado esperado:

- `running` debe quedar en `False`.
- El socket falso debe quedar cerrado.

Por que importa:

- Un servidor que no cierra sockets puede dejar puertos ocupados.

Que regresion detectaria:

- Que `stop()` no cierre recursos.
- Que el servidor siga marcado como activo.

### `test_object_server_limits_invalid_type_and_process_cmd`

Objetivo:

Probar limites del `ServidorObjetos` y comandos manuales antiguos de `process_cmd`.

Pasos:

1. Crea un servidor con capacidad maxima `1`.
2. Crea una lista con ID `"one"`.
3. Intenta crear otro objeto y espera `MemoryError`.
4. Intenta crear un tipo invalido `"queue"` y espera `ValueError`.
5. Crea otro servidor para probar `process_cmd`.
6. Ejecuta comandos:
   - `REG list cli`;
   - `GET cli`;
   - `DEL cli`;
   - `GET missing`;
   - una linea vacia.
7. Captura la salida por consola.
8. Comprueba que aparezcan mensajes de exito.

Resultado esperado:

- El limite de capacidad debe respetarse.
- Tipos invalidos deben rechazarse.
- Los comandos manuales deben imprimir mensajes esperados.

Por que importa:

- Cubre caminos antiguos o manuales que no pasan por el dispatcher moderno.
- Tambien protege restricciones de capacidad.

Que regresion detectaria:

- Que `max_objects` no se respete.
- Que tipos invalidos se acepten.
- Que `process_cmd` deje de reconocer comandos basicos.

## Archivo `tests/regression/__init__.py`

Este archivo solo marca la carpeta como paquete Python.

No contiene pruebas.

Por que existe:

- Ayuda a que Python y pytest puedan importar modulos dentro de `tests/regression`.

## Resumen general por cantidad de pruebas

| Archivo | Cantidad aproximada de pruebas | Area protegida |
| --- | ---: | --- |
| `test_regression_list.py` | 7 | Lista y ciclo de vida por dispatcher |
| `test_regression_stack.py` | 7 | Pila, LIFO, errores y ciclo de vida |
| `test_regression_tree.py` | 7 | Arbol BST, busqueda, delete, altura y dispatcher |
| `test_regression_serializer.py` | 7 | Protocolo de entrada/salida |
| `test_regression_dispatcher.py` | 7 | Enrutamiento y errores oficiales |
| `test_regression_concurrency.py` | 6 | Operaciones con multiples hilos |
| `test_regression_transport_adapters.py` | 11 | Cliente/servidor sin red real, errores y compatibilidad |

Total: 52 pruebas de regresion.

## Como leer los resultados

Al ejecutar:

```bash
python -m pytest tests/regression -q
```

Un resultado correcto se ve asi:

```text
52 passed
```

Eso significa que:

- Las estructuras principales siguen funcionando.
- El protocolo sigue usando el formato esperado.
- El dispatcher sigue entregando codigos oficiales actuales.
- Las operaciones concurrentes basicas no corrompen el estado.
- Cliente y servidor tienen sus caminos basicos protegidos sin depender de TCP real.

Si una prueba falla, el nombre de la prueba normalmente indica que parte del sistema se rompio. Por ejemplo:

- `test_stack_lifo_with_multiple_values`: probablemente se rompio la logica LIFO de la pila.
- `test_serializer_rejects_missing_newline`: probablemente el serializer esta aceptando mensajes incompletos.
- `test_dispatcher_rejects_missing_instance`: probablemente cambio el manejo de IDs inexistentes.
- `test_concurrent_creation_competing_for_same_id`: probablemente hay un problema de sincronizacion en la creacion de objetos.

## Conclusion

La suite de regresion esta disenada para ser rapida, deterministica y facil de entender. No intenta probar absolutamente todo el sistema con red real o benchmarks, sino proteger los comportamientos mas criticos que deben seguir funcionando despues de cualquier cambio.

Cada prueba tiene un rol concreto: algunas prueban estructuras directamente, otras prueban integracion mediante el dispatcher, otras verifican protocolo, y otras validan concurrencia o adaptadores cliente/servidor sin depender de una red real.
