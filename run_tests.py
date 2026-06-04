"""
Script de pruebas de integración para validar el flujo completo.
Ejecuta cliente y servidor juntos para verificar comunicación.
"""

import subprocess
import sys
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('IntegrationTests')


def run_test(name: str, timeout: int = 30) -> bool:
    """
    Ejecuta cliente directamente para validar comunicación con servidor.

    Args:
        name: Nombre de la prueba.
        timeout: Timeout para la prueba.

    Returns:
        True si la prueba pasó.
    """
    logger.info(f"--- {name} ---")

    # Código cliente
    client_code = '''
from src.client.bus_client import BusClient

client = BusClient('localhost', 9000)

# Conectar
if not client.connect():
    print("ERROR: No se pudo conectar al servidor")
    exit(1)

try:
    # Crear objetos
    list_id = client.list_create()
    stack_id = client.stack_create()
    tree_id = client.tree_create()

    # Operaciones List
    client.list_append(10)
    client.list_append(20)
    client.list_append(30)
    print(f"Lista ID: {list_id}")

    size = client.list_size()
    print(f"Tamaño: {size}")

    for i in range(3):
        val = client.list_get(i)
        print(f"Elemento {i}: {val}")

    # Operaciones Stack
    client.stack_push(1)
    client.stack_push(2)
    client.stack_push(3)

    top = client.stack_peek()
    print(f"Top: {top}")

    popped = client.stack_pop()
    print(f"Popped: {popped}")

    # Operaciones Tree
    client.tree_inorder()
    height = client.tree_height()
    print(f"Altura: {height}")

    # Operaciones de creación y eliminación
    client.list_remove(0)

    print("SUCCESS: Todas las operaciones completadas correctamente")
    exit(0)

finally:
    client.close()
'''

    # Ejecutar cliente
    client_script = [sys.executable, '-c', client_code]

    print("\n" + "="*80)
    print("OUTPUT DEL CLIENTE:")
    print("="*80)

    client_proc = subprocess.run(client_script, capture_output=True, text=True, timeout=timeout)

    print(client_proc.stdout)
    if client_proc.stderr:
        print(client_proc.stderr)

    print("="*80 + "\n")

    # Verificar resultados
    output = client_proc.stdout + client_proc.stderr
    if client_proc.returncode == 0 and "SUCCESS" in output.upper():
        print("\n" + "*" * 80)
        print("PRUEBA PASÓ: Flujo completo exitoso")
        print("*" * 80)
        return True
    else:
        print("\n" + "!" * 80)
        print("PRUEBA FALLÓ: Se detectaron errores")
        print("!" * 80)
        return False


if __name__ == '__main__':
    result = run_test("Integración: Cliente-Servidor")
    sys.exit(0 if result else 1)
