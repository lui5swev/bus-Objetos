"""
Pruebas de Protocolo y Robustez
Etapa 4: Pruebas de Sistema

5 casos de protocolo malformado que el servidor debe manejar sin crashes:
1. Mensaje sin separadores (|)
2. Tipo de objeto invÃ¡lido
3. ID de instancia inexistente
4. OperaciÃ³n sobre estructura vacÃ­a
5. Ãndice fuera de rango
"""

import pytest
import socket



def raw_socket_send(message: str, server_config: dict) -> str:
    """EnvÃ­a un mensaje crudo por socket y recibe respuesta."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((server_config["host"], server_config["port"]))
        sock.send(message.encode('utf-8'))
        response = sock.recv(4096).decode('utf-8').strip()
        sock.close()
        return response
    except Exception as e:
        return f"CONNECTION_ERROR: {e}"


# =====================================================
# CASO 1: MENSAJE SIN SEPARADORES
# =====================================================

def test_protocolo_caso1_sin_separadores(server, server_config):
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
    
    response = raw_socket_send(mensaje, server_config)
    print(f"Respuesta recibida: {response}")
    
    # Debe contener ERROR
    assert response == "ERROR|INVALID_MESSAGE", f"Esperaba ERROR|INVALID_MESSAGE, obtuve: {response}"
    
    # Verificar que el servidor sigue vivo (enviar otro mensaje)
    mensaje_valido = "LIST|CREATE|0|\n"
    response2 = raw_socket_send(mensaje_valido, server_config)
    print(f"Mensaje vÃ¡lido posterior: {response2}")
    assert response2 != "", "Servidor no respondiÃ³ a mensaje vÃ¡lido posterior"
    
    print("âœ… CASO 1 PASÃ“: Servidor maneja correctamente mensaje sin separadores\n")


# =====================================================
# CASO 2: TIPO DE OBJETO INVÃLIDO
# =====================================================

def test_protocolo_caso2_tipo_invalido(server, server_config):
    """
    CASO 2: Tipo de objeto invÃ¡lido
    
    El servidor debe rechazar QUEUE|CREATE|0|
    con ERROR, ya que QUEUE no existe.
    """
    print("\n" + "="*60)
    print("TEST: PROTOCOLO CASO 2 - TIPO DE OBJETO INVÃLIDO")
    print("="*60)
    
    # Mensaje con tipo de objeto invÃ¡lido
    mensaje = "QUEUE|CREATE|0|\n"
    print(f"Enviando mensaje con tipo invÃ¡lido: {repr(mensaje)}")
    
    response = raw_socket_send(mensaje, server_config)
    print(f"Respuesta recibida: {response}")
    
    # Debe contener ERROR
    assert response == "ERROR|INVALID_OBJECT", f"Esperaba ERROR|INVALID_OBJECT, obtuve: {response}"
    
    # Verificar que el servidor sigue vivo
    mensaje_valido = "LIST|CREATE|0|\n"
    response2 = raw_socket_send(mensaje_valido, server_config)
    assert response2 != "", "Servidor no respondiÃ³ a mensaje vÃ¡lido posterior"
    
    print("âœ… CASO 2 PASÃ“: Servidor rechaza tipo de objeto invÃ¡lido\n")


# =====================================================
# CASO 3: ID DE INSTANCIA INEXISTENTE
# =====================================================

def test_protocolo_caso3_id_inexistente(server, server_config):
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
    
    response = raw_socket_send(mensaje, server_config)
    print(f"Respuesta recibida: {response}")
    
    # Debe contener ERROR
    assert response == "ERROR|INSTANCE_NOT_FOUND", f"Esperaba ERROR|INSTANCE_NOT_FOUND, obtuve: {response}"
    print(f"âœ“ Respuesta contiene ERROR")
    
    # Verificar que el servidor sigue vivo
    mensaje_valido = "LIST|CREATE|0|\n"
    response2 = raw_socket_send(mensaje_valido, server_config)
    assert response2 != "", "Servidor no respondiÃ³ a mensaje vÃ¡lido posterior"
    
    print("âœ… CASO 3 PASÃ“: Servidor rechaza ID inexistente\n")


# =====================================================
# CASO 4: OPERACIÃ“N SOBRE ESTRUCTURA VACÃA
# =====================================================

def test_protocolo_caso4_estructura_vacia(server, server_config):
    """
    CASO 4: OperaciÃ³n sobre estructura vacÃ­a
    
    El servidor debe rechazar STACK|POP en un Stack vacÃ­o
    con ERROR EMPTY_STRUCTURE.
    """
    print("\n" + "="*60)
    print("TEST: PROTOCOLO CASO 4 - OPERACIÃ“N SOBRE ESTRUCTURA VACÃA")
    print("="*60)
    
    # Primero crear un Stack con ID Ãºnico
    crear_msg = "STACK|CREATE|4001|\n"
    print(f"Creando Stack...")
    response = raw_socket_send(crear_msg, server_config)
    print(f"Respuesta: {response}")
    assert "OK" in response, f"Error al crear Stack: {response}"

    # Intentar hacer POP en Stack vacÃ­o
    pop_msg = "STACK|POP|4001|\n"
    print(f"Intentando POP en Stack vacÃ­o...")
    response = raw_socket_send(pop_msg, server_config)
    print(f"Respuesta recibida: {response}")

    # Debe contener ERROR (puede ser EMPTY_STRUCTURE o similar)
    assert response == "ERROR|EMPTY_STRUCTURE", f"Esperaba ERROR|EMPTY_STRUCTURE, obtuve: {response}"
    print(f"âœ“ Respuesta contiene ERROR")

    # Verificar que el servidor sigue vivo
    mensaje_valido = "LIST|CREATE|4002|\n"
    response2 = raw_socket_send(mensaje_valido, server_config)
    assert response2 != "", "Servidor no respondiÃ³ a mensaje vÃ¡lido posterior"
    
    print("âœ… CASO 4 PASÃ“: Servidor rechaza operaciÃ³n en estructura vacÃ­a\n")


# =====================================================
# CASO 5: ÃNDICE FUERA DE RANGO
# =====================================================

def test_protocolo_caso5_indice_fuera_rango(server, server_config):
    """
    CASO 5: Ãndice fuera de rango
    
    El servidor debe rechazar LIST|GET|ID|100 en una lista con 3 elementos
    con ERROR OUT_OF_BOUNDS.
    """
    print("\n" + "="*60)
    print("TEST: PROTOCOLO CASO 5 - ÃNDICE FUERA DE RANGO")
    print("="*60)
    
    # Crear una List con ID Ãºnico
    crear_msg = "LIST|CREATE|5001|\n"
    print(f"Creando List...")
    response = raw_socket_send(crear_msg, server_config)
    print(f"Respuesta: {response}")
    assert "OK" in response, f"Error al crear List: {response}"

    # Insertar 3 elementos, como exige el enunciado oficial
    for i in range(3):
        insert_msg = f"LIST|APPEND|5001|{i}\n"
        response = raw_socket_send(insert_msg, server_config)
        print(f"Insertado elemento {i}")

    # Intentar acceder a Ã­ndice fuera de rango
    get_msg = "LIST|GET|5001|100\n"
    print(f"Intentando acceder a Ã­ndice 100 en List de tamaño 3...")
    response = raw_socket_send(get_msg, server_config)
    print(f"Respuesta recibida: {response}")
    
    # Debe contener ERROR
    assert response == "ERROR|OUT_OF_BOUNDS", f"Esperaba ERROR|OUT_OF_BOUNDS, obtuve: {response}"
    print(f"âœ“ Respuesta contiene ERROR")
    
    # Verificar que el servidor sigue vivo
    mensaje_valido = "LIST|CREATE|0|\n"
    response2 = raw_socket_send(mensaje_valido, server_config)
    assert response2 != "", "Servidor no respondiÃ³ a mensaje vÃ¡lido posterior"
    
    print("âœ… CASO 5 PASÃ“: Servidor rechaza Ã­ndice fuera de rango\n")


# =====================================================
# TEST ADICIONAL: SERVIDOR NO CRASHEA BAJO BOMBARDEO
# =====================================================

def test_protocolo_bombardeo_mensajes(server, server_config):
    """
    TEST ADICIONAL: Enviar mÃºltiples mensajes malformados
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
        response = raw_socket_send(msg, server_config)
        # Solo verificar que no cuelga, no importa la respuesta exacta
        assert response != "", f"Servidor no respondiÃ³ al mensaje {i}"
    
    # Verificar que el servidor sigue vivo con mensaje vÃ¡lido
    response = raw_socket_send("LIST|CREATE|0|\n", server_config)
    assert response.startswith("OK|") or response.startswith("ERROR|")
    
    print("âœ… BOMBARDEO COMPLETADO: Servidor resistiÃ³ todos los mensajes malformados\n")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
