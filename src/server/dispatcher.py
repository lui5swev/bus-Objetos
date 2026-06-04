from typing import Dict, Any
from src.server.object_server import ServidorObjetos
from src.objects.tree import ExcepcionValorDuplicado, ExcepcionValorNoEncontrado

class Despachador:
    """
    Controlador desacoplado que procesa los comandos parseados del protocolo
    y se comunica con el ServidorObjetos para ejecutar las acciones.
    Agnóstico de la red, diseñado para facilitar las pruebas con stubs.
    """
    def __init__(self, servidor: ServidorObjetos) -> None:
        self.servidor = servidor

    def procesar_comando(self, comando: Dict[str, str]) -> Dict[str, str]:
        """
        Recibe un diccionario con el comando parseado y ejecuta la operación solicitada.
        Retorna un diccionario de respuesta.

        Args:
            comando: Diccionario con keys: 'object', 'operation', 'id', 'data'

        Returns:
            Diccionario con respuesta formatada

        NOTE: Los IDs de objetos y clientes deben ser strings para garantizar consistencia
        con el protocolo RF20/RF21 y el formato de respuesta JSON serializado.
        """
        obj_tipo = comando.get("object", "").lower()
        operacion = comando.get("operation", "").lower()
        req_id: str = comando.get("id", "")
        data = comando.get("data", "")

        # Formato de respuesta por defecto
        respuesta = {
            "object": obj_tipo,
            "operation": operacion,
            "id": req_id,
            "data": "ERROR_DESCONOCIDO"
        }

        # Operaciones de nivel de servidor (crear/eliminar)
        if operacion == "create":
            try:
                exito = self.servidor.crear_objeto(obj_tipo, req_id)
                respuesta["data"] = "OK" if exito else "SERVER_ERROR"
            except MemoryError:
                respuesta["data"] = "SERVER_ERROR"
            except ValueError:
                respuesta["data"] = "INVALID_OBJECT"
            return respuesta

        if operacion == "destroy":
            exito = self.servidor.eliminar_objeto(req_id)
            respuesta["data"] = "OK" if exito else "INSTANCE_NOT_FOUND"
            return respuesta

        # Para las demás operaciones, necesitamos obtener el objeto y su mutex
        resultado = self.servidor.obtener_objeto(req_id)
        if not resultado:
            respuesta["data"] = "INSTANCE_NOT_FOUND"
            return respuesta

        instancia, lock = resultado

        # Sección crítica: Adquirimos el mutex individual del objeto
        with lock:
            try:
                if obj_tipo == "list":
                    respuesta["data"] = self._procesar_lista(instancia, operacion, data)
                elif obj_tipo == "stack":
                    respuesta["data"] = self._procesar_pila(instancia, operacion, data)
                elif obj_tipo == "tree":
                    respuesta["data"] = self._procesar_arbol(instancia, operacion, data)
                else:
                    respuesta["data"] = "INVALID_OBJECT"

            except ExcepcionValorDuplicado:
                respuesta["data"] = "DUPLICATE_VALUE"
            except ExcepcionValorNoEncontrado:
                respuesta["data"] = "NOT_FOUND"
            except ValueError:
                if obj_tipo == "tree" and operacion == "delete":
                    respuesta["data"] = "NOT_FOUND"
                else:
                    respuesta["data"] = "INVALID_OPERATION"
            except Exception as e:
                respuesta["data"] = "SERVER_ERROR"

        return respuesta

    def _procesar_lista(self, instancia: Any, operacion: str, data: str) -> str:
        if operacion in ("append", "insert"):
            instancia.append(data)
            return "OK"
        elif operacion == "get":
            val = instancia.get(int(data))
            if val == "OUT_OF_BOUNDS":
                return "OUT_OF_BOUNDS"
            return str(val)
        elif operacion == "remove":
            val = instancia.remove(int(data))
            if val == "OUT_OF_BOUNDS":
                return "OUT_OF_BOUNDS"
            return "OK"
        elif operacion == "size":
            return str(instancia.get_size())
        elif operacion == "contains":
            return str(instancia.contains(data))
        elif operacion == "clear":
            while instancia.get_size() > 0:
                instancia.remove(0)
            return "OK"
        else:
            return "INVALID_OPERATION"

    def _procesar_pila(self, instancia: Any, operacion: str, data: str) -> str:
        if operacion == "push":
            instancia.push(data)
            return "OK"
        elif operacion == "pop":
            val = instancia.pop()
            if val == "EMPTY_STRUCTURE":
                return "EMPTY_STRUCTURE"
            return str(val)
        elif operacion == "peek":
            val = instancia.peek()
            if val == "EMPTY_STRUCTURE":
                return "EMPTY_STRUCTURE"
            return str(val)
        elif operacion in ("isempty", "is_empty"):
            return str(instancia.is_empty())
        else:
            return "INVALID_OPERATION"

    def _procesar_arbol(self, instancia: Any, operacion: str, data: str) -> str:
        # Convertir a entero si es numérico para permitir un ordenamiento correcto en el BST
        valor = int(data) if (data.lstrip('-').isdigit() and data != "") else data

        if operacion == "insert":
            instancia.insertar(valor)
            return "OK"
        elif operacion == "search":
            return str(instancia.buscar(valor))
        elif operacion == "delete":
            instancia.eliminar(valor)
            return "OK"
        elif operacion == "inorder":
            return ",".join(map(str, instancia.inorden()))
        elif operacion == "height":
            return str(instancia.altura())
        else:
            return "INVALID_OPERATION"
