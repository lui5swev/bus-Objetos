"""
Pruebas End-to-End del Bus de Objetos
Etapa 4: Pruebas de Sistema

4 flujos completos:
1. List Completo
2. Stack LIFO
3. Tree BST
4. Multi-instancia con aislamiento
"""

import pytest
from src.client.bus_client import BusClient, BusClientError



@pytest.fixture
def client(server, server_config):
    """Crea un cliente conectado para cada test."""
    client = BusClient(host=server_config["host"], port=server_config["port"])
    client.connect()
    yield client
    client.close()


# =====================================================
# FLUJO 1: LIST COMPLETO
# =====================================================

def test_flujo1_list_completo(client):
    """
    FLUJO 1: Operaciones completas en List
    
    Pasos:
    1. Crear instancia de List
    2. Insertar 5 valores (0,1,2,3,4)
    3. Obtener los 5 valores y verificar
    4. Remover 2 elementos
    5. Verificar tamaño final = 3
    """
    print("\n" + "="*60)
    print("TEST: FLUJO 1 - LIST COMPLETO")
    print("="*60)
    
    # Step 1: Crear List
    list_id = client.list_create()
    assert list_id is not None
    print(f"✓ List creada con ID: {list_id}")
    
    # Step 2: Insertar 5 valores
    valores_insertados = [0, 1, 2, 3, 4]
    for val in valores_insertados:
        success = client.list_insert(list_id, val)
        assert success, f"Error al insertar {val}"
    print(f"✓ Insertados 5 valores: {valores_insertados}")
    
    # Step 3: Get 5 valores y verificar
    for i, expected in enumerate(valores_insertados):
        result = client.list_get(list_id, i)
        assert result == expected, f"En índice {i} esperaba {expected}, obtuve {result}"
    print(f"✓ Verificados todos los valores insertados")
    
    # Step 4: Remove 2 elementos
    success = client.list_remove(list_id, 0)
    assert success
    print(f"✓ Eliminado elemento en índice 0")
    
    success = client.list_remove(list_id, 0)
    assert success
    print(f"✓ Eliminado elemento en índice 0 (segunda vez)")
    
    # Step 5: Verificar tamaño = 3
    size = client.list_size(list_id)
    assert size == 3, f"Esperaba tamaño 3, obtuve {size}"
    print(f"✓ Tamaño final verificado: {size}")
    
    # Verificar valores restantes
    remaining = [client.list_get(list_id, i) for i in range(size)]
    assert remaining == [2, 3, 4], f"Valores restantes incorrectos: {remaining}"
    print(f"✓ Valores restantes correctos: {remaining}")
    
    print("✅ FLUJO 1 COMPLETADO EXITOSAMENTE\n")


# =====================================================
# FLUJO 2: STACK LIFO
# =====================================================

def test_flujo2_stack_lifo(client):
    """
    FLUJO 2: Stack con comportamiento LIFO
    
    Pasos:
    1. Crear instancia de Stack
    2. Push de 3 valores (10, 20, 30)
    3. Pop 3 veces verificando orden inverso (30, 20, 10)
    4. Verificar que Stack queda vacío
    """
    print("\n" + "="*60)
    print("TEST: FLUJO 2 - STACK LIFO")
    print("="*60)
    
    # Step 1: Crear Stack
    stack_id = client.stack_create()
    assert stack_id is not None
    print(f"✓ Stack creado con ID: {stack_id}")
    
    # Step 2: Push 3 valores
    valores = [10, 20, 30]
    for val in valores:
        success = client.stack_push(stack_id, val)
        assert success
    print(f"✓ Apilados 3 valores: {valores}")
    
    # Step 3: Pop 3 veces verificando orden LIFO
    orden_esperado = [30, 20, 10]  # LIFO: último entra, primero sale
    for expected in orden_esperado:
        result = client.stack_pop(stack_id)
        assert result == expected, f"Esperaba {expected}, obtuve {result}"
        print(f"✓ Pop exitoso: {result} (esperado: {expected})")
    
    print(f"✓ Orden LIFO verificado correctamente")
    
    # Step 4: Verificar que Stack queda vacío
    is_empty = client.stack_is_empty(stack_id)
    assert is_empty, "Stack no está vacío después de 3 pops"
    print(f"✓ Stack está vacío después de sacar todos los elementos")
    
    print("✅ FLUJO 2 COMPLETADO EXITOSAMENTE\n")


# =====================================================
# FLUJO 3: TREE BST
# =====================================================

