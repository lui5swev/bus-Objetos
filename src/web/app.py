"""
HTTP frontend/API adapter for the Bus de Objetos TCP server.

The web process keeps the existing TCP BusServer as the source of truth and
translates browser-friendly JSON requests into BusClient calls.
"""

import argparse
import json
import mimetypes
import secrets
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Tuple

from src.client.bus_client import BusClient
from src.server.bus_server import BusServer


STATIC_DIR = Path(__file__).resolve().parent / "static"
SESSION_HEADER = "X-Bus-Session"
OperationHandler = Callable[[BusClient, Dict[str, Any]], Tuple[bool, Any]]


class WebBusSession:
    def __init__(self, session_id: str, client: BusClient) -> None:
        self.session_id = session_id
        self.client = client
        self.lock = threading.Lock()
        self.last_seen = time.monotonic()

    def touch(self) -> None:
        self.last_seen = time.monotonic()

    def close(self) -> None:
        self.client.close()


SESSIONS: Dict[str, WebBusSession] = {}
SESSIONS_LOCK = threading.Lock()


def _as_int(payload: Dict[str, Any], key: str) -> int:
    if key not in payload:
        raise ValueError(f"Falta el campo '{key}'")
    return int(payload[key])


def _as_text(payload: Dict[str, Any], key: str) -> str:
    value = payload.get(key)
    if value is None or str(value).strip() == "":
        raise ValueError(f"Falta el campo '{key}'")
    return str(value)


def _ok(value: Any = None) -> Tuple[bool, Any]:
    return True, value


def _bool_result(value: bool) -> Tuple[bool, Any]:
    return value, value


def _optional_result(value: Any) -> Tuple[bool, Any]:
    return value is not None, value


