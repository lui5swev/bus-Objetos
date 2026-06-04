"""
Ejecutor de pruebas del sistema para Etapa 4.

Ejecuta las suites end-to-end, protocolo y rendimiento, y muestra un resumen
tabular en consola.
"""

import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

try:
    from tabulate import tabulate
except ImportError:
    tabulate = None


class SystemTestRunner:
    def __init__(self) -> None:
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.project_root = Path(__file__).parent.parent.parent

    def run_tests(self, test_file: str, test_type: str) -> bool:
        print("\n" + "=" * 70)
        print(f"Ejecutando: {test_type.upper()}")
        print(f"Archivo: {test_file}")
        print("=" * 70 + "\n")

        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", test_file, "-v", "-s", "--tb=short"],
                cwd=str(self.project_root),
                text=True,
                env=env,
            )
            return result.returncode == 0
        except Exception as exc:
            print(f"Error ejecutando tests: {exc}")
            return False

    def run_all(self) -> dict:
        print("\n" + "=" * 70)
        print("INICIANDO SUITE DE PRUEBAS DE SISTEMA - ETAPA 4")
        print(f"Timestamp: {self.timestamp}")
        print("=" * 70)

        return {
            "end_to_end": self.run_tests("tests/system/test_end_to_end.py", "end_to_end"),
            "protocol": self.run_tests("tests/system/test_protocol_robustness.py", "protocol"),
            "performance": self.run_tests("tests/system/test_performance.py", "performance"),
        }

    def print_summary(self, results: dict) -> bool:
        print("\n" + "=" * 70)
        print("RESUMEN DE RESULTADOS")
        print("=" * 70 + "\n")

        summary_data = [
            ["Tipo de Prueba", "Estado", "Descripcion"],
            [
                "End-to-End (5 flujos)",
                "PASO" if results["end_to_end"] else "FALLO",
                "List, Stack, Tree, Multi-instancia, RF pendientes",
            ],
            [
                "Protocolo (6 casos)",
                "PASO" if results["protocol"] else "FALLO",
                "Robustez ante mensajes malformados",
            ],
            [
                "Rendimiento",
                "PASO" if results["performance"] else "FALLO",
                "Latencia con 1, 5, 10 clientes",
            ],
        ]

        if tabulate:
            print(tabulate(summary_data, headers="firstrow", tablefmt="grid"))
        else:
            for row in summary_data:
                print(" | ".join(row))

        all_passed = all(results.values())
        print("\n" + "=" * 70)
        if all_passed:
            print("TODAS LAS PRUEBAS PASARON")
        else:
            failed = [name for name, passed in results.items() if not passed]
            print(f"PRUEBAS FALLIDAS: {', '.join(failed)}")
        print("=" * 70 + "\n")
        return all_passed


def main() -> int:
    runner = SystemTestRunner()
    results = runner.run_all()
    return 0 if runner.print_summary(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