def test_flujo3_tree_bst(client):
    """
    FLUJO 3: Árbol Binario de Búsqueda (BST)
    
    Pasos:
    1. Crear instancia de Tree
    2. Insertar valores (5, 3, 8, 1, 4)
    3. Buscar valores existentes (4) → TRUE
    4. Buscar valores no existentes (9) → FALSE
    5. Obtener recorrido in-order y verificar orden
    """
    print("\n" + "="*60)
    print("TEST: FLUJO 3 - TREE BST")
    print("="*60)
    
    # Step 1: Crear Tree
    tree_id = client.tree_create()
    assert tree_id is not None
    print(f"✓ Tree creado con ID: {tree_id}")
    
    # Step 2: Insertar valores
    valores_insertar = [5, 3, 8, 1, 4]
    for val in valores_insertar:
        success = client.tree_insert(tree_id, val)
        assert success, f"Error al insertar {val}"
    print(f"✓ Insertados valores: {valores_insertar}")
    
    # Step 3: Buscar valores existentes
    existe = client.tree_search(tree_id, 4)
    assert existe == True, f"Esperaba encontrar 4, búsqueda falló"
    print(f"✓ Búsqueda(4) = TRUE (valor existe)")
    
    existe = client.tree_search(tree_id, 1)
    assert existe == True, f"Esperaba encontrar 1, búsqueda falló"
    print(f"✓ Búsqueda(1) = TRUE (valor existe)")
    
    # Step 4: Buscar valores no existentes
    existe = client.tree_search(tree_id, 9)
    assert existe == False, f"Esperaba NO encontrar 9, búsqueda retornó TRUE"
    print(f"✓ Búsqueda(9) = FALSE (valor no existe)")
    
    existe = client.tree_search(tree_id, 100)
    assert existe == False, f"Esperaba NO encontrar 100, búsqueda retornó TRUE"
    print(f"✓ Búsqueda(100) = FALSE (valor no existe)")
    
    # Step 5: Obtener in-order
    inorder = client.tree_inorder(tree_id)
    print(f"  In-order result: {inorder}")
    # Esperamos algo como "1,3,4,5,8"
    assert inorder is not None, "In-order retornó None"
    print(f"✓ Recorrido in-order: {inorder}")
    
    # Verificar altura
    height = client.tree_height(tree_id)
    assert inorder == "1,3,4,5,8", f"In-order esperado 1,3,4,5,8; obtenido {inorder}"
    assert height == 3, f"Altura esperada 3; obtenida {height}"
    print(f"✓ Altura del árbol: {height}")
    
    print("✅ FLUJO 3 COMPLETADO EXITOSAMENTE\n")


# =====================================================
# FLUJO 4: MULTI-INSTANCIA CON AISLAMIENTO
# =====================================================

def test_flujo4_multi_instancia(client):
    """
    FLUJO 4: Crear múltiples instancias y verificar aislamiento
    
    Pasos:
    1. Crear List1 e insertar 10
    2. Crear List2 e insertar 20
    3. Crear Stack1 e insertar 30
    4. Verificar aislamiento: List1[0]=10, List2[0]=20
    5. Verificar que no hay interferencia entre instancias
    """
    print("\n" + "="*60)
    print("TEST: FLUJO 4 - MULTI-INSTANCIA CON AISLAMIENTO")
    print("="*60)
    
    # Step 1: Crear List1 e insertar 10
    list1_id = client.list_create()
    assert list1_id is not None
    success = client.list_insert(list1_id, 10)
    assert success
    print(f"✓ List1 (ID={list1_id}) creada e insertado valor 10")
    
    # Step 2: Crear List2 e insertar 20
    list2_id = client.list_create()
    assert list2_id is not None
    success = client.list_insert(list2_id, 20)
    assert success
    print(f"✓ List2 (ID={list2_id}) creada e insertado valor 20")
    
    # Step 3: Crear Stack1 e insertar 30
    stack1_id = client.stack_create()
    assert stack1_id is not None
    success = client.stack_push(stack1_id, 30)
    assert success
    print(f"✓ Stack1 (ID={stack1_id}) creado e insertado valor 30")
    
    # Step 4: Verificar aislamiento
    val_list1 = client.list_get(list1_id, 0)
    val_list2 = client.list_get(list2_id, 0)
    val_stack1 = client.stack_peek(stack1_id)
    
    assert val_list1 == 10, f"List1[0] esperaba 10, obtuve {val_list1}"
    assert val_list2 == 20, f"List2[0] esperaba 20, obtuve {val_list2}"
    assert val_stack1 == 30, f"Stack1 top esperaba 30, obtuve {val_stack1}"
    
    print(f"✓ Aislamiento verificado:")
    print(f"  - List1[0] = {val_list1} ✓")
    print(f"  - List2[0] = {val_list2} ✓")
    print(f"  - Stack1 top = {val_stack1} ✓")
    
    # Step 5: Verificar tamaños independientes
    size_list1 = client.list_size(list1_id)
    size_list2 = client.list_size(list2_id)
    
    assert size_list1 == 1, f"List1 tamaño esperado 1, obtuve {size_list1}"
    assert size_list2 == 1, f"List2 tamaño esperado 1, obtuve {size_list2}"
    
    print(f"✓ Tamaños independientes:")
    print(f"  - List1 size = {size_list1}")
    print(f"  - List2 size = {size_list2}")
    
    print("✅ FLUJO 4 COMPLETADO EXITOSAMENTE\n")


def test_flujo5_operaciones_rf_pendientes(client):
    """
    Cubre DESTROY, CONTAINS, CLEAR y TREE DELETE.
    """
    list_id = client.list_create()
    assert list_id is not None
    assert client.list_insert(list_id, 42)
    assert client.list_insert(list_id, 99)
    assert client.list_contains(list_id, 42) is True
    assert client.list_contains(list_id, 777) is False
    assert client.list_clear(list_id)
    assert client.list_size(list_id) == 0
    assert client.list_destroy(list_id)
    assert client.list_get(list_id, 0) is None

    tree_id = client.tree_create()
    assert tree_id is not None
    for value in [5, 3, 8, 1, 4]:
        assert client.tree_insert(tree_id, value)
    assert client.tree_delete(tree_id, 3)
    assert client.tree_search(tree_id, 3) is False
    assert client.tree_inorder(tree_id) == "1,4,5,8"
    assert client.tree_destroy(tree_id)


# =====================================================
# RESUMEN DE TESTS
# =====================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
