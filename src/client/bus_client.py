"""
Bus Client: Cliente TCP para Bus de Objetos Distribuido
Etapa 4: Pruebas de Sistema

Características:
- Conecta al servidor local
- Envía comandos al servidor usando formato protocol RF20/RF21
- Recibe y decodifica respuestas
- Manejo de errores y timeout
"""

import socket
import logging
from typing import Dict, Any, Optional

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('BusClient')


class BusClientError(Exception):
    """Excepción base para errores del cliente del bus de objetos."""
    pass


class BusClient:
    """
    Cliente TCP para el bus de objetos distribuido.

    Conecta al servidor BusServer y envía comandos en formato protocol.
    """

    _global_counter = 0  # Contador global para IDs únicos entre instancias

    def __init__(self, host: str = 'localhost', port: int = 8888) -> None:
        """
        Inicializa el cliente.

        Args:
            host: Dirección IP del servidor (default: 'localhost')
            port: Puerto del servidor (default: 8888)
        """
        self.host = host
        self.port = port
        self.socket: Optional[socket.socket] = None
        self.running = False
        self._next_id = 0  # Contador para IDs únicos de objetos

        logger.info(f"BusClient inicializado para conectar en {host}:{port}")

    def _generate_id(self) -> str:
        """Genera un ID único para una nueva instancia de objeto."""
        BusClient._global_counter += 1
        return str(BusClient._global_counter)

    def connect(self) -> bool:
        """
        Establece conexión con el servidor.

        Returns:
            True si la conexión se estableció, False en caso contrario.
        """
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(10.0)
            self.socket.connect((self.host, self.port))
            self.running = True
            logger.info("Conexión con servidor establecida")
            return True
        except socket.timeout:
            logger.error("Timeout al conectar con el servidor")
            return False
        except Exception as e:
            logger.error(f"Error al conectar con el servidor: {e}")
            return False

    def disconnect(self) -> None:
        """Cierra la conexión con el servidor. Alias de close()."""
        self.close()

    def close(self) -> None:
        """Cierra la conexión con el servidor."""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.running = False
        logger.info("Conexión cerrada")

    def send_command(self, command: Dict[str, str]) -> Optional[str]:
        """
        Envía un comando al servidor y espera respuesta.

        Args:
            command: Diccionario con keys: 'object', 'operation', 'id', 'data'

        Returns:
            String con respuesta del servidor o None en caso de error.
        """
        try:
            if not self.socket:
                logger.error("No hay conexión establecida")
                return None

            # Enviar comando en formato protocol (sin JSON, sin comillas)
            command_str = f"{command['object']}|{command['operation']}|{command['id']}|{command['data']}\n"
            self.socket.sendall(command_str.encode('utf-8'))

            # Esperar respuesta
            response = self._receive_response()

            logger.debug(f"Respuesta del servidor: {response}")
            return response

        except socket.timeout:
            logger.warning("Timeout al recibir respuesta del servidor")
            return "ERROR|SERVER_TIMEOUT\n"
        except Exception as e:
            logger.error(f"Error al enviar comando: {e}")
            return f"ERROR|SERVER_ERROR\n"

    def _receive_response(self) -> str:
        """
        Recibe respuesta del servidor.

        Lee datos hasta encontrar un salto de línea (\\n), que marca el fin
        de la respuesta según el protocolo.

        Returns:
            String con respuesta del servidor (sin el \\n final).
        """
        try:
            if not self.socket:
                return ""

            response = ""
            while '\n' not in response:
                data = self.socket.recv(1024).decode('utf-8')
                if not data:
                    break
                response += data

            # Retornar hasta el primer \\n, ignorando datos adicionales
            return response.split('\n')[0].strip()

        except Exception as e:
            logger.error(f"Error al recibir respuesta: {e}")
            return ""

    def _parse_response(self, response: str) -> Optional[Dict[str, str]]:
        """
        Parsea respuesta del servidor.

        Args:
            response: Respuesta oficial OK|DATA o ERROR|CODE.
                Tambien acepta OBJ|OPER|ID|DATA por compatibilidad.

        Returns:
            Diccionario con la respuesta o None en caso de error.
        """
        try:
            # Manejar respuestas multilínea — tomar la primera línea
            first_line = response.strip().split('\n')[0]

            parts = first_line.split('|')
            if len(parts) == 2:
                return {
                    'status': parts[0],
                    'object': '',
                    'operation': '',
                    'id': '',
                    'data': parts[1],
                }

            if len(parts) < 4:
                return None

            result = {
                'status': 'ERROR' if parts[3].startswith('ERROR') else 'OK',
                'object': parts[0],
                'operation': parts[1],
                'id': parts[2],
                'data': parts[3]
            }

            return result

        except Exception as e:
            logger.error(f"Error parseando respuesta: {e}")
            return None

    def _response_is_ok(self, response: Optional[str]) -> bool:
        """Verifica si la respuesta indica éxito."""
        if not response:
            return False
        parsed = self._parse_response(response)
        if not parsed:
            return False
        return parsed.get('status') == 'OK'

    def _response_data(self, response: Optional[str]) -> Optional[str]:
        """Extrae el campo data de la respuesta."""
        if not response:
            return None
        parsed = self._parse_response(response)
        if not parsed:
            return None
        data = parsed['data']
        if parsed.get('status') == 'ERROR' or data.startswith('ERROR'):
            return None
        return data

    def _make_command(self, obj_type: str, operation: str, obj_id: str, data: str = "") -> Optional[str]:
        """Envía un comando y retorna la respuesta cruda."""
        return self.send_command({
            'object': obj_type,
            'operation': operation,
            'id': obj_id,
            'data': data,
        })

    # =====================================================
    # OPERACIONES LIST
    # =====================================================

    def list_create(self) -> Optional[str]:
        """Crea una instancia de List y retorna su ID."""
        new_id = self._generate_id()
        response = self._make_command('LIST', 'CREATE', new_id, '')
        if self._response_is_ok(response):
            return self._response_data(response) or new_id
        return None

    def list_destroy(self, list_id: str) -> bool:
        """Destruye una instancia de List."""
        response = self._make_command('LIST', 'DESTROY', list_id, '')
        return self._response_is_ok(response)

    def list_insert(self, list_id: str, value: int) -> bool:
        """Inserta un valor en la lista."""
        response = self._make_command('LIST', 'APPEND', list_id, str(value))
        return self._response_is_ok(response)

    def list_append(self, list_id: str, value: int) -> bool:
        """Agrega un valor al final de la lista. Alias de list_insert."""
        return self.list_insert(list_id, value)

    def list_get(self, list_id: str, index: int):
        """Obtiene el valor en el índice especificado."""
        response = self._make_command('LIST', 'GET', list_id, str(index))
        data = self._response_data(response)
        if data is not None:
            try:
                return int(data)
            except ValueError:
                return data
        return None

    def list_remove(self, list_id: str, index: int) -> bool:
        """Elimina el elemento en el índice especificado. Retorna True si exitoso."""
        response = self._make_command('LIST', 'REMOVE', list_id, str(index))
        return self._response_is_ok(response)

    def list_size(self, list_id: str) -> Optional[int]:
        """Retorna el tamaño de la lista."""
        response = self._make_command('LIST', 'SIZE', list_id, '')
        data = self._response_data(response)
        if data is not None:
            return int(data)
        return None

    def list_contains(self, list_id: str, value: int) -> bool:
        """Verifica si la lista contiene el valor."""
        response = self._make_command('LIST', 'CONTAINS', list_id, str(value))
        data = self._response_data(response)
        if data is not None:
            return data.lower() == 'true'
        return False

    def list_clear(self, list_id: str) -> bool:
        """Limpia todos los elementos de la lista."""
        response = self._make_command('LIST', 'CLEAR', list_id, '')
        return self._response_is_ok(response)

    # =====================================================
    # OPERACIONES STACK
    # =====================================================

    def stack_create(self) -> Optional[str]:
        """Crea una instancia de Stack y retorna su ID."""
        new_id = self._generate_id()
        response = self._make_command('STACK', 'CREATE', new_id, '')
        if self._response_is_ok(response):
            return self._response_data(response) or new_id
        return None

    def stack_destroy(self, stack_id: str) -> bool:
        """Destruye una instancia de Stack."""
        response = self._make_command('STACK', 'DESTROY', stack_id, '')
        return self._response_is_ok(response)

    def stack_push(self, stack_id: str, value) -> bool:
        """Empuja un valor a la pila."""
        response = self._make_command('STACK', 'PUSH', stack_id, str(value))
        return self._response_is_ok(response)

    def stack_pop(self, stack_id: str):
        """Saca y retorna el elemento tope de la pila."""
        response = self._make_command('STACK', 'POP', stack_id, '')
        data = self._response_data(response)
        if data is not None:
            try:
                return float(data)
            except ValueError:
                return data
        return None

    def stack_peek(self, stack_id: str):
        """Mira el elemento tope de la pila sin sacarlo."""
        response = self._make_command('STACK', 'PEEK', stack_id, '')
        data = self._response_data(response)
        if data is not None:
            try:
                return float(data)
            except ValueError:
                return data
        return None

    def stack_is_empty(self, stack_id: str) -> bool:
        """Verifica si la pila está vacía."""
        response = self._make_command('STACK', 'IS_EMPTY', stack_id, '')
        data = self._response_data(response)
        if data is not None:
            return data.lower() == 'true'
        return True  # asumimos vacía en caso de error

    # =====================================================
    # OPERACIONES TREE
    # =====================================================

    def tree_create(self) -> Optional[str]:
        """Crea una instancia de Tree y retorna su ID."""
        new_id = self._generate_id()
        response = self._make_command('TREE', 'CREATE', new_id, '')
        if self._response_is_ok(response):
            return self._response_data(response) or new_id
        return None

    def tree_destroy(self, tree_id: str) -> bool:
        """Destruye una instancia de Tree."""
        response = self._make_command('TREE', 'DESTROY', tree_id, '')
        return self._response_is_ok(response)

    def tree_insert(self, tree_id: str, value: int) -> bool:
        """Inserta un valor en el árbol."""
        response = self._make_command('TREE', 'INSERT', tree_id, str(value))
        return self._response_is_ok(response)

    def tree_search(self, tree_id: str, value: int) -> bool:
        """Busca un valor en el árbol. Retorna True si existe."""
        response = self._make_command('TREE', 'SEARCH', tree_id, str(value))
        data = self._response_data(response)
        if data is not None:
            return data.lower() == 'true'
        return False

    def tree_delete(self, tree_id: str, value: int) -> bool:
        """Elimina un valor del árbol."""
        response = self._make_command('TREE', 'DELETE', tree_id, str(value))
        return self._response_is_ok(response)

    def tree_inorder(self, tree_id: str) -> Optional[str]:
        """Retorna el recorrido in-order del árbol como string."""
        response = self._make_command('TREE', 'INORDER', tree_id, '')
        return self._response_data(response)

    def tree_height(self, tree_id: str) -> Optional[int]:
        """Retorna la altura del árbol."""
        response = self._make_command('TREE', 'HEIGHT', tree_id, '')
        data = self._response_data(response)
        if data is not None:
            return int(data)
        return None