def _list_create(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _optional_result(client.list_create())


def _list_insert(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _bool_result(client.list_insert(_as_text(payload, "id"), _as_int(payload, "value")))


def _list_get(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _optional_result(client.list_get(_as_text(payload, "id"), _as_int(payload, "index")))


def _list_remove(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _bool_result(client.list_remove(_as_text(payload, "id"), _as_int(payload, "index")))


def _list_size(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _optional_result(client.list_size(_as_text(payload, "id")))


def _list_contains(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _ok(client.list_contains(_as_text(payload, "id"), _as_int(payload, "value")))


def _list_clear(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _bool_result(client.list_clear(_as_text(payload, "id")))


def _list_destroy(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _bool_result(client.list_destroy(_as_text(payload, "id")))


def _stack_create(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _optional_result(client.stack_create())


def _stack_push(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _bool_result(client.stack_push(_as_text(payload, "id"), _as_text(payload, "value")))


def _stack_pop(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _optional_result(client.stack_pop(_as_text(payload, "id")))


def _stack_peek(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _optional_result(client.stack_peek(_as_text(payload, "id")))


def _stack_is_empty(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _ok(client.stack_is_empty(_as_text(payload, "id")))


def _stack_destroy(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _bool_result(client.stack_destroy(_as_text(payload, "id")))


def _tree_create(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _optional_result(client.tree_create())


def _tree_insert(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _bool_result(client.tree_insert(_as_text(payload, "id"), _as_int(payload, "value")))


def _tree_search(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _ok(client.tree_search(_as_text(payload, "id"), _as_int(payload, "value")))


def _tree_delete(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _bool_result(client.tree_delete(_as_text(payload, "id"), _as_int(payload, "value")))


def _tree_inorder(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _optional_result(client.tree_inorder(_as_text(payload, "id")))


def _tree_height(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _optional_result(client.tree_height(_as_text(payload, "id")))


def _tree_destroy(client: BusClient, payload: Dict[str, Any]) -> Tuple[bool, Any]:
    return _bool_result(client.tree_destroy(_as_text(payload, "id")))


OPERATIONS: Dict[str, Dict[str, OperationHandler]] = {
    "list": {
        "create": _list_create,
        "insert": _list_insert,
        "append": _list_insert,
        "get": _list_get,
        "remove": _list_remove,
        "size": _list_size,
        "contains": _list_contains,
        "clear": _list_clear,
        "destroy": _list_destroy,
    },
    "stack": {
        "create": _stack_create,
        "push": _stack_push,
        "pop": _stack_pop,
        "peek": _stack_peek,
        "is_empty": _stack_is_empty,
        "destroy": _stack_destroy,
    },
    "tree": {
        "create": _tree_create,
        "insert": _tree_insert,
        "search": _tree_search,
        "delete": _tree_delete,
        "inorder": _tree_inorder,
        "height": _tree_height,
        "destroy": _tree_destroy,
    },
}


class BusWebHandler(BaseHTTPRequestHandler):
    bus_host = "127.0.0.1"
    bus_port = 8888

    def log_message(self, format: str, *args: Any) -> None:
        return

    def do_GET(self) -> None:
        if self.path == "/api/health":
            self._send_json(
                {
                    "ok": True,
                    "mode": "passive",
                    "bus": f"{self.bus_host}:{self.bus_port}",
                }
            )
            return

        if self.path == "/api/bus-health":
            healthy = can_connect_to_bus(self.bus_host, self.bus_port)
            status = HTTPStatus.OK if healthy else HTTPStatus.SERVICE_UNAVAILABLE
            self._send_json({"ok": healthy, "bus": f"{self.bus_host}:{self.bus_port}"}, status)
            return

        self._serve_static()

    def do_POST(self) -> None:
        if self.path == "/api/session/connect":
            self._handle_session_connect()
            return

        if self.path == "/api/session/disconnect":
            self._handle_session_disconnect()
            return

        if self.path == "/api/raw":
            self._handle_raw()
            return

        parts = [part for part in self.path.split("/") if part]
        if len(parts) != 3 or parts[0] != "api":
            self._send_json({"ok": False, "error": "Ruta no encontrada"}, HTTPStatus.NOT_FOUND)
            return

        object_type, operation = parts[1].lower(), parts[2].lower()
        handler = OPERATIONS.get(object_type, {}).get(operation)
        if handler is None:
            self._send_json({"ok": False, "error": "Operacion no soportada"}, HTTPStatus.NOT_FOUND)
            return

        try:
            payload = self._read_json()
            session = self._get_request_session()
            if session is None:
                return

            with session.lock:
                session.touch()
                ok, result = handler(session.client, payload)

            status = HTTPStatus.OK if ok else HTTPStatus.BAD_REQUEST
            self._send_json({"ok": ok, "result": result, "sessionId": session.session_id}, status)
        except ValueError as exc:
            self._send_json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json(
                {"ok": False, "error": f"Error interno: {exc}"},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )

    def _handle_session_connect(self) -> None:
        session = create_bus_session(self.bus_host, self.bus_port)
        if session is None:
            self._send_json(
                {"ok": False, "error": "No se pudo conectar con el BusServer"},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        self._send_json(
            {
                "ok": True,
                "sessionId": session.session_id,
                "bus": f"{self.bus_host}:{self.bus_port}",
            }
        )

    def _handle_session_disconnect(self) -> None:
        payload = self._read_json()
        session_id = self.headers.get(SESSION_HEADER) or payload.get("sessionId", "")
        closed = close_bus_session(str(session_id))
        self._send_json({"ok": True, "closed": closed})

    def _handle_raw(self) -> None:
        try:
            payload = self._read_json()
            message = _as_text(payload, "message")
            if not message.endswith("\n"):
                message += "\n"

            session = self._get_request_session()
            if session is None:
                return

            with session.lock:
                session.touch()
                if session.client.socket is None:
                    self._send_json(
                        {"ok": False, "error": "La sesion no tiene socket activo"},
                        HTTPStatus.SERVICE_UNAVAILABLE,
                    )
                    return
                session.client.socket.sendall(message.encode("utf-8"))
                response = session.client._receive_response()

            self._send_json({"ok": True, "result": response, "sessionId": session.session_id})
        except ValueError as exc:
            self._send_json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def _serve_static(self) -> None:
        request_path = self.path.split("?", 1)[0]
        if request_path in {"", "/"}:
            relative_path = "index.html"
        else:
            relative_path = request_path.lstrip("/")

        static_path = (STATIC_DIR / relative_path).resolve()
        if not static_path.is_file() or STATIC_DIR.resolve() not in static_path.parents:
            self._send_json({"ok": False, "error": "Archivo no encontrado"}, HTTPStatus.NOT_FOUND)
            return

        content_type = mimetypes.guess_type(static_path.name)[0] or "application/octet-stream"
        body = static_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        body = self.rfile.read(length).decode("utf-8")
        return json.loads(body)

    def _send_json(self, payload: Dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _get_request_session(self) -> Optional[WebBusSession]:
        session_id = self.headers.get(SESSION_HEADER, "")
        session = get_bus_session(session_id)
        if session is None:
            self._send_json(
                {
                    "ok": False,
                    "error": "Sesion no conectada. Recarga la app para crear una sesion.",
                },
                HTTPStatus.UNAUTHORIZED,
            )
        return session


def create_bus_session(host: str, port: int) -> Optional[WebBusSession]:
    client = BusClient(host=host, port=port)
    if not client.connect():
        client.close()
        return None

    session_id = secrets.token_urlsafe(24)
    session = WebBusSession(session_id=session_id, client=client)
    with SESSIONS_LOCK:
        SESSIONS[session_id] = session
    return session


def get_bus_session(session_id: str) -> Optional[WebBusSession]:
    if not session_id:
        return None

    with SESSIONS_LOCK:
        session = SESSIONS.get(session_id)
    if session is not None:
        session.touch()
    return session


def close_bus_session(session_id: str) -> bool:
    with SESSIONS_LOCK:
        session = SESSIONS.pop(session_id, None)
    if session is None:
        return False
    session.close()
    return True


def close_all_bus_sessions() -> None:
    with SESSIONS_LOCK:
        sessions = list(SESSIONS.values())
        SESSIONS.clear()
    for session in sessions:
        session.close()


def can_connect_to_bus(host: str, port: int) -> bool:
    client = BusClient(host=host, port=port)
    try:
        return client.connect()
    finally:
        client.close()


def start_embedded_bus(host: str, port: int, max_objects: int) -> BusServer:
    server = BusServer(host=host, port=port, max_objects=max_objects, client_timeout=None)
    thread = threading.Thread(target=server.start, daemon=True)
    thread.start()

    thread.join(0.05)
    for _ in range(30):
        if server.running and server.server_socket is not None:
            return server
        thread.join(0.1)

    raise RuntimeError(f"No se pudo iniciar BusServer en {host}:{port}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Frontend web para Bus de Objetos")
    parser.add_argument("--host", default="0.0.0.0", help="Host HTTP para exponer la web")
    parser.add_argument("--port", type=int, default=8000, help="Puerto HTTP para exponer la web")
    parser.add_argument("--bus-host", default="127.0.0.1", help="Host del BusServer TCP")
    parser.add_argument("--bus-port", type=int, default=8888, help="Puerto del BusServer TCP")
    parser.add_argument("--max-objects", type=int, default=100, help="Maximo de objetos del bus embebido")
    parser.add_argument("--with-bus", action="store_true", help="Inicia tambien el BusServer TCP")
    args = parser.parse_args()

    embedded_bus: Optional[BusServer] = None
    if args.with_bus:
        embedded_bus = start_embedded_bus(args.bus_host, args.bus_port, args.max_objects)

    BusWebHandler.bus_host = args.bus_host
    BusWebHandler.bus_port = args.bus_port

    httpd = ThreadingHTTPServer((args.host, args.port), BusWebHandler)
    print(f"Frontend disponible en http://{args.host}:{args.port}")
    print(f"Bus TCP configurado en {args.bus_host}:{args.bus_port}")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
        close_all_bus_sessions()
        if embedded_bus is not None:
            embedded_bus.stop()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
