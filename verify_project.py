"""
Script de verificacion completa del proyecto Bus de Objetos.
Valida todos los componentes, importaciones y funcionalidad.
"""
import sys

def check(component, success=True):
    status = "OK" if success else "FAIL"
    print(f"  [{status}] {component}")
    return success

print("=" * 60)
print("VERIFICACION COMPLETA DEL BUS DE OBJETOS")
print("=" * 60)

all_ok = True

# =====================================================
# 1. IMPORTACIONES
# =====================================================
print("\n--- 1. Importaciones de modulos ---")

try:
    from src.objects.list import DoublyLinkedList
    check("src.objects.list", True)
except Exception as e:
    check(f"src.objects.list: {e}", False)
    all_ok = False

try:
    from src.objects.stack import DynamicStack, EMPTY_STRUCTURE
    check("src.objects.stack", True)
except Exception as e:
    check(f"src.objects.stack: {e}", False)
    all_ok = False

try:
    from src.objects.tree import ArbolBinarioBusqueda, ExcepcionValorDuplicado, ExcepcionValorNoEncontrado
    check("src.objects.tree", True)
except Exception as e:
    check(f"src.objects.tree: {e}", False)
    all_ok = False

try:
    from src.protocol.serializer import Serializer
    check("src.protocol.serializer", True)
except Exception as e:
    check(f"src.protocol.serializer: {e}", False)
    all_ok = False

try:
    from src.server.object_server import ServidorObjetos
    check("src.server.object_server", True)
except Exception as e:
    check(f"src.server.object_server: {e}", False)
    all_ok = False

try:
    from src.server.dispatcher import Despachador
    check("src.server.dispatcher", True)
except Exception as e:
    check(f"src.server.dispatcher: {e}", False)
    all_ok = False

try:
    from src.server.bus_server import BusServer
    check("src.server.bus_server (Etapa 4)", True)
except Exception as e:
    check(f"src.server.bus_server: {e}", False)
    all_ok = False

try:
    from src.client.bus_client import BusClient, BusClientError
    check("src.client.bus_client (Etapa 4)", True)
except Exception as e:
    check(f"src.client.bus_client: {e}", False)
    all_ok = False

# =====================================================
# 2. ESTRUCTURAS DE DATOS (Etapa 1-2)
# =====================================================
print("\n--- 2. Estructuras de datos ---")

# List
try:
    lst = DoublyLinkedList()
    lst.append("test")
    lst.append(42)
    assert lst.get_size() == 2
    assert lst.get(0) == "test"
    assert lst.contains(42)
    assert not lst.contains(99)
    lst.remove(0)
    assert lst.get_size() == 1
    assert lst.get(0) == 42
    check("DoublyLinkedList: append, get, size, contains, remove", True)
except Exception as e:
    check(f"DoublyLinkedList: {e}", False)
    all_ok = False

# Stack
try:
    stack = DynamicStack()
    stack.push(10)
    stack.push(20)
    assert stack.peek() == 20
    assert stack.pop() == 20
    assert stack.pop() == 10
    assert stack.is_empty()
    assert stack.pop() == EMPTY_STRUCTURE
    check("DynamicStack: push, pop, peek, is_empty (LIFO)", True)
except Exception as e:
    check(f"DynamicStack: {e}", False)
    all_ok = False

# Tree
try:
    tree = ArbolBinarioBusqueda()
    tree.insertar(5)
    tree.insertar(3)
    tree.insertar(8)
    tree.insertar(1)
    tree.insertar(4)
    assert tree.buscar(4) == True
    assert tree.buscar(9) == False
    inorder = tree.inorden()
    assert inorder == [1, 3, 4, 5, 8]
    assert tree.altura() >= 2
    check(f"ArbolBinarioBusqueda: insertar, buscar, inorden, altura ({len(inorder)} nodos)", True)
except Exception as e:
    check(f"ArbolBinarioBusqueda: {e}", False)
    all_ok = False

# =====================================================
# 3. SERIALIZER (Etapa 1-3)
# =====================================================
print("\n--- 3. Protocolo Serializer ---")

