import threading
import time
import socket
from typing import Dict, Any, Tuple, Optional

from src.objects.list import DoublyLinkedList
from src.objects.stack import DynamicStack
from src.objects.tree import ArbolBinarioBusqueda


class ServidorObjetos:
    """
    Gestiona el registro global de instancias de objetos (Listas, Pilas, Árboles).
    Utiliza un threading.Lock global para proteger el registro y asegura
    que cada objeto tenga su propio mutex individual para evitar condiciones de carrera.
    """
    def __init__(self, max_objects: int = 256) -> None:
        self.registro: Dict[str, Dict[str, Any]] = {}
        self.lock_registro = threading.Lock()
        self.max_objects = max_objects

    def crear_objeto(self, tipo_objeto: str, id_objeto: str) -> bool:
        """
        Crea un nuevo objeto del tipo especificado y lo guarda en el registro.
        Retorna True si fue creado con éxito, False si ya existía un objeto con ese ID.

        NOTE: No se aplica límite máximo de instancias. Los IDs deben ser strings
        únicos para garantizar consistencia con el protocolo RF20/RF21.
        """
        with self.lock_registro:
            tipo = tipo_objeto.lower()
            if tipo not in {"list", "stack", "tree"}:
                raise ValueError(f"Tipo de objeto desconocido: {tipo_objeto}")

            if id_objeto in self.registro:
                return False
            if len(self.registro) >= self.max_objects:
                raise MemoryError("MAX_INSTANCES alcanzado")

            instancia: Any = None
            if tipo == "list":
                instancia = DoublyLinkedList()
            elif tipo == "stack":
                instancia = DynamicStack()
            elif tipo == "tree":
                instancia = ArbolBinarioBusqueda()

            self.registro[id_objeto] = {
                "instancia": instancia,
                "lock": threading.Lock()  # Mutex individual para este objeto
            }
        return True

    def obtener_objeto(self, id_objeto: str) -> Optional[Tuple[Any, threading.Lock]]:
        """
        Obtiene la instancia del objeto y su mutex individual a partir del ID.
        Retorna una tupla (instancia, lock) o None si no existe.
        """
        with self.lock_registro:
            if id_objeto in self.registro:
                entrada = self.registro[id_objeto]
                return entrada["instancia"], entrada["lock"]
            return None

    def eliminar_objeto(self, id_objeto: str) -> bool:
        """
        Elimina un objeto del registro utilizando su ID.
        Retorna True si fue eliminado, False si no existía.
        """
        with self.lock_registro:
            if id_objeto in self.registro:
                del self.registro[id_objeto]
                return True
            return False


# Alias para compatibilidad
ObjectServer = ServidorObjetos


def process_cmd(cmd: str, servidor: ObjectServer) -> None:
    """Procesa un comando recibido del cliente."""
    lines = cmd.split('\n')
    if not lines:
        return

    parts = lines[0].strip().split(' ')
    if not parts:
        return

    command = parts[0].upper()
    args = parts[1:]

    try:
        timestamp = int(time.time() * 1000000) % 1000000000
        if command == "REG":
            tipo, id_obj = args
            if servidor.crear_objeto(tipo, id_obj):
                print(f"REG {id_obj}: OK")
            else:
                print(f"REG {id_obj}: ERROR (ya existe)")

        elif command == "GET":
            id_obj = args[0]
            inst, lock = servidor.obtener_objeto(id_obj)
            if inst is None:
                print(f"GET {id_obj}: ERROR (no existe)")
            else:
                print(f"GET {id_obj}: OK")
                print(f"  Instancia: {type(inst).__name__}")

        elif command == "DEL":
            id_obj = args[0]
            if servidor.eliminar_objeto(id_obj):
                print(f"DEL {id_obj}: OK")
            else:
                print(f"DEL {id_obj}: ERROR (no existe)")

    except Exception as e:
        print(f"ERROR: {e}")


def main() -> None:
    """Función principal para iniciar el servidor."""
    parser = None

    try:
        import argparse
        parser = argparse.ArgumentParser(description="Servidor de objetos en memoria")
        parser.add_argument("host", default="127.0.0.1", help="Dirección del servidor")
        parser.add_argument("port", type=int, default=9000, help="Puerto del servidor")
        parser.add_argument("--debug", action="store_true", help="Activar debug")

        args = parser.parse_args()

        servidor = ObjectServer()

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((args.host, args.port))
        sock.listen(5)

        print(f"Iniciando servidor en {args.host}:{args.port}")

        while True:
            conn, addr = sock.accept()
            conn_id = f"{addr[0]}:{addr[1]}"
            print(f"\n[{time.strftime('%H:%M:%S')}] Nueva conexión: {conn_id}")

            try:
                buffer = ""
                while True:
                    data = conn.recv(4096)
                    if not data:
                        print(f"[{time.strftime('%H:%M:%S')}] Conexión cerrada: {conn_id}")
                        break
                    buffer += data.decode("utf-8", errors="ignore")
                    commands = buffer.split('\n\n')
                    for cmd in commands[:-1]:
                        if cmd.strip():
                            process_cmd(cmd.strip(), servidor)
                    if commands[-1].strip():
                        buffer = commands[-1].strip()

            except Exception as e:
                print(f"[{time.strftime('%H:%M:%S')}] Error: {e}")

            conn.close()

    except Exception as e:
        print(f"[{time.strftime('%H:%M:%S')}] Error en servidor: {e}")


if __name__ == "__main__":
    main()
