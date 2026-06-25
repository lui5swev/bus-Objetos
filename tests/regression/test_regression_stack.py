from src.objects.stack import DynamicStack, EMPTY_STRUCTURE

from tests.regression.conftest import dispatch


def test_stack_push_first_value():
    stack = DynamicStack()
    stack.push("A")

    assert stack.peek() == "A"
    assert stack.is_empty() is False


def test_stack_lifo_with_multiple_values():
    stack = DynamicStack()
    for item in ["A", "B", "C"]:
        stack.push(item)

    assert stack.pop() == "C"
    assert stack.pop() == "B"
    assert stack.pop() == "A"


def test_stack_pop_empty_returns_official_error():
    stack = DynamicStack()

    assert stack.pop() == EMPTY_STRUCTURE


def test_stack_peek_does_not_remove_value():
    stack = DynamicStack()
    stack.push("A")

    assert stack.peek() == "A"
    assert stack.is_empty() is False
    assert stack.pop() == "A"


def test_stack_peek_empty_returns_official_error():
    stack = DynamicStack()

    assert stack.peek() == EMPTY_STRUCTURE


def test_stack_empty_state_transitions():
    stack = DynamicStack()

    assert stack.is_empty() is True
    stack.push("A")
    assert stack.is_empty() is False
    assert stack.pop() == "A"
    assert stack.is_empty() is True


def test_stack_lifecycle_through_dispatcher(dispatcher):
    assert dispatch(dispatcher, "stack", "create", "stack-life") == "OK"
    assert dispatch(dispatcher, "stack", "push", "stack-life", "10") == "OK"
    assert dispatch(dispatcher, "stack", "peek", "stack-life") == "10"
    assert dispatch(dispatcher, "stack", "pop", "stack-life") == "10"
    assert dispatch(dispatcher, "stack", "pop", "stack-life") == "EMPTY_STRUCTURE"
    assert dispatch(dispatcher, "stack", "destroy", "stack-life") == "OK"
    assert dispatch(dispatcher, "stack", "peek", "stack-life") == "INSTANCE_NOT_FOUND"
