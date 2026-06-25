import socket
from unittest.mock import patch

import pytest

from src.client.bus_client import BusClient
from src.protocol.serializer import Serializer
from src.server.bus_server import BusServer
from src.server.object_server import ServidorObjetos, process_cmd


def test_bus_server_processes_valid_command_without_tcp():
    server = BusServer()

    assert server._process_command("LIST|CREATE|direct-list|") == "OK|direct-list\n"
    assert server._process_command("LIST|APPEND|direct-list|A") == "OK|\n"
    assert server._process_command("LIST|GET|direct-list|0") == "OK|A\n"


def test_bus_server_rejects_malformed_command_without_tcp():
    server = BusServer()

    assert server._process_command("LISTCREATE0") == "ERROR|INVALID_MESSAGE\n"


def test_bus_client_parses_official_ok_and_error_responses():
    client = BusClient()

    assert client._response_is_ok("OK|value") is True
    assert client._response_data("OK|value") == "value"
    assert client._response_is_ok("ERROR|EMPTY_STRUCTURE") is False
    assert client._response_data("ERROR|EMPTY_STRUCTURE") is None
    assert client._parse_response("legacy|op|id|data") == {
        "status": "OK",
        "object": "legacy",
        "operation": "op",
        "id": "id",
        "data": "data",
    }
    assert client._parse_response("bad") is None
    assert client._response_is_ok(None) is False
    assert client._response_data(None) is None


def test_bus_client_high_level_methods_with_stubbed_transport():
    client = BusClient()
    responses = {
        ("LIST", "CREATE", ""): "OK|list-1",
        ("LIST", "APPEND", "7"): "OK|",
        ("LIST", "GET", "0"): "OK|7",
        ("LIST", "SIZE", ""): "OK|1",
        ("LIST", "CONTAINS", "7"): "OK|True",
        ("LIST", "CLEAR", ""): "OK|",
        ("LIST", "DESTROY", ""): "OK|",
        ("STACK", "CREATE", ""): "OK|stack-1",
        ("STACK", "PUSH", "5"): "OK|",
        ("STACK", "PEEK", ""): "OK|5",
        ("STACK", "POP", ""): "OK|5",
        ("STACK", "IS_EMPTY", ""): "OK|True",
        ("STACK", "DESTROY", ""): "OK|",
        ("TREE", "CREATE", ""): "OK|tree-1",
        ("TREE", "INSERT", "3"): "OK|",
        ("TREE", "SEARCH", "3"): "OK|True",
        ("TREE", "INORDER", ""): "OK|3",
        ("TREE", "HEIGHT", ""): "OK|1",
        ("TREE", "DELETE", "3"): "OK|",
        ("TREE", "DESTROY", ""): "OK|",
    }

    def fake_make_command(obj_type, operation, obj_id, data=""):
        return responses[(obj_type, operation, data)]

    client._make_command = fake_make_command

    assert client.list_create() == "list-1"
    assert client.list_insert("list-1", 7) is True
    assert client.list_get("list-1", 0) == 7
    assert client.list_size("list-1") == 1
    assert client.list_contains("list-1", 7) is True
    assert client.list_clear("list-1") is True
    assert client.list_destroy("list-1") is True
    assert client.stack_create() == "stack-1"
    assert client.stack_push("stack-1", 5) is True
    assert client.stack_peek("stack-1") == 5.0
    assert client.stack_pop("stack-1") == 5.0
    assert client.stack_is_empty("stack-1") is True
    assert client.stack_destroy("stack-1") is True
    assert client.tree_create() == "tree-1"
    assert client.tree_insert("tree-1", 3) is True
    assert client.tree_search("tree-1", 3) is True
    assert client.tree_inorder("tree-1") == "3"
    assert client.tree_height("tree-1") == 1
    assert client.tree_delete("tree-1", 3) is True
    assert client.tree_destroy("tree-1") is True


def test_serializer_aliases_legacy_error_to_official_wire_code():
    response = {"operation": "pop", "id": "s1", "data": "ERROR_EMPTY_STRUCTURE"}

    assert Serializer.serialize(response) == "ERROR|EMPTY_STRUCTURE\n"


