from src.server.dispatcher import Despachador
from src.server.object_server import ServidorObjetos
from tests.regression.conftest import dispatch, run_threads_concurrently


def test_concurrent_creation_with_distinct_ids():
    server = ServidorObjetos(max_objects=50)
    dispatcher = Despachador(server)
    results = {}

    def make_worker(index):
        def worker():
            results[index] = dispatch(dispatcher, "list", "create", f"list-{index}")

        return worker

    run_threads_concurrently([make_worker(index) for index in range(12)])

    assert set(results.values()) == {"OK"}
    assert len(server.registro) == 12


def test_concurrent_creation_competing_for_same_id():
    server = ServidorObjetos(max_objects=50)
    dispatcher = Despachador(server)
    results = []

    def worker():
        results.append(dispatch(dispatcher, "stack", "create", "same-id"))

    run_threads_concurrently([worker for _ in range(12)])

    assert results.count("OK") == 1
    assert results.count("SERVER_ERROR") == 11
    assert len(server.registro) == 1


def test_concurrent_operations_on_same_list_preserve_size():
    server = ServidorObjetos(max_objects=50)
    dispatcher = Despachador(server)
    assert dispatch(dispatcher, "list", "create", "shared-list") == "OK"

    def make_worker(index):
        def worker():
            for value in range(25):
                assert dispatch(dispatcher, "list", "append", "shared-list", f"{index}-{value}") == "OK"

        return worker

    run_threads_concurrently([make_worker(index) for index in range(8)])

    assert dispatch(dispatcher, "list", "size", "shared-list") == "200"


def test_concurrent_operations_on_same_stack_preserve_count():
    server = ServidorObjetos(max_objects=50)
    dispatcher = Despachador(server)
    assert dispatch(dispatcher, "stack", "create", "shared-stack") == "OK"

    def worker():
        for _ in range(20):
            assert dispatch(dispatcher, "stack", "push", "shared-stack", "X") == "OK"

    run_threads_concurrently([worker for _ in range(10)])

    popped = 0
    while dispatch(dispatcher, "stack", "pop", "shared-stack") != "EMPTY_STRUCTURE":
        popped += 1
    assert popped == 200


def test_concurrent_operations_on_same_tree_preserve_inorder():
    server = ServidorObjetos(max_objects=50)
    dispatcher = Despachador(server)
    assert dispatch(dispatcher, "tree", "create", "shared-tree") == "OK"

    def make_worker(start):
        def worker():
            for value in range(start, start + 10):
                assert dispatch(dispatcher, "tree", "insert", "shared-tree", str(value)) == "OK"

        return worker

    run_threads_concurrently([make_worker(start) for start in range(0, 100, 10)])

    expected = ",".join(str(value) for value in range(100))
    assert dispatch(dispatcher, "tree", "inorder", "shared-tree") == expected


def test_concurrent_operations_on_separate_instances_are_isolated():
    server = ServidorObjetos(max_objects=50)
    dispatcher = Despachador(server)
    for index in range(10):
        assert dispatch(dispatcher, "list", "create", f"isolated-{index}") == "OK"

    def make_worker(index):
        def worker():
            for _ in range(15):
                assert dispatch(dispatcher, "list", "append", f"isolated-{index}", "A") == "OK"

        return worker

    run_threads_concurrently([make_worker(index) for index in range(10)])

    for index in range(10):
        assert dispatch(dispatcher, "list", "size", f"isolated-{index}") == "15"
