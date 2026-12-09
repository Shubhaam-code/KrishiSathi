"""Repeatable lightweight API latency benchmark; run with `python -m tests.benchmarks.benchmark_api`."""
from __future__ import annotations
import json, statistics, time
from fastapi.testclient import TestClient
from src.api.main import app

def benchmark_health(iterations: int = 100) -> dict:
    samples = []
    with TestClient(app) as client:
        for _ in range(iterations):
            start = time.perf_counter(); response = client.get("/api/v1/health"); elapsed = (time.perf_counter() - start) * 1000
            if response.status_code != 200: raise RuntimeError(f"Health endpoint returned {response.status_code}")
            samples.append(elapsed)
    ordered = sorted(samples)
    return {"benchmark": "GET /api/v1/health", "iterations": iterations, "mean_ms": round(statistics.mean(samples), 3), "median_ms": round(statistics.median(samples), 3), "p95_ms": round(ordered[min(len(ordered)-1, int(.95*len(ordered)))], 3), "min_ms": round(min(samples), 3), "max_ms": round(max(samples), 3)}

if __name__ == "__main__": print(json.dumps(benchmark_health(), indent=2))
