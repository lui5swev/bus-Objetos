import threading
from typing import Callable, List

from src.server.dispatcher import Despachador
from src.server.object_server import ServidorObjetos


def _dispatch(dispatcher: Despachador, obj: str, op: str, req_id: str, data: str = "") -> str:
    response = dispatcher.procesar_comando(
        {"object": obj, "operation": op, "id": req_id, "data": data}
    )
    return response["data"]


def _run_concurrent(workers: List[Callable[[], None]], timeout: float = 10.0) -> None:
    barrier = threading.Barrier(len(workers))
    errors = []

    def guarded(worker: Callable[[], None]) -> None:
        try:
            barrier.wait(timeout=timeout)
            worker()
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=guarded, args=(worker,)) for worker in workers]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=timeout)

    alive = [thread.name for thread in threads if thread.is_alive()]
    assert not alive, f"Threads still alive after timeout: {alive}"
    assert not errors, [repr(error) for error in errors]


class TestConcurrenciaSistema:
    """
    Pruebas de concurrencia sin servidor TCP.

    Cada caso sincroniza el inicio de los hilos con Barrier, propaga fallos de
    trabajadores al hilo principal, usa join con timeout y valida invariantes
    finales sobre el estado compartido.
    """

    def setup_method(self):
        self.servidor = ServidorObjetos(max_objects=1000)
        self.despachador = Despachador(self.servidor)

    def test_conc_01_creacion_masiva_competitiva(self):
        respuestas: List[str] = []

        def worker():
            respuestas.append(_dispatch(self.despachador, "list", "create", "obj_compartido"))

        _run_concurrent([worker for _ in range(15)])

        assert respuestas.count("OK") == 1
        assert respuestas.count("SERVER_ERROR") == 14
        assert len(self.servidor.registro) == 1

    def test_conc_02_escritura_concurrente_misma_lista(self):
        assert _dispatch(self.despachador, "list", "create", "lista_conc") == "OK"
        inserciones_por_hilo = 50

        def make_worker(worker_id: int):
            def worker():
                for value in range(inserciones_por_hilo):
                    result = _dispatch(
                        self.despachador,
                        "list",
                        "append",
                        "lista_conc",
                        f"{worker_id}-{value}",
                    )
                    assert result == "OK"

            return worker

        _run_concurrent([make_worker(index) for index in range(12)])

        total_esperado = 12 * inserciones_por_hilo
        assert _dispatch(self.despachador, "list", "size", "lista_conc") == str(total_esperado)

    def test_conc_03_apilado_concurrente_misma_pila(self):
        assert _dispatch(self.despachador, "stack", "create", "pila_conc") == "OK"
        push_por_hilo = 40

        def worker():
            for _ in range(push_por_hilo):
                assert _dispatch(self.despachador, "stack", "push", "pila_conc", "X") == "OK"

        _run_concurrent([worker for _ in range(10)])

        elementos_contados = 0
        while _dispatch(self.despachador, "stack", "pop", "pila_conc") != "EMPTY_STRUCTURE":
            elementos_contados += 1

        assert elementos_contados == 10 * push_por_hilo

    def test_conc_04_insercion_concurrente_arbol(self):
        assert _dispatch(self.despachador, "tree", "create", "arbol_conc") == "OK"

        def make_worker(start: int):
            def worker():
                for value in range(start, start + 10):
                    assert _dispatch(self.despachador, "tree", "insert", "arbol_conc", str(value)) == "OK"

            return worker

        _run_concurrent([make_worker(start) for start in range(0, 100, 10)])

        response = _dispatch(self.despachador, "tree", "inorder", "arbol_conc")
        valores_obtenidos = [int(value) for value in response.split(",")]
        assert valores_obtenidos == list(range(100))

    def test_conc_05_aislamiento_operaciones_independientes(self):
        for index in range(10):
            assert _dispatch(self.despachador, "list", "create", f"indep_{index}") == "OK"

        def make_worker(index: int):
            def worker():
                for _ in range(20):
                    assert _dispatch(self.despachador, "list", "append", f"indep_{index}", "A") == "OK"

            return worker

        _run_concurrent([make_worker(index) for index in range(10)])

        for index in range(10):
            assert _dispatch(self.despachador, "list", "size", f"indep_{index}") == "20"
