"""
Pruebas de Rendimiento y Benchmark
Etapa 4: Pruebas de Sistema

Mide latencia round-trip bajo diferentes niveles de concurrencia:
- 1 cliente: 1000 operaciones
- 5 clientes simultÃ¡neos: 1000 operaciones cada uno
- 10 clientes simultÃ¡neos: 1000 operaciones cada uno
"""

import pytest
import time
import threading
import statistics
from dataclasses import dataclass
from typing import List
from src.client.bus_client import BusClient, BusClientError


# =====================================================
# ESTRUCTURAS DE DATOS PARA MÃ‰TRICAS
# =====================================================

@dataclass
class LatencyStats:
    """EstadÃ­sticas de latencia."""
    min_us: float
    max_us: float
    avg_us: float
    median_us: float
    p95_us: float
    p99_us: float
    num_requests: int
    
    def __str__(self):
        return f"""
        Min:     {self.min_us:>10.2f} Âµs
        Max:     {self.max_us:>10.2f} Âµs
        Avg:     {self.avg_us:>10.2f} Âµs
        Median:  {self.median_us:>10.2f} Âµs
        P95:     {self.p95_us:>10.2f} Âµs
        P99:     {self.p99_us:>10.2f} Âµs
        Requests: {self.num_requests}"""



def calculate_stats(latencies: List[float]) -> LatencyStats:
    """Calcula estadÃ­sticas de latencia."""
    sorted_lats = sorted(latencies)
    return LatencyStats(
        min_us=min(latencies),
        max_us=max(latencies),
        avg_us=statistics.mean(latencies),
        median_us=statistics.median(latencies),
        p95_us=sorted_lats[int(len(sorted_lats) * 0.95)],
        p99_us=sorted_lats[int(len(sorted_lats) * 0.99)],
        num_requests=len(latencies)
    )


# =====================================================
# BENCHMARK 1: UN CLIENTE
# =====================================================

def _benchmark_1_cliente(server, server_config):
    """
    BENCHMARK 1: 1 cliente realizando 1000 operaciones INSERT
    
    Mide latencia round-trip para insert en List.
    """
    print("\n" + "="*70)
    print("BENCHMARK 1: UN CLIENTE - 1000 OPERACIONES INSERT")
    print("="*70)
    
    client = BusClient(host=server_config["host"], port=server_config["port"])
    client.connect()
    
    # Crear una lista
    list_id = client.list_create()
    
    latencies = []
    
    # Realizar 1000 operaciones INSERT
    for i in range(1000):
        start = time.perf_counter()
        try:
            success = client.list_insert(list_id, i)
            elapsed_us = (time.perf_counter() - start) * 1_000_000
            
            if success:
                latencies.append(elapsed_us)
            
            if (i + 1) % 200 == 0:
                print(f"  Progreso: {i + 1}/1000 operaciones completadas")
        except BusClientError as e:
            print(f"  Error en operaciÃ³n {i}: {e}")
            break
    
    client.close()
    
    # Calcular estadÃ­sticas
    stats = calculate_stats(latencies)
    
    print("\nRESULTADOS - 1 CLIENTE:")
    print(stats)
    
    # Verificar que las latencias sean razonables
    assert stats.avg_us < 10000, f"Latencia promedio muy alta: {stats.avg_us:.2f} Âµs"
    
    print("\nâœ… BENCHMARK 1 COMPLETADO\n")
    
    return stats


# =====================================================
# BENCHMARK 2: 5 CLIENTES SIMULTÃNEOS
# =====================================================