try:
    ser = Serializer()
    # Deserialize valido
    r = ser.deserialize("LIST|CREATE|1|\n")
    assert r == {"object": "LIST", "operation": "CREATE", "id": "1", "data": ""}
    check("deserialize: mensaje valido", True)

    # Deserialize invalido
    r = ser.deserialize("LISTCREATE0\n")
    assert r == -1
    check("deserialize: rechaza mensaje sin separadores", True)

    # Serialize OK
    msg = ser.serialize({"object": "list", "operation": "create", "id": "1", "data": "OK"})
    assert msg == "OK|1\n"
    check("serialize: respuesta OK", True)

    # Serialize ERROR
    msg = ser.serialize({"object": "list", "operation": "get", "id": "99", "data": "INSTANCE_NOT_FOUND"})
    assert msg == "ERROR|INSTANCE_NOT_FOUND\n"
    check("serialize: respuesta ERROR", True)
except Exception as e:
    check(f"Serializer: {e}", False)
    all_ok = False

# =====================================================
# 4. DISPATCHER + OBJECT SERVER (Etapa 2-3)
# =====================================================
print("\n--- 4. Dispatcher + ObjectServer ---")

try:
    obj_server = ServidorObjetos()
    disp = Despachador(obj_server)

    # Crear
    for tipo, oid in [("list", "l1"), ("stack", "s1"), ("tree", "t1")]:
        cmd = {"object": tipo, "operation": "create", "id": oid, "data": ""}
        resp = disp.procesar_comando(cmd)
        assert resp["data"] == "OK", f"Create {tipo}: {resp['data']}"
    check("crear 3 tipos de objetos", True)

    # List: append + size
    disp.procesar_comando({"object": "list", "operation": "append", "id": "l1", "data": "A"})
    disp.procesar_comando({"object": "list", "operation": "append", "id": "l1", "data": "B"})
    r = disp.procesar_comando({"object": "list", "operation": "size", "id": "l1", "data": ""})
    assert r["data"] == "2"
    r = disp.procesar_comando({"object": "list", "operation": "get", "id": "l1", "data": "0"})
    assert r["data"] == "A"
    r = disp.procesar_comando({"object": "list", "operation": "remove", "id": "l1", "data": "0"})
    assert r["data"] == "OK"
    r = disp.procesar_comando({"object": "list", "operation": "contains", "id": "l1", "data": "B"})
    assert r["data"] == "True"
    check("List: append, get, remove, size, contains", True)

    # Stack: push + pop + peek + isempty
    disp.procesar_comando({"object": "stack", "operation": "push", "id": "s1", "data": "100"})
    r = disp.procesar_comando({"object": "stack", "operation": "peek", "id": "s1", "data": ""})
    assert r["data"] == "100", f"peek esperaba '100', obtuvo '{r['data']}'"
    r = disp.procesar_comando({"object": "stack", "operation": "pop", "id": "s1", "data": ""})
    assert r["data"] == "100", f"pop esperaba '100', obtuvo '{r['data']}'"
    r = disp.procesar_comando({"object": "stack", "operation": "isempty", "id": "s1", "data": ""})
    assert r["data"] == "True"
    check("Stack: push, pop, peek, isempty", True)

    # Tree: insert + search + inorder + height
    for v in [50, 30, 70, 20, 40]:
        disp.procesar_comando({"object": "tree", "operation": "insert", "id": "t1", "data": str(v)})
    r = disp.procesar_comando({"object": "tree", "operation": "search", "id": "t1", "data": "40"})
    assert r["data"] == "True"
    r = disp.procesar_comando({"object": "tree", "operation": "search", "id": "t1", "data": "99"})
    assert r["data"] == "False"
    r = disp.procesar_comando({"object": "tree", "operation": "inorder", "id": "t1", "data": ""})
    assert r["data"] == "20,30,40,50,70"
    r = disp.procesar_comando({"object": "tree", "operation": "height", "id": "t1", "data": ""})
    assert r["data"] == "3"
    check("Tree: insert, search, inorder, height (BST)", True)

    # Manejo de errores
    r = disp.procesar_comando({"object": "list", "operation": "get", "id": "l999", "data": "0"})
    assert r["data"] == "INSTANCE_NOT_FOUND"
    check("Error: ID inexistente -> INSTANCE_NOT_FOUND", True)

    r = disp.procesar_comando({"object": "stack", "operation": "pop", "id": "s1", "data": ""})
    assert r["data"] == "EMPTY_STRUCTURE"
    check("Error: pop en pila vacia -> EMPTY_STRUCTURE", True)

    r = disp.procesar_comando({"object": "list", "operation": "get", "id": "l1", "data": "100"})
    assert r["data"] == "OUT_OF_BOUNDS"
    check("Error: indice fuera rango -> OUT_OF_BOUNDS", True)

    r = disp.procesar_comando({"object": "queue", "operation": "create", "id": "q1", "data": ""})
    assert r["data"] == "INVALID_OBJECT"
    check("Error: tipo objeto invalido -> INVALID_OBJECT", True)

