import os
import time
import threading

import pytest

from src.server.bus_server import BusServer


def pytest_addoption(parser):
    parser.addoption(
        "--external-server",
        action="store_true",
        default=False,
        help="Ejecuta las pruebas contra un servidor TCP ya iniciado.",
    )
    parser.addoption("--host", action="store", default=os.getenv("BUS_HOST", "localhost"))
    parser.addoption("--port", action="store", default=os.getenv("BUS_PORT", "8888"))


@pytest.fixture(scope="session")
def server_config(request):
    return {
        "host": request.config.getoption("--host"),
        "port": int(request.config.getoption("--port")),
        "external": request.config.getoption("--external-server")
        or os.getenv("BUS_EXTERNAL_SERVER", "").lower() in {"1", "true", "yes"},
    }


@pytest.fixture(scope="session")
def server(server_config):
    if server_config["external"]:
        yield None
        return

    bus_server = BusServer(
        host=server_config["host"],
        port=server_config["port"],
        max_objects=1000,
    )
    server_thread = threading.Thread(target=bus_server.start, daemon=True)
    server_thread.start()
    time.sleep(1)

    yield bus_server

    bus_server.stop()
