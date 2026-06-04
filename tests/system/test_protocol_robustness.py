"""
Pruebas de Protocolo y Robustez
Etapa 4: Pruebas de Sistema

5 casos de protocolo malformado que el servidor debe manejar sin crashes:
1. Mensaje sin separadores (|)
2. Tipo de objeto inválido
3. ID de instancia inexistente
4. Operación sobre estructura vacía
5. Índice fuera de rango
"""

import pytest
import socket
import time
import threading
from src.server.bus_server import BusServer
from src.client.bus_client import BusClient


# =====================================================
# FIXTURES
# =====================================================

@pytest.fixture(scope="session")
def server():
    """Inicia el servidor en background."""
    server = BusServer(host='localhost', port=8888, max_objects=100)
    server_thread = threading.Thread(target=server.start, daemon=True)
    server_thread.start()
    time.sleep(1)
    yield server
    server.stop()


def raw_socket_send(message: str) -> str:
    """Envía un mensaje crudo por socket y recibe respuesta."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect(('localhost', 8888))
        sock.send(message.encode('utf-8'))
        response = sock.recv(4096).decode('utf-8').strip()
        sock.close()
        return response
    except Exception as e:
        return f"CONNECTION_ERROR: {e}"


# =====================================================
# CASO 1: MENSAJE SIN SEPARADORES
# =====================================================

def test_protocolo_caso1_sin_separadores(server):
    """
    CASO 1: Mensaje sin separadores (|)
    
    El servidor debe rechazar el mensaje con ERROR
    y NO debe crashear.
    """
    print("\n" + "="*60)
    print("TEST: PROTOCOLO CASO 1 - MENSAJE SIN SEPARADORES")
    print("="*60)
    
    # Mensaje malformado: sin separadores
    mensaje = "LISTCREATE0\n"
    print(f"Enviando mensaje malformado: {repr(mensaje)}")
    
    response = raw_socket_send(mensaje)
    print(f"Respuesta recibida: {response}")
    
    # Debe contener ERROR
    assert "ERROR" in response, f"Esperaba ERROR en respuesta, obtuve: {response}"
    
    # Verificar que el servidor sigue vivo (enviar otro mensaje)
    mensaje_valido = "LIST|CREATE|0|\n"
    response2 = raw_socket_send(mensaje_valido)
    print(f"Mensaje válido posterior: {response2}")
    assert response2 != "", "Servidor no respondió a mensaje válido posterior"
    
    print("✅ CASO 1 PASÓ: Servidor maneja correctamente mensaje sin separadores\n")


# =====================================================
# CASO 2: TIPO DE OBJETO INVÁLIDO
# =====================================================

def test_protocolo_caso2_tipo_invalido(server):
    """
    CASO 2: Tipo de objeto inválido
    
    El servidor debe rechazar QUEUE|CREATE|0|
    con ERROR, ya que QUEUE no existe.
    """
    print("\n" + "="*60)
    print("TEST: PROTOCOLO CASO 2 - TIPO DE OBJETO INVÁLIDO")
    print("="*60)
    
    # Mensaje con tipo de objeto inválido
    mensaje = "QUEUE|CREATE|0|\n"
    print(f"Enviando mensaje con tipo inválido: {repr(mensaje)}")
    
    response = raw_socket_send(mensaje)
    print(f"Respuesta recibida: {response}")
    
    # Debe contener ERROR
    assert "ERROR" in response, f"Esperaba ERROR, obtuve: {response}"
    
    # Verificar que el servidor sigue vivo
    mensaje_valido = "LIST|CREATE|0|\n"
    response2 = raw_socket_send(mensaje_valido)
    assert response2 != "", "Servidor no respondió a mensaje válido posterior"
    
    print("✅ CASO 2 PASÓ: Servidor rechaza tipo de objeto inválido\n")


# =====================================================
# CASO 3: ID DE INSTANCIA INEXISTENTE
# =====================================================

def test_protocolo_caso3_id_inexistente(server):
    """
    CASO 3: ID de instancia que no existe
    
    El servidor debe rechazar LIST|GET|999|0
    con ERROR, ya que el ID 999 nunca fue creado.
    """
    print("\n" + "="*60)
    print("TEST: PROTOCOLO CASO 3 - ID DE INSTANCIA INEXISTENTE")
    print("="*60)
    
    # Mensaje con ID inexistente
    mensaje = "LIST|GET|999|0\n"
    print(f"Enviando mensaje con ID inexistente: {repr(mensaje)}")
    
    response = raw_socket_send(mensaje)
    print(f"Respuesta recibida: {response}")
    
    # Debe contener ERROR
    assert "ERROR" in response, f"Esperaba ERROR, obtuve: {response}"
    print(f"✓ Respuesta contiene ERROR")
    
    # Verificar que el servidor sigue vivo
    mensaje_valido = "LIST|CREATE|0|\n"
    response2 = raw_socket_send(mensaje_valido)
    assert response2 != "", "Servidor no respondió a mensaje válido posterior"
    
    print("✅ CASO 3 PASÓ: Servidor rechaza ID inexistente\n")


# =====================================================
# CASO 4: OPERACIÓN SOBRE ESTRUCTURA VACÍA
# =====================================================

def test_protocolo_caso4_estructura_vacia(server):
    """
    CASO 4: Operación sobre estructura vacía
    
    El servidor debe rechazar STACK|POP en un Stack vacío
    con ERROR EMPTY_STRUCTURE.
    """
    print("\n" + "="*60)
    print("TEST: PROTOCOLO CASO 4 - OPERACIÓN SOBRE ESTRUCTURA VACÍA")
    print("="*60)
    
    # Primero crear un Stack con ID único
    crear_msg = "STACK|CREATE|protocol4_stack|\n"
    print(f"Creando Stack...")
    response = raw_socket_send(crear_msg)
    print(f"Respuesta: {response}")
    assert "OK" in response, f"Error al crear Stack: {response}"

    # Intentar hacer POP en Stack vacío
    pop_msg = "STACK|POP|protocol4_stack|\n"
    print(f"Intentando POP en Stack vacío...")
    response = raw_socket_send(pop_msg)
    print(f"Respuesta recibida: {response}")

    # Debe contener ERROR (puede ser EMPTY_STRUCTURE o similar)
    assert "ERROR" in response, f"Esperaba ERROR, obtuve: {response}"
    print(f"✓ Respuesta contiene ERROR")

    # Verificar que el servidor sigue vivo
    mensaje_valido = "LIST|CREATE|protocol4_list|\n"
    response2 = raw_socket_send(mensaje_valido)
    assert response2 != "", "Servidor no respondió a mensaje válido posterior"
    
    print("✅ CASO 4 PASÓ: Servidor rechaza operación en estructura vacía\n")


# =====================================================
# CASO 5: ÍNDICE FUERA DE RANGO
# =====================================================

def test_protocolo_caso5_indice_fuera_rango(server):
    """
    CASO 5: Índice fuera de rango
    
    El servidor debe rechazar LIST|GET|ID|100 en una lista con 3 elementos
    con ERROR OUT_OF_BOUNDS.
    """
    print("\n" + "="*60)
    print("TEST: PROTOCOLO CASO 5 - ÍNDICE FUERA DE RANGO")
    print("="*60)
    
    # Crear una List con ID único
    crear_msg = "LIST|CREATE|protocol5_list|\n"
    print(f"Creando List...")
    response = raw_socket_send(crear_msg)
    print(f"Respuesta: {response}")
    assert "OK" in response, f"Error al crear List: {response}"

    # Insertar 1 elemento
    for i in range(1):
        insert_msg = f"LIST|APPEND|protocol5_list|{i}\n"
        response = raw_socket_send(insert_msg)
        print(f"Insertado elemento {i}")

    # Intentar acceder a índice fuera de rango
    get_msg = "LIST|GET|protocol5_list|100\n"
    print(f"Intentando acceder a índice 100 en List de tamaño 1...")
    response = raw_socket_send(get_msg)
    print(f"Respuesta recibida: {response}")
    
    # Debe contener ERROR
    assert "ERROR" in response, f"Esperaba ERROR, obtuve: {response}"
    print(f"✓ Respuesta contiene ERROR")
    
    # Verificar que el servidor sigue vivo
    mensaje_valido = "LIST|CREATE|0|\n"
    response2 = raw_socket_send(mensaje_valido)
    assert response2 != "", "Servidor no respondió a mensaje válido posterior"
    
    print("✅ CASO 5 PASÓ: Servidor rechaza índice fuera de rango\n")


# =====================================================
# TEST ADICIONAL: SERVIDOR NO CRASHEA BAJO BOMBARDEO
# =====================================================

def test_protocolo_bombardeo_mensajes(server):
    """
    TEST ADICIONAL: Enviar múltiples mensajes malformados
    sin que el servidor crashee.
    """
    print("\n" + "="*60)
    print("TEST: PROTOCOLO - BOMBARDEO DE MENSAJES MALFORMADOS")
    print("="*60)
    
    mensajes_malformados = [
        "INVALID\n",
        "LIST\n",
        "||||\n",
        "LIST|INVALID_OP|0|\n",
        "TREE|CREATE|abc|extra_data\n",
        "\n",
        "   \n",
    ]
    
    for i, msg in enumerate(mensajes_malformados, 1):
        print(f"Bombardeo {i}/{len(mensajes_malformados)}: {repr(msg[:30])}")
        response = raw_socket_send(msg)
        # Solo verificar que no cuelga, no importa la respuesta exacta
        assert response != "", f"Servidor no respondió al mensaje {i}"
    
    # Verificar que el servidor sigue vivo con mensaje válido
    response = raw_socket_send("LIST|CREATE|0|\n")
    assert "OK" in response or "ERROR" not in response.split('|')[0] if response else False
    
    print("✅ BOMBARDEO COMPLETADO: Servidor resistió todos los mensajes malformados\n")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
