from tests.regression.conftest import dispatch


def test_dispatcher_rejects_invalid_object_on_create(dispatcher):
    assert dispatch(dispatcher, "queue", "create", "q1") == "INVALID_OBJECT"


def test_dispatcher_rejects_invalid_operation(dispatcher):
    assert dispatch(dispatcher, "list", "create", "list-invalid-op") == "OK"

    assert dispatch(dispatcher, "list", "reverse", "list-invalid-op") == "INVALID_OPERATION"


def test_dispatcher_rejects_missing_instance(dispatcher):
    assert dispatch(dispatcher, "stack", "pop", "ghost") == "INSTANCE_NOT_FOUND"


def test_dispatcher_rejects_invalid_data(dispatcher):
    assert dispatch(dispatcher, "list", "create", "list-invalid-data") == "OK"

    assert dispatch(dispatcher, "list", "get", "list-invalid-data", "not-an-index") == "INVALID_OPERATION"


def test_dispatcher_routes_list_operations(dispatcher):
    assert dispatch(dispatcher, "list", "create", "list-route") == "OK"
    assert dispatch(dispatcher, "list", "append", "list-route", "A") == "OK"
    assert dispatch(dispatcher, "list", "insert", "list-route", "B") == "OK"
    assert dispatch(dispatcher, "list", "get", "list-route", "0") == "A"
    assert dispatch(dispatcher, "list", "contains", "list-route", "B") == "True"
    assert dispatch(dispatcher, "list", "remove", "list-route", "0") == "OK"
    assert dispatch(dispatcher, "list", "size", "list-route") == "1"


def test_dispatcher_routes_stack_operations(dispatcher):
    assert dispatch(dispatcher, "stack", "create", "stack-route") == "OK"
    assert dispatch(dispatcher, "stack", "push", "stack-route", "A") == "OK"
    assert dispatch(dispatcher, "stack", "peek", "stack-route") == "A"
    assert dispatch(dispatcher, "stack", "pop", "stack-route") == "A"
    assert dispatch(dispatcher, "stack", "isempty", "stack-route") == "True"


def test_dispatcher_routes_tree_operations(dispatcher):
    assert dispatch(dispatcher, "tree", "create", "tree-route") == "OK"
    for value in ["5", "3", "8"]:
        assert dispatch(dispatcher, "tree", "insert", "tree-route", value) == "OK"

    assert dispatch(dispatcher, "tree", "search", "tree-route", "3") == "True"
    assert dispatch(dispatcher, "tree", "inorder", "tree-route") == "3,5,8"
    assert dispatch(dispatcher, "tree", "height", "tree-route") == "2"
    assert dispatch(dispatcher, "tree", "delete", "tree-route", "3") == "OK"
    assert dispatch(dispatcher, "tree", "search", "tree-route", "3") == "False"