# Función principal
def run_client() -> None:  # pragma: no cover
    """
    Ejecuta el cliente conectándose al servidor.
    """
    client = BusClient()

    if not client.connect():
        logger.error("No se pudo conectar al servidor")
        return

    try:
        logger.info("=== PRUEBA DE FLUJO 1: LIST COMPLETO ===")
        list_id = client.list_create()
        print(f"Lista creada con ID: {list_id}")

        # Agregar elementos
        client.list_insert(list_id, 10)
        client.list_insert(list_id, 20)
        client.list_insert(list_id, 30)

        # Ver tamaño
        size = client.list_size(list_id)
        print(f"Tamaño de lista: {size}")

        # Ver contenido
        for i in range(size or 0):
            val = client.list_get(list_id, i)
            print(f"Elemento índice {i}: {val}")

        logger.info("=== PRUEBA DE FLUJO 2: STACK LIFO ===")
        stack_id = client.stack_create()
        print(f"Pila creada con ID: {stack_id}")

        client.stack_push(stack_id, 1)
        client.stack_push(stack_id, 2)
        client.stack_push(stack_id, 3)

        # Mirar top
        top = client.stack_peek(stack_id)
        print(f"Elemento superior: {top}")

        # Sacar
        popped = client.stack_pop(stack_id)
        print(f"Elemento saqueado: {popped}")

        logger.info("=== PRUEBA DE FLUJO 3: TREE BST ===")
        tree_id = client.tree_create()
        print(f"Árbol creado con ID: {tree_id}")

        # Insertar elementos
        client.tree_insert(tree_id, 5)
        client.tree_insert(tree_id, 3)
        client.tree_insert(tree_id, 8)

        # Ver in-order
        inorder = client.tree_inorder(tree_id)
        print(f"In-order: {inorder}")

        # Ver altura
        height = client.tree_height(tree_id)
        print(f"Altura del árbol: {height}")

        logger.info("=== PRUEBA DE FLUJO 4: MULTI-INSTANCIA ===")

        # Crear múltiples instancias
        list2_id = client.list_create()
        stack2_id = client.stack_create()
        tree2_id = client.tree_create()

        print(f"Lista 2 ID: {list2_id}")
        print(f"Pila 2 ID: {stack2_id}")
        print(f"Árbol 2 ID: {tree2_id}")

    finally:
        client.close()
        logger.info("Sesión finalizada")


if __name__ == '__main__':
    run_client()
