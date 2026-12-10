"""Measure an explicit local action; do not infer production cost or speedup."""
from time import perf_counter
from statistics import median


def benchmark(action, *, warmups=1, runs=3):
    if not 0 <= warmups <= 10 or not 1 <= runs <= 20:
        raise ValueError("bounded warmups/runs required")
    for _ in range(warmups):
        action()
    durations = []
    for _ in range(runs):
        start = perf_counter()
        action()
        durations.append(perf_counter()-start)
    return {"runs": runs, "warmups": warmups, "seconds": durations, "median_seconds": median(durations),
            "scope": "local supplied action; record data size, cache state, runtime and hardware separately"}
