from src.protocol.serializer import INVALID_MESSAGE, Serializer
from src.server.dispatcher import Despachador
from src.server.object_server import ServidorObjetos


def test_serializer_deserializes_valid_request():
    result = Serializer.deserialize("List|Append|Req123|HelloWorld\n")

    assert result == {
        "object": "List",
        "operation": "Append",
        "id": "Req123",
        "data": "HelloWorld",
    }


def test_serializer_rejects_missing_newline():
    assert Serializer.deserialize("List|Append|Req123|HelloWorld") == INVALID_MESSAGE


def test_serializer_rejects_incomplete_or_extra_fields():
    assert Serializer.deserialize("List|Append|Req123\n") == INVALID_MESSAGE
    assert Serializer.deserialize("List|Append|Req123|Data|Extra\n") == INVALID_MESSAGE


def test_serializer_rejects_empty_required_fields():
    assert Serializer.deserialize("|Append|Req123|Data\n") == INVALID_MESSAGE
    assert Serializer.deserialize("List||Req123|Data\n") == INVALID_MESSAGE
    assert Serializer.deserialize("List|Append||Data\n") == INVALID_MESSAGE


def test_serializer_accepts_empty_data_field():
    result = Serializer.deserialize("Stack|Pop|Req1|\n")

    assert result != INVALID_MESSAGE
    assert result["data"] == ""


def test_serializer_serializes_official_ok_and_error_responses():
    assert Serializer.serialize({"operation": "create", "id": "abc", "data": "OK"}) == "OK|abc\n"
    assert Serializer.serialize({"operation": "append", "id": "abc", "data": "OK"}) == "OK|\n"
    assert Serializer.serialize({"operation": "pop", "id": "abc", "data": "EMPTY_STRUCTURE"}) == (
        "ERROR|EMPTY_STRUCTURE\n"
    )


def test_serializer_dispatcher_response_cycle():
    server = ServidorObjetos()
    dispatcher = Despachador(server)

    command = Serializer.deserialize("list|create|cycle-list|\n")
    response = dispatcher.procesar_comando(command)
    wire_response = Serializer.serialize(response)

    assert wire_response == "OK|cycle-list\n"