class FakeClientSocket:
    def __init__(self, chunks):
        self.chunks = list(chunks)
        self.sent = []
        self.timeout = None
        self.closed = False

    def settimeout(self, timeout):
        self.timeout = timeout

    def recv(self, size):
        if self.chunks:
            next_chunk = self.chunks.pop(0)
            if isinstance(next_chunk, BaseException):
                raise next_chunk
            return next_chunk
        return b""

    def send(self, data):
        self.sent.append(data)

    def sendall(self, data):
        self.sent.append(data)

    def close(self):
        self.closed = True


class ConnectableSocket(FakeClientSocket):
    def connect(self, address):
        self.address = address


def test_bus_client_connect_send_receive_and_close():
    fake_socket = ConnectableSocket([b"OK|done\n"])

    with patch("socket.socket", return_value=fake_socket):
        client = BusClient(host="localhost", port=9999)
        assert client.connect() is True
        response = client.send_command({"object": "LIST", "operation": "CREATE", "id": "1", "data": ""})
        client.disconnect()

    assert response == "OK|done"
    assert fake_socket.sent == [b"LIST|CREATE|1|\n"]
    assert fake_socket.closed is True
    assert client.running is False


def test_bus_client_connect_failure_and_send_without_socket():
    class FailingSocket:
        def settimeout(self, timeout):
            self.timeout = timeout

        def connect(self, address):
            raise OSError("cannot connect")

    with patch("socket.socket", return_value=FailingSocket()):
        assert BusClient().connect() is False

    assert BusClient().send_command({"object": "LIST", "operation": "CREATE", "id": "1", "data": ""}) is None


def test_bus_client_send_command_timeout_and_generic_error():
    class TimeoutSendSocket(ConnectableSocket):
        def sendall(self, data):
            raise socket.timeout("too slow")

    timeout_socket = TimeoutSendSocket([])
    client = BusClient()
    client.socket = timeout_socket
    assert client.send_command({"object": "LIST", "operation": "CREATE", "id": "1", "data": ""}) == (
        "ERROR|SERVER_TIMEOUT\n"
    )

    class BrokenSendSocket(ConnectableSocket):
        def sendall(self, data):
            raise OSError("broken")

    client.socket = BrokenSendSocket([])
    assert client.send_command({"object": "LIST", "operation": "CREATE", "id": "1", "data": ""}) == (
        "ERROR|SERVER_ERROR\n"
    )


def test_bus_server_handle_client_success_timeout_and_error_paths():
    server = BusServer()
    server.running = True
    client_socket = FakeClientSocket([b"LIST|CREATE|socket-list|\n", b""])

    server._handle_client(client_socket, ("127.0.0.1", 1), 1)

    assert client_socket.sent == [b"OK|socket-list\n"]
    assert client_socket.closed is True

    server.running = True
    timeout_socket = FakeClientSocket([socket.timeout("timeout")])
    server._handle_client(timeout_socket, ("127.0.0.1", 2), 2)
    assert timeout_socket.sent == [b"ERROR|SERVER_TIMEOUT\n"]

    server.running = True
    error_socket = FakeClientSocket([RuntimeError("boom")])
    server._handle_client(error_socket, ("127.0.0.1", 3), 3)
    assert error_socket.sent == [b"ERROR|SERVER_ERROR\n"]


def test_bus_server_stop_closes_socket():
    server = BusServer()
    fake_socket = FakeClientSocket([])
    server.server_socket = fake_socket
    server.running = True

    server.stop()

    assert server.running is False
    assert fake_socket.closed is True


def test_object_server_limits_invalid_type_and_process_cmd(capsys):
    server = ServidorObjetos(max_objects=1)
    assert server.crear_objeto("list", "one") is True
    with pytest.raises(MemoryError):
        server.crear_objeto("stack", "two")
    with pytest.raises(ValueError):
        server.crear_objeto("queue", "q1")

    cli_server = ServidorObjetos()
    process_cmd("REG list cli\n", cli_server)
    process_cmd("GET cli\n", cli_server)
    process_cmd("DEL cli\n", cli_server)
    process_cmd("GET missing\n", cli_server)
    process_cmd("\n", cli_server)

    output = capsys.readouterr().out
    assert "REG cli: OK" in output
    assert "GET cli: OK" in output
    assert "DEL cli: OK" in output
