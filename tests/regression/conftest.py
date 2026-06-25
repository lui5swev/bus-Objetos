import threading
from typing import Callable, List

import pytest

from src.server.dispatcher import Despachador
from src.server.object_server import ServidorObjetos


@pytest.fixture
def object_server() -> ServidorObjetos:
    return ServidorObjetos(max_objects=1000)


@pytest.fixture
def dispatcher(object_server: ServidorObjetos) -> Despachador:
    return Despachador(object_server)


def dispatch(dispatcher: Despachador, obj: str, op: str, req_id: str, data: str = "") -> str:
    response = dispatcher.procesar_comando(
        {"object": obj, "operation": op, "id": req_id, "data": data}
    )
    return response["data"]


def run_threads_concurrently(workers: List[Callable[[], None]], timeout: float = 5.0) -> None:
    barrier = threading.Barrier(len(workers))
    errors = []

    def guarded(worker: Callable[[], None]) -> None:
        try:
            barrier.wait(timeout=timeout)
            worker()
        except Exception as exc:  # pytest reports the original failure after join.
            errors.append(exc)

    threads = [threading.Thread(target=guarded, args=(worker,)) for worker in workers]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=timeout)

    alive = [thread.name for thread in threads if thread.is_alive()]
    assert not alive, f"Threads did not finish before timeout: {alive}"
    assert not errors, [repr(error) for error in errors]
