"""Matched response foundation and R16 baseline on local fixed workloads."""

import argparse
from collections import Counter
import json
import math
from statistics import median
from time import perf_counter_ns
import tracemalloc

from experiments.thai_pilot import analyze
from scripts.experiments.pilot_noun_graph_benchmark import R16_TEXTS
from scripts.experiments.pilot_semantic_benchmark import _memory
from tests.test_thai_pilot_r17 import OWNER


def _workload(texts, enabled):
    def read(text):
        return analyze(text, graph_profile="E", conversation_foundation=enabled)

    results = tuple(map(read, texts))
    samples = []
    for _ in range(50):
        for text in texts:
            start = perf_counter_ns()
            read(text)
            samples.append((perf_counter_ns() - start) / 1e6)
    tracemalloc.start()
    for text in texts:
        read(text)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return dict(p50_ms=median(samples), p95_ms=sorted(samples)[math.ceil(.95 * len(samples)) - 1],
                allocation_peak=peak, status=Counter(result.status for result in results),
                max_candidates=max(len(result.candidates) for result in results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("configuration", choices=("r16", "r17"))
    args = parser.parse_args()
    enabled = args.configuration == "r17"
    start = perf_counter_ns()
    analyze("เขากินทุเรียน", graph_profile="E", conversation_foundation=enabled)
    cold_ms = (perf_counter_ns() - start) / 1e6
    workloads = {label: _workload(texts, enabled) for label, texts in
                 (("owner", OWNER), ("r16", R16_TEXTS))}
    print(json.dumps(dict(configuration=args.configuration, cold_analysis_ms=cold_ms,
                          memory=_memory(), workloads=workloads), sort_keys=True))


if __name__ == "__main__":
    main()
