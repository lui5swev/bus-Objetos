"""
Bus Server: Servidor TCP para Bus de Objetos Distribuido
Etapa 4: Pruebas de Sistema

Características:
- Escucha conexiones TCP entrantes
- Crea un thread para cada cliente
- Integra dispatcher y object_server
- Maneja desconexiones abruptas
"""

import socket
import threading
import logging
from typing import Optional
from src.server.dispatcher import Despachador
from src.server.object_server import ServidorObjetos
from src.protocol.serializer import Serializer

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('BusServer')


class BusServer:
    """Servidor TCP multi-cliente para el bus de objetos."""
    
    def __init__(
        self,
        host: str = 'localhost',
        port: int = 8888,
        max_objects: int = 100,
        client_timeout: Optional[float] = 30.0,
    ):
        """
        Inicializa el servidor.

        Args:
            host: Dirección IP para escuchar (default: 'localhost')
            port: Puerto para escuchar (default: 8888)
            max_objects: Máximo número de instancias concurrentes (default: 100)
            client_timeout: Timeout por cliente en segundos. Use None para conexiones persistentes.

        Note: Los IDs de clientes y objetos son strings para garantizar consistencia con el protocolo.
        """
        self.host = host
        self.port = port
        self.max_objects = max_objects
        self.client_timeout = client_timeout
        self.server_socket: Optional[socket.socket] = None
        self.running = False

        # Componentes compartidos
        self.object_server = ServidorObjetos(max_objects=max_objects)
        self.dispatcher = Despachador(self.object_server)
        self.serializer = Serializer()

        # Lock para sincronización
        self.lock = threading.Lock()

        # Estadísticas
        self.client_count = 0
        self.total_requests = 0

    def start(self) -> None:
        """Inicia el servidor y escucha conexiones."""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            
            self.running = True
            logger.info(f"Servidor TCP iniciado en {self.host}:{self.port}")
            
            while self.running:
                try:
                    client_socket, addr = self.server_socket.accept()
                    with self.lock:
                        self.client_count += 1
                        client_id = self.client_count
                    
                    logger.info(f"Cliente #{client_id} conectado desde {addr}")
                    
                    # Crear thread para este cliente
                    client_thread = threading.Thread(
                        target=self._handle_client,
                        args=(client_socket, addr, client_id),
                        daemon=True
                    )
                    client_thread.start()
                    
                except KeyboardInterrupt:
                    break
                except OSError as e:
                    if self.running:
                        logger.error(f"Error al aceptar conexion: {e}")
                    break
                except Exception as e:
                    logger.error(f"Error al aceptar conexion: {e}")
                    
        except OSError as e:
            logger.error(f"Error al iniciar servidor: {e}")
        finally:
            self.stop()
    
    def _handle_client(self, client_socket: socket.socket, addr: tuple, client_id: int) -> None:
        """
        Maneja la comunicación con un cliente en un thread separado.
        
        Args:
            client_socket: Socket del cliente
            addr: Dirección del cliente
            client_id: ID único del cliente
        """
        try:
            client_socket.settimeout(self.client_timeout)
            
            while self.running:
                try:
                    # Recibir datos del cliente
                    data = client_socket.recv(1024)
                    
                    if not data:
                        logger.info(f"Cliente #{client_id} cerro conexion")
                        break
                    
                    # Decodificar mensaje
                    message = data.decode('utf-8').strip()
                    
                    if not message:
                        continue
                    
                    with self.lock:
                        self.total_requests += 1
                    
                    logger.debug(f"[{client_id}] Recibido: {message}")
                    
                    # Procesar comando
                    response = self._process_command(message)
                    
                    logger.debug(f"[{client_id}] Enviando: {response.strip()}")
                    
                    # Enviar respuesta
                    client_socket.send(response.encode('utf-8'))
                    
                except socket.timeout:
                    logger.warning(f"[{client_id}] Timeout de conexion")
                    response = "ERROR|SERVER_TIMEOUT\n"
                    client_socket.send(response.encode('utf-8'))
                    break
                    
                except Exception as e:
                    logger.error(f"[{client_id}] Error procesando comando: {e}")
                    response = f"ERROR|SERVER_ERROR\n"
                    try:
                        client_socket.send(response.encode('utf-8'))
                    except:
                        pass
                    break
                    
        except Exception as e:
            logger.error(f"[{client_id}] Error en handler de cliente: {e}")
        finally:
            try:
                client_socket.close()
            except:
                pass
            logger.info(f"Cliente #{client_id} desconectado")
    
    def _process_command(self, message: str) -> str:
        """
        Procesa un comando del cliente.
        
        Args:
            message: Mensaje en formato OBJETO|OPERACION|ID|DATOS
            
        Returns:
            Respuesta serializada
        """
        try:
            # Deserializar comando
            cmd_dict = self.serializer.deserialize(message + "\n")
            
            # Validar que se recibió un diccionario
            if not isinstance(cmd_dict, dict):
                return "ERROR|INVALID_MESSAGE\n"
            
            # Procesar comando usando dispatcher
            response = self.dispatcher.procesar_comando(cmd_dict)
            
            # Serializar respuesta
            response_str = self.serializer.serialize(response)
            
            return response_str
            
        except ValueError as e:
            # Error de deserialización
            logger.debug(f"Deserialización fallida: {e}")
            return "ERROR|INVALID_MESSAGE\n"
        except Exception as e:
            logger.debug(f"Error procesando comando: {e}")
            return f"ERROR|SERVER_ERROR\n"
    
    def stop(self) -> None:
        """Detiene el servidor."""
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        logger.info(f"Servidor detenido. Total de requests: {self.total_requests}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Bus Server - Servidor TCP para Bus de Objetos')
    parser.add_argument('--host', default='localhost', help='Host para escuchar (default: localhost)')
    parser.add_argument('--port', type=int, default=8888, help='Puerto para escuchar (default: 8888)')
    parser.add_argument('--max-objects', type=int, default=100, help='Máximo número de instancias concurrentes (default: 100)')
    parser.add_argument(
        '--client-timeout',
        type=float,
        default=30.0,
        help='Timeout por cliente en segundos. Use 0 para conexiones persistentes.',
    )

    args = parser.parse_args()
    client_timeout = None if args.client_timeout <= 0 else args.client_timeout

    server = BusServer(
        host=args.host,
        port=args.port,
        max_objects=args.max_objects,
        client_timeout=client_timeout,
    )
    server.start()
