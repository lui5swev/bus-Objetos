"""
Cliente interactivo para pruebas manuales/UAT del Bus de Objetos.

Permite enviar operaciones de alto nivel o comandos crudos contra un servidor
TCP ya iniciado con `python -m src.server.bus_server --port 8888`.
"""

import argparse
from typing import Callable, Dict, List

from src.client.bus_client import BusClient


HELP_TEXT = """
Comandos:
  list create
  list insert <id> <valor>
  list get <id> <indice>
  list remove <id> <indice>
  list size <id>
  list contains <id> <valor>
  list clear <id>
  list destroy <id>

  stack create
  stack push <id> <valor>
  stack pop <id>
  stack peek <id>
  stack is_empty <id>
  stack destroy <id>

  tree create
  tree insert <id> <valor>
  tree search <id> <valor>
  tree delete <id> <valor>
  tree inorder <id>
  tree height <id>
  tree destroy <id>

  raw <OBJETO|OPERACION|ID|DATOS>
  help
  quit
"""


def _parse_int(value: str) -> int:
    return int(value)


def _print_result(result) -> None:
    print(f"=> {result}")


def execute_command(client: BusClient, line: str) -> bool:
    parts = line.strip().split()
    if not parts:
        return True

    if parts[0].lower() in {"quit", "exit"}:
        return False

    if parts[0].lower() == "help":
        print(HELP_TEXT)
        return True

    if parts[0].lower() == "raw":
        raw_message = line.strip()[4:]
        if not raw_message.endswith("\n"):
            raw_message += "\n"
        if client.socket is None:
            print("No hay conexion activa.")
            return True
        client.socket.sendall(raw_message.encode("utf-8"))
        _print_result(client._receive_response())
        return True

    obj = parts[0].lower()
    op = parts[1].lower() if len(parts) > 1 else ""
    args = parts[2:]

    handlers: Dict[str, Dict[str, Callable[[List[str]], object]]] = {
        "list": {
            "create": lambda a: client.list_create(),
            "insert": lambda a: client.list_insert(a[0], _parse_int(a[1])),
            "get": lambda a: client.list_get(a[0], _parse_int(a[1])),
            "remove": lambda a: client.list_remove(a[0], _parse_int(a[1])),
            "size": lambda a: client.list_size(a[0]),
            "contains": lambda a: client.list_contains(a[0], _parse_int(a[1])),
            "clear": lambda a: client.list_clear(a[0]),
            "destroy": lambda a: client.list_destroy(a[0]),
        },
        "stack": {
            "create": lambda a: client.stack_create(),
            "push": lambda a: client.stack_push(a[0], _parse_int(a[1])),
            "pop": lambda a: client.stack_pop(a[0]),
            "peek": lambda a: client.stack_peek(a[0]),
            "is_empty": lambda a: client.stack_is_empty(a[0]),
            "destroy": lambda a: client.stack_destroy(a[0]),
        },
        "tree": {
            "create": lambda a: client.tree_create(),
            "insert": lambda a: client.tree_insert(a[0], _parse_int(a[1])),
            "search": lambda a: client.tree_search(a[0], _parse_int(a[1])),
            "delete": lambda a: client.tree_delete(a[0], _parse_int(a[1])),
            "inorder": lambda a: client.tree_inorder(a[0]),
            "height": lambda a: client.tree_height(a[0]),
            "destroy": lambda a: client.tree_destroy(a[0]),
        },
    }

    try:
        handler = handlers[obj][op]
    except KeyError:
        print("Comando no reconocido. Escribe 'help' para ver opciones.")
        return True

    try:
        _print_result(handler(args))
    except (IndexError, ValueError):
        print("Argumentos invalidos. Escribe 'help' para ver el formato.")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Cliente interactivo del Bus de Objetos")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=8888)
    args = parser.parse_args()

    client = BusClient(host=args.host, port=args.port)
    if not client.connect():
        print("No se pudo conectar al servidor.")
        return 1

    print(f"Conectado a {args.host}:{args.port}. Escribe 'help' o 'quit'.")
    try:
        while True:
            if not execute_command(client, input("bus> ")):
                break
    finally:
        client.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