except Exception as e:
    check(f"Dispatcher/ObjectServer: {e}", False)
    all_ok = False
    import traceback
    traceback.print_exc()

# =====================================================
# 5. SERVIDOR TCP + CLIENTE TCP (Etapa 4)
# =====================================================
print("\n--- 5. Servidor TCP + Cliente TCP (integrados) ---")

import threading
import time
import socket

server_ok = True
try:
    # Iniciar servidor en puerto dinamico para no interferir
    test_port = 18888
    server = BusServer(host='localhost', port=test_port, max_objects=100)
    server_thread = threading.Thread(target=server.start, daemon=True)
    server_thread.start()
    time.sleep(0.5)

    # Conectar cliente
    client = BusClient(host='localhost', port=test_port)
    assert client.connect(), "No se pudo conectar al servidor"
    check("conexion TCP cliente-servidor", True)

    # Flujo completo: crear objetos y operar
    list_id = client.list_create()
    assert list_id is not None, "list_create retorno None"
    check(f"list_create() -> ID={list_id}", True)

    assert client.list_insert(list_id, 100), "list_insert fallo"
    assert client.list_insert(list_id, 200), "list_insert 2 fallo"
    check("list_insert x2", True)

    val = client.list_get(list_id, 1)
    assert val == 200, f"list_get esperaba 200, obtuvo {val}"
    check("list_get", True)

    size = client.list_size(list_id)
    assert size == 2, f"list_size esperaba 2, obtuvo {size}"
    check("list_size", True)

    # Stack
    stack_id = client.stack_create()
    assert stack_id is not None
    client.stack_push(stack_id, 10)
    client.stack_push(stack_id, 20)
    val = client.stack_pop(stack_id)
    assert val == 20.0, f"stack_pop esperaba 20, obtuvo {val}"
    empty = client.stack_is_empty(stack_id)
    assert not empty, "Stack no deberia estar vacio"
    check("stack: push/pop/is_empty (LIFO)", True)

    # Tree
    tree_id = client.tree_create()
    assert tree_id is not None
    client.tree_insert(tree_id, 50)
    client.tree_insert(tree_id, 25)
    client.tree_insert(tree_id, 75)
    found = client.tree_search(tree_id, 25)
    assert found == True
    not_found = client.tree_search(tree_id, 999)
    assert not_found == False
    inorder = client.tree_inorder(tree_id)
    assert inorder == "25,50,75", f"inorder: {inorder}"
    check("tree: insert/search/inorder (BST)", True)

    # Multi-instancia (aislamiento)
    list2_id = client.list_create()
    client.list_insert(list2_id, 999)
    val1 = client.list_get(list_id, 0)
    val2 = client.list_get(list2_id, 0)
    assert val1 == 100, f"Aislamiento fallo: List1[0]={val1}"
    assert val2 == 999, f"Aislamiento fallo: List2[0]={val2}"
    check("multi-instancia: aislamiento entre objetos", True)

    client.close()

    # Detener servidor
    server.stop()

except Exception as e:
    check(f"Servidor TCP: {e}", False)
    all_ok = False
    import traceback
    traceback.print_exc()
    try:
        server.stop()
    except:
        pass

# =====================================================
# 6. RESUMEN
# =====================================================
print("\n" + "=" * 60)
print("RESUMEN DE VERIFICACION")
print("=" * 60)

if all_ok:
    print("TODAS LAS VERIFICACIONES PASARON CORRECTAMENTE.")
    print("El proyecto esta funcionando como se espera.")
    sys.exit(0)
else:
    print("ALGUNAS VERIFICACIONES FALLARON.")
    print("Revisar los mensajes anteriores para detalles.")
    sys.exit(1)