def _benchmark_5_clientes(server, server_config):
    """
    BENCHMARK 2: 5 clientes simultÃ¡neos, cada uno realizando 1000 INSERTs
    
    Mide degradaciÃ³n de latencia bajo carga moderada.
    """
    print("\n" + "="*70)
    print("BENCHMARK 2: 5 CLIENTES SIMULTÃNEOS - 1000 OPERACIONES CADA UNO")
    print("="*70)
    
    num_clients = 5
    operations_per_client = 1000
    client_results = [[] for _ in range(num_clients)]
    
    def client_worker(client_id: int):
        """Ejecuta operaciones para un cliente."""
        try:
            client = BusClient(host=server_config["host"], port=server_config["port"])
            client.connect()
            
            # Cada cliente crea su propia lista
            list_id = client.list_create()
            
            for i in range(operations_per_client):
                start = time.perf_counter()
                success = client.list_insert(list_id, i)
                elapsed_us = (time.perf_counter() - start) * 1_000_000
                
                if success:
                    client_results[client_id].append(elapsed_us)
                
                if (i + 1) % 200 == 0 and client_id == 0:
                    print(f"  Progreso: {i + 1}/{operations_per_client}")
            
            client.close()
        except Exception as e:
            print(f"  Error en cliente {client_id}: {e}")
    
    # Lanzar threads de clientes
    threads = []
    start_time = time.perf_counter()
    
    for i in range(num_clients):
        t = threading.Thread(target=client_worker, args=(i,))
        threads.append(t)
        t.start()
    
    # Esperar a que terminen todos
    for t in threads:
        t.join()
    
    elapsed_total = (time.perf_counter() - start_time)
    
    # Combinar resultados
    all_latencies = []
    for client_lats in client_results:
        all_latencies.extend(client_lats)
    
    stats = calculate_stats(all_latencies)
    
    print(f"\nRESULTADOS - 5 CLIENTES SIMULTÃNEOS:")
    print(f"Tiempo total: {elapsed_total:.2f} segundos")
    print(f"Throughput: {len(all_latencies) / elapsed_total:.2f} operaciones/segundo")
    print(stats)
    
    # Verificar que las latencias sean razonables incluso bajo carga
    assert stats.avg_us < 50000, f"Latencia promedio muy alta bajo carga: {stats.avg_us:.2f} Âµs"
    
    print("\nâœ… BENCHMARK 2 COMPLETADO\n")
    
    return stats


# =====================================================
# BENCHMARK 3: 10 CLIENTES SIMULTÃNEOS
# =====================================================

def _benchmark_10_clientes(server, server_config):
    """
    BENCHMARK 3: 10 clientes simultÃ¡neos, cada uno realizando 1000 INSERTs
    
    Mide degradaciÃ³n de latencia bajo carga alta.
    """
    print("\n" + "="*70)
    print("BENCHMARK 3: 10 CLIENTES SIMULTÃNEOS - 1000 OPERACIONES CADA UNO")
    print("="*70)
    
    num_clients = 10
    operations_per_client = 1000
    client_results = [[] for _ in range(num_clients)]
    
    def client_worker(client_id: int):
        """Ejecuta operaciones para un cliente."""
        try:
            client = BusClient(host=server_config["host"], port=server_config["port"])
            client.connect()
            
            # Cada cliente crea su propia lista
            list_id = client.list_create()
            
            for i in range(operations_per_client):
                start = time.perf_counter()
                success = client.list_insert(list_id, i)
                elapsed_us = (time.perf_counter() - start) * 1_000_000
                
                if success:
                    client_results[client_id].append(elapsed_us)
                
                if (i + 1) % 200 == 0 and client_id == 0:
                    print(f"  Progreso: {i + 1}/{operations_per_client}")
            
            client.close()
        except Exception as e:
            print(f"  Error en cliente {client_id}: {e}")
    
    # Lanzar threads de clientes
    threads = []
    start_time = time.perf_counter()
    
    for i in range(num_clients):
        t = threading.Thread(target=client_worker, args=(i,))
        threads.append(t)
        t.start()
    
    # Esperar a que terminen todos
    for t in threads:
        t.join()
    
    elapsed_total = (time.perf_counter() - start_time)
    
    # Combinar resultados
    all_latencies = []
    for client_lats in client_results:
        all_latencies.extend(client_lats)
    
    stats = calculate_stats(all_latencies)
    
    print(f"\nRESULTADOS - 10 CLIENTES SIMULTÃNEOS:")
    print(f"Tiempo total: {elapsed_total:.2f} segundos")
    print(f"Throughput: {len(all_latencies) / elapsed_total:.2f} operaciones/segundo")
    print(stats)
    
    # Bajo carga alta, es aceptable una latencia mayor
    assert stats.avg_us < 100000, f"Latencia promedio muy alta bajo carga alta: {stats.avg_us:.2f} Âµs"
    
    print("\nâœ… BENCHMARK 3 COMPLETADO\n")
    
    return stats



