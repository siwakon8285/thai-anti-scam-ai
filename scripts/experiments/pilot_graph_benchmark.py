"""Benchmark matched R14/R15 profiles and a separate synthetic graph budget."""

import argparse
import json
import math
from statistics import median
from time import perf_counter_ns
import tracemalloc

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.concept_graph import ConceptGraph, GraphEdge, GraphLimit
from experiments.thai_pilot.knowledge import semantic_knowledge
from experiments.thai_pilot.knowledge_r15 import GRAPH, grounded_knowledge
from experiments.thai_pilot.semantics import bundled_mappings, expanded_mappings
from experiments.thai_pilot.vocabulary import bundled_vocabulary
from scripts.experiments.pilot_semantic_benchmark import _PAIRED, _memory
from tests.test_thai_pilot_r15 import CASES


def _stats(texts, profile):
    results = [analyze(text, profile=profile) for text in texts]
    times = []
    for _ in range(50):
        for text in texts:
            start = perf_counter_ns()
            analyze(text, profile=profile)
            times.append((perf_counter_ns() - start) / 1e6)
    tracemalloc.start()
    for text in texts:
        analyze(text, profile=profile)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return dict(p50_ms=median(times), p95_ms=sorted(times)[math.ceil(.95 * len(times)) - 1], peak_bytes=peak,
                maxima={key: max(len(getattr(row, key)) for row in results)
                        for key in ("candidates", "spelling", "semantic_associations", "concept_evidence")})


def _synthetic():
    nodes = tuple(f"node.{i}" for i in range(97))
    edges = tuple(GraphEdge(a, "IS_A", b, "SYNTHETIC") for a, b in zip(nodes, nodes[1:]))
    graph = ConceptGraph.build(nodes, edges)
    depth = max(len(path) for _, path in graph.ancestors(nodes[0], max_depth=128))
    try:
        graph.ancestors(nodes[0])
    except GraphLimit:
        limited = True
    else:
        limited = False
    return dict(nodes=len(nodes), edges=len(edges), deepest=depth, default_limited=limited)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("A", "E"))
    args = parser.parse_args()
    start = perf_counter_ns()
    semantic_knowledge()
    project_ms = (perf_counter_ns() - start) / 1e6
    graph = {}
    if args.profile == "E":
        start = perf_counter_ns()
        grounded_knowledge(graph=False)
        graph["lexical_extension_ms"] = (perf_counter_ns() - start) / 1e6
        start = perf_counter_ns()
        knowledge = grounded_knowledge()
        graph["compilation_ms"] = (perf_counter_ns() - start) / 1e6
        graph["input_bytes"] = GRAPH.stat().st_size
        start = perf_counter_ns()
        for _ in range(5000):
            knowledge.concept_graph.ancestors("น้ำขิง")
        graph["warm_ancestor_us"] = (perf_counter_ns() - start) / 5e6
    start = perf_counter_ns()
    bundled_vocabulary()
    (expanded_mappings if args.profile == "E" else bundled_mappings)()
    external_ms = (perf_counter_ns() - start) / 1e6
    workloads = {"R14": _stats(_PAIRED, args.profile),
                 "R15": _stats(tuple(text for text, *_ in CASES), args.profile)}
    stressed = analyze("พี่ดื่มชาเย็็นแล้ว", profile=args.profile, budget=Budget(max_spelling_steps=1))
    print(json.dumps(dict(profile=args.profile, project_ms=project_ms, graph=graph, external_ms=external_ms,
                          memory=_memory(), workloads=workloads, synthetic_graph=_synthetic(),
                          limited_spelling=stressed.status), sort_keys=True))


if __name__ == "__main__":
    main()
