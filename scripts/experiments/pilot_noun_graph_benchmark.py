"""Matched R15/R16 Pilot profiles and separate noun traversal stress."""

import argparse
import json
import math
from statistics import median
from time import perf_counter_ns
import tracemalloc

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.knowledge_r15 import grounded_knowledge
from experiments.thai_pilot.noun_graph import NounLimit, SOURCE, bundled_noun_graph
from experiments.thai_pilot.noun_inference import reviewed_anchors
from experiments.thai_pilot.semantics import expanded_mappings
from experiments.thai_pilot.vocabulary import bundled_vocabulary
from scripts.experiments.pilot_semantic_benchmark import _memory
from tests.test_thai_pilot_r15 import CASES
from tests.test_thai_pilot_r16 import BARE, FRAMES


R16_TEXTS = tuple(row[0] for row in FRAMES) + (
    "เขาดื่มน้ำอัดลม", "เขาดื่มเบียร์", "เขากินกำไร", "เขาดื่มชาเย็นหรือน้ำชา", "คุณดื่มชาเย็นหรือน้ำชา",
    *BARE, "หนูชื่อแครอท ๓",
)


def _workload(texts, profile):
    results = tuple(analyze(text, graph_profile=profile) for text in texts)
    samples = []
    for _ in range(50):
        for text in texts:
            start = perf_counter_ns()
            analyze(text, graph_profile=profile)
            samples.append((perf_counter_ns() - start) / 1e6)
    tracemalloc.start()
    for text in texts:
        analyze(text, graph_profile=profile)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return dict(p50_ms=median(samples), p95_ms=sorted(samples)[math.ceil(.95 * len(samples)) - 1],
                peak_bytes=peak, max_paths=max(len(a.candidates) for a in results),
                max_observations=max(len(a.graph_observations) for a in results),
                max_graph_steps=max(a.graph_steps for a in results),
                max_graph_visits=max(a.graph_nodes_visited for a in results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("A", "E"))
    args = parser.parse_args()
    start = perf_counter_ns()
    grounded_knowledge()
    bundled_vocabulary()
    expanded_mappings()
    startup = dict(r15_resources_ms=(perf_counter_ns() - start) / 1e6)
    if args.profile == "E":
        start = perf_counter_ns()
        graph = bundled_noun_graph()
        reviewed_anchors()
        startup.update(noun_load_validation_index_ms=(perf_counter_ns() - start) / 1e6,
                       packed_bytes=graph.packed_bytes, raw_bytes=SOURCE.stat().st_size)
        start = perf_counter_ns()
        for _ in range(5000):
            graph.paths("pwn:3.0:07762913-n")
        startup["warm_ancestor_us"] = (perf_counter_ns() - start) / 5e6
    workloads = {"R15": _workload(tuple(t for t, *_ in CASES), args.profile),
                 "R16": _workload(R16_TEXTS, args.profile)}
    memory = _memory()
    if args.profile == "E":
        status = analyze("เขาดื่มโกโก้", graph_profile="E", budget=Budget(max_graph_steps=1))
        startup["inference_budget_status"] = status.status
        try:
            graph.paths("pwn:3.0:00001740-n", descendants=True, max_steps=64)
        except NounLimit:
            startup["broad_descendant_with_64_steps"] = "LIMIT"
    print(json.dumps(dict(profile=args.profile, startup=startup, memory=memory, workloads=workloads), sort_keys=True))


if __name__ == "__main__":
    main()
