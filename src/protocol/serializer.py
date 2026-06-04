from typing import Dict, Union

INVALID_MESSAGE = -1

ERROR_ALIASES = {
    "ERROR_NO_EXISTE": "INSTANCE_NOT_FOUND",
    "ERROR_YA_EXISTE": "SERVER_ERROR",
    "ERROR_TIPO_DESCONOCIDO": "INVALID_OBJECT",
    "ERROR_OPERACION_INVALIDA": "INVALID_OPERATION",
    "ERROR_VALOR_DUPLICADO": "DUPLICATE_VALUE",
    "ERROR_VALOR_NO_ENCONTRADO": "NOT_FOUND",
    "ERROR_EMPTY_STRUCTURE": "EMPTY_STRUCTURE",
    "ERROR_OUT_OF_BOUNDS": "OUT_OF_BOUNDS",
    "ERROR_INTERNO": "SERVER_ERROR",
    "ERROR_VALOR_INVALIDO": "INVALID_OPERATION",
    "ERROR_VALOR_NEGATIVO": "INVALID_OPERATION",
}

EMPTY_OK_OPERATIONS = {
    "append",
    "insert",
    "push",
    "remove",
    "clear",
    "destroy",
    "delete",
}


class Serializer:
    @staticmethod
    def deserialize(message: str) -> Union[Dict[str, str], int]:
        """RF20/RF21: Parse valid requests, return error constants for malformed ones.
        Expected Format: Object|Operation|ID|Data\n

        NOTE: This method uses Python's str.split(), which is immutable and inherently
        thread-safe (stateless), fulfilling the concurrency safety requirement of strtok_r.
        """
        if not isinstance(message, str):
            raise TypeError("El mensaje debe ser una cadena de texto")

        if not message.endswith("\n"):
            return INVALID_MESSAGE

        # Remove trailing newline for parsing
        content = message[:-1]
        parts = content.split("|")

        # We expect exactly 4 parts: Object, Operation, ID, Data
        if len(parts) != 4:
            return INVALID_MESSAGE

        obj, op, req_id, data = parts

        # Basic validation (could be expanded based on specific RF constraints)
        if not obj or not op or not req_id:
            return INVALID_MESSAGE

        return {
            "object": obj,
            "operation": op,
            "id": req_id,
            "data": data
        }

    @staticmethod
    def serialize(response_dict: Dict[str, str]) -> str:
        """RF23/RF24: Format official protocol responses.

        Expected output format according to Etapa 1:
        - OK|dato\n
        - ERROR|codigo\n

        The dispatcher still returns an internal dictionary with object,
        operation, id and data so existing component boundaries remain simple.
        """
        op = response_dict.get("operation", "").lower()
        req_id = response_dict.get("id", "")
        data = response_dict.get("data", "")

        if data.startswith("ERROR"):
            code = ERROR_ALIASES.get(data, data.removeprefix("ERROR_"))
            return f"ERROR|{code}\n"

        if data in ERROR_ALIASES.values():
            return f"ERROR|{data}\n"

        if data == "OK":
            if op == "create":
                return f"OK|{req_id}\n"
            return "OK|\n"

        if op in EMPTY_OK_OPERATIONS:
            return "OK|\n"

        return f"OK|{data}\n"
