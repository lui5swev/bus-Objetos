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

## Etapa 6 - UAT web y demo con tunel

Ejecutar la aplicacion web con el BusServer embebido para UAT y demo:

```bash
make run_app
```

La interfaz queda disponible en:

```bash
http://localhost:8000
```

Para permitir que un usuario externo use la app, se debe forwardear/publicar el
puerto HTTP `8000`. El servidor TCP interno del bus usa `127.0.0.1:8888` y no
necesita exponerse hacia fuera.

Ejemplos de tunel para publicar solo la interfaz HTTP:

```bash
ngrok http <PUERTO_WEB>
cloudflared tunnel --url http://localhost:<PUERTO_WEB>
```

Para la configuracion por defecto, `<PUERTO_WEB>` es `8000`.

La interfaz no realiza polling automatico contra el bus. Al cargar la UI,
el backend web crea una sesion persistente por navegador y mantiene una unica
conexion TCP hacia el BusServer para esa sesion. Las operaciones reutilizan esa
conexion y la liberan cuando el navegador cierra la pagina o llama a
`/api/session/disconnect`.

En modo web, el BusServer se ejecuta sin timeout por cliente para que la sesion
persistente no se cierre por inactividad.

Si se prefiere ejecutar los componentes por separado:

```bash
make run_bus
make run_web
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
