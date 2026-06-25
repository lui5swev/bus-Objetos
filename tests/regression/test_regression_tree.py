import pytest

from src.objects.tree import ArbolBinarioBusqueda, ExcepcionValorDuplicado

from tests.regression.conftest import dispatch


def test_tree_insert_root():
    tree = ArbolBinarioBusqueda()
    tree.insertar(10)

    assert tree.raiz is not None
    assert tree.raiz.valor == 10


def test_tree_rejects_duplicate_values():
    tree = ArbolBinarioBusqueda()
    tree.insertar(10)

    with pytest.raises(ExcepcionValorDuplicado):
        tree.insertar(10)


def test_tree_multiple_levels_inorder_sorted():
    tree = ArbolBinarioBusqueda()
    values = [10, 5, 15, 3, 7, 12, 18]
    for value in values:
        tree.insertar(value)

    assert tree.inorden() == sorted(values)


def test_tree_search_existing_and_missing_values():
    tree = ArbolBinarioBusqueda()
    for value in [20, 10, 30]:
        tree.insertar(value)

    assert tree.buscar(20) is True
    assert tree.buscar(15) is False


def test_tree_delete_node_with_two_children():
    tree = ArbolBinarioBusqueda()
    for value in [10, 5, 15, 12, 18, 13]:
        tree.insertar(value)

    tree.eliminar(15)

    assert tree.buscar(15) is False
    assert tree.inorden() == [5, 10, 12, 13, 18]


def test_tree_height_for_balanced_shape():
    tree = ArbolBinarioBusqueda()
    for value in [10, 5, 15, 3, 7, 12, 18]:
        tree.insertar(value)

    assert tree.altura() == 3


def test_tree_lifecycle_through_dispatcher(dispatcher):
    assert dispatch(dispatcher, "tree", "create", "tree-life") == "OK"
    for value in ["50", "30", "70", "20", "40"]:
        assert dispatch(dispatcher, "tree", "insert", "tree-life", value) == "OK"
    assert dispatch(dispatcher, "tree", "search", "tree-life", "40") == "True"
    assert dispatch(dispatcher, "tree", "search", "tree-life", "99") == "False"
    assert dispatch(dispatcher, "tree", "inorder", "tree-life") == "20,30,40,50,70"
    assert dispatch(dispatcher, "tree", "height", "tree-life") == "3"
    assert dispatch(dispatcher, "tree", "delete", "tree-life", "30") == "OK"
    assert dispatch(dispatcher, "tree", "search", "tree-life", "30") == "False"
    assert dispatch(dispatcher, "tree", "destroy", "tree-life") == "OK"
