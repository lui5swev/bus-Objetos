# Etapa 5 - Demostracion de deteccion de regresion

## Objetivo

Documentar el ciclo rojo-verde exigido por BOP_2: introducir una regresion deliberada, observar que la suite la detecta, revertir el cambio y confirmar que vuelve a pasar.

## Regresion elegida

Cambio C recomendado: romper `DynamicStack.pop()` para que retorne un valor incorrecto. Esta opcion es deterministica y debe ser detectada por:

- `tests/regression/test_regression_stack.py::test_stack_lifo_with_multiple_values`
- `tests/regression/test_regression_stack.py::test_stack_lifecycle_through_dispatcher`
- `tests/regression/test_regression_dispatcher.py::test_dispatcher_routes_stack_operations`

## Rama sugerida

`demo/etapa5-regresion-stack-pop`

## Estado verde base

Comando local:

```bash
python -m pytest tests/regression -q
```

Evidencia local observada el 2026-06-25:

```text
52 passed in 0.18s
```

Cadena local equivalente a CI tambien ejecutada en Windows:

- `python -W error -m compileall -q src tests`: paso.
- `python -m flake8 src tests/regression tests/system/test_concurrency.py --select=E9,F63,F7,F82`: paso.
- `python -m pytest tests/regression -q`: 52 passed.
- `python -m pytest tests/system/test_concurrency.py -q`: 5 passed.
- `python -m pytest tests/regression tests/system/test_concurrency.py --cov=src --cov-report=term-missing --cov-report=xml --cov-report=html --cov-fail-under=80`: 57 passed, cobertura 80.95%.
- `python -X tracemalloc -W error::ResourceWarning -m pytest tests/regression -q`: 52 passed.

`make ci` no se pudo ejecutar localmente porque `make` no esta instalado en este entorno Windows. El workflow Ubuntu si usa `make`.

Workflow remoto verde: PENDIENTE.

Hash base: PENDIENTE.

## Cambio deliberado sugerido

Archivo: `src/objects/stack.py`

Defecto temporal:

```python
def pop(self) -> Any:
    with self.lock:
        if self.is_empty_unlocked():
            return EMPTY_STRUCTURE
        return "0"
```

Este cambio rompe LIFO porque deja de devolver el elemento real y, ademas, no actualiza el tope correctamente.

## Comando para detectar localmente

```bash
python -m pytest tests/regression/test_regression_stack.py tests/regression/test_regression_dispatcher.py -q
```

Fallo local observado al aplicar temporalmente `return "0"` en `DynamicStack.pop()`:

```text
5 failed, 9 passed in 0.18s
```

Pruebas que detectaron el defecto:

- `tests/regression/test_regression_stack.py::test_stack_lifo_with_multiple_values`
- `tests/regression/test_regression_stack.py::test_stack_peek_does_not_remove_value`
- `tests/regression/test_regression_stack.py::test_stack_empty_state_transitions`
- `tests/regression/test_regression_stack.py::test_stack_lifecycle_through_dispatcher`
- `tests/regression/test_regression_dispatcher.py::test_dispatcher_routes_stack_operations`

La primera prueba que reporto el defecto fue `test_stack_lifo_with_multiple_values`, con esta asercion:

```text
assert '0' == 'C'
```

Tras restaurar `DynamicStack.pop()`, el mismo subconjunto quedo en verde:

```text
14 passed in 0.07s
```

Luego la suite completa de regresion quedo en verde:

```text
52 passed in 0.18s
```

## Flujo remoto requerido

1. Crear rama temporal:

```bash
git switch -c demo/etapa5-regresion-stack-pop
```

2. Aplicar el defecto deliberado.
3. Ejecutar la regresion local y capturar el fallo.
4. Hacer commit y push de la rama temporal:

```bash
git add src/objects/stack.py
git commit -m "demo: introduce stack pop regression"
git push -u origin demo/etapa5-regresion-stack-pop
```

5. Capturar el workflow fallido en GitHub Actions.
6. Registrar prueba exacta, mensaje de fallo, hash y enlace al run.
7. Revertir:

```bash
git revert HEAD
git push
```

8. Capturar el workflow nuevamente en verde.

## Evidencia remota

| Evidencia | Estado |
| --- | --- |
| Hash del commit defectuoso | PENDIENTE |
| URL del workflow fallido | PENDIENTE |
| Captura del paso fallido | PENDIENTE |
| Prueba exacta que fallo | PENDIENTE |
| Hash del revert/correccion | PENDIENTE |
| URL del workflow verde posterior | PENDIENTE |
| Captura del workflow verde | PENDIENTE |

## Nota sobre regresiones de concurrencia

Eliminar un mutex tambien sirve como demostracion, pero puede producir fallos no deterministas. Para evidencia BOP_2 es mejor usar stack o serializer porque el fallo aparece siempre.

## Conclusion

La suite de regresion esta preparada para detectar una regresion deterministica en `stack_pop`. Este documento no inventa evidencia remota: los hashes, enlaces y capturas quedan marcados como `PENDIENTE` hasta que el ciclo se ejecute contra GitHub Actions.
