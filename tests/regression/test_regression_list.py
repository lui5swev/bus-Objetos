from src.objects.list import DoublyLinkedList, OUT_OF_BOUNDS

from tests.regression.conftest import dispatch


def test_list_append_first_value():
    values = DoublyLinkedList()
    values.append("Data1")

    assert values.get_size() == 1
    assert values.get(0) == "Data1"


def test_list_append_multiple_values_preserves_order():
    values = DoublyLinkedList()
    values.append("Data1")
    values.append("Data2")

    assert values.get_size() == 2
    assert values.get(0) == "Data1"
    assert values.get(1) == "Data2"


def test_list_get_valid_boundaries():
    values = DoublyLinkedList()
    values.append("A")
    values.append("B")

    assert values.get(0) == "A"
    assert values.get(values.get_size() - 1) == "B"


def test_list_get_rejects_out_of_bounds_indexes():
    values = DoublyLinkedList()
    values.append("A")

    assert values.get(-1) == OUT_OF_BOUNDS
    assert values.get(1) == OUT_OF_BOUNDS


def test_list_remove_head_and_middle_keeps_links_consistent():
    values = DoublyLinkedList()
    for item in ["A", "B", "C", "D"]:
        values.append(item)

    assert values.remove(0) == "A"
    assert values.remove(1) == "C"
    assert values.get_size() == 2
    assert values.get(0) == "B"
    assert values.get(1) == "D"


def test_list_size_and_contains():
    values = DoublyLinkedList()
    for item in ["A", "B", "C"]:
        values.append(item)

    assert values.get_size() == 3
    assert values.contains("A") is True
    assert values.contains("Z") is False


def test_list_lifecycle_and_clear_through_dispatcher(dispatcher):
    assert dispatch(dispatcher, "list", "create", "list-life") == "OK"
    assert dispatch(dispatcher, "list", "append", "list-life", "A") == "OK"
    assert dispatch(dispatcher, "list", "insert", "list-life", "B") == "OK"
    assert dispatch(dispatcher, "list", "size", "list-life") == "2"
    assert dispatch(dispatcher, "list", "contains", "list-life", "B") == "True"
    assert dispatch(dispatcher, "list", "clear", "list-life") == "OK"
    assert dispatch(dispatcher, "list", "size", "list-life") == "0"
    assert dispatch(dispatcher, "list", "destroy", "list-life") == "OK"
    assert dispatch(dispatcher, "list", "get", "list-life", "0") == "INSTANCE_NOT_FOUND"