def test_benchmark_1_cliente(server, server_config):
    _benchmark_1_cliente(server, server_config)


def test_benchmark_5_clientes(server, server_config):
    _benchmark_5_clientes(server, server_config)


def test_benchmark_10_clientes(server, server_config):
    _benchmark_10_clientes(server, server_config)

# =====================================================
# TEST COMPARATIVO: DEGRADACIÃ“N DE LATENCIA
# =====================================================

def test_degradacion_latencia(server, server_config):
    """
    Ejecuta los 3 benchmarks y compara la degradacion de latencia.
    """
    print("\n" + "="*70)
    print("ANÃLISIS: DEGRADACIÃ“N DE LATENCIA CON CONCURRENCIA")
    print("="*70)
    
    stats1 = _benchmark_1_cliente(server, server_config)
    stats5 = _benchmark_5_clientes(server, server_config)
    stats10 = _benchmark_10_clientes(server, server_config)
    
    print("\n" + "="*70)
    print("RESUMEN COMPARATIVO")
    print("="*70)
    
    print(f"\n{'MÃ©trica':<15} {'1 Cliente':<15} {'5 Clientes':<15} {'10 Clientes':<15}")
    print("-" * 60)
    
    print(f"{'Min (Âµs)':<15} {stats1.min_us:<15.2f} {stats5.min_us:<15.2f} {stats10.min_us:<15.2f}")
    print(f"{'Avg (Âµs)':<15} {stats1.avg_us:<15.2f} {stats5.avg_us:<15.2f} {stats10.avg_us:<15.2f}")
    print(f"{'P95 (Âµs)':<15} {stats1.p95_us:<15.2f} {stats5.p95_us:<15.2f} {stats10.p95_us:<15.2f}")
    print(f"{'Max (Âµs)':<15} {stats1.max_us:<15.2f} {stats5.max_us:<15.2f} {stats10.max_us:<15.2f}")
    
    # Calcular degradaciÃ³n
    degradacion_5 = (stats5.avg_us / stats1.avg_us)
    degradacion_10 = (stats10.avg_us / stats1.avg_us)
    
    print(f"\n{'DegradaciÃ³n promedio (vs 1 cliente):':<35}")
    print(f"  5 clientes:  {degradacion_5:.2f}x")
    print(f"  10 clientes: {degradacion_10:.2f}x")
    
    # AnÃ¡lisis cualitativo
    print(f"\nANÃLISIS:")
    if degradacion_5 < 2:
        print(f"  âœ“ DegradaciÃ³n con 5 clientes: EXCELENTE (< 2x)")
    elif degradacion_5 < 5:
        print(f"  âœ“ DegradaciÃ³n con 5 clientes: BUENA (< 5x)")
    else:
        print(f"  âš  DegradaciÃ³n con 5 clientes: ACEPTABLE (> 5x)")
    
    if degradacion_10 < 3:
        print(f"  âœ“ DegradaciÃ³n con 10 clientes: EXCELENTE (< 3x)")
    elif degradacion_10 < 10:
        print(f"  âœ“ DegradaciÃ³n con 10 clientes: BUENA (< 10x)")
    else:
        print(f"  âš  DegradaciÃ³n con 10 clientes: ACEPTABLE (> 10x)")
    
    print("\nâœ… ANÃLISIS DE DEGRADACIÃ“N COMPLETADO\n")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
