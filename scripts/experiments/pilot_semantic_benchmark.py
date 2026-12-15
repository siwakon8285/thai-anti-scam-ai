"""Measure R13 and R14 in separate processes on identical fixed workloads."""

import argparse
import json
import math
import os
import platform
from statistics import median
import subprocess
import sys
from time import perf_counter_ns
import tracemalloc

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.knowledge import pilot_knowledge, semantic_knowledge
from experiments.thai_pilot.semantics import bundled_mappings
from experiments.thai_pilot.vocabulary import bundled_vocabulary
from experiments.thai_pilot.wordnet import CITATION, MANIFEST, NOTICE, SOURCE, bundled_wordnet
from tests.test_thai_pilot_r13 import CASES
from tests.test_thai_pilot_r14 import POSITIVE


_PAIRED = tuple(row[0] for row in POSITIVE) + (
    "เขากินชาเย็น", "เขาทำก๋วยเตี๋ยว", "เขาดื่มเบียร์", "โทรศัพท์", "ตา",
    "เขาอ่านข่าว", "เขาเหงาหรือป่าว", "หนูชื่อชาเย็น ๒",
)


def elapsed(start):
    return (perf_counter_ns() - start) / 1e6


def _workload(texts, enabled):
    results = [analyze(text, profile="A", external_semantics=enabled) for text in texts]
    samples = []
    for _ in range(50):
        for text in texts:
            start = perf_counter_ns()
            analyze(text, profile="A", external_semantics=enabled)
            samples.append(elapsed(start))
    tracemalloc.start()
    for text in texts:
        analyze(text, profile="A", external_semantics=enabled)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return dict(p50_ms=median(samples), p95_ms=sorted(samples)[math.ceil(.95 * len(samples)) - 1],
                allocation_peak=peak,
                max_counts={key: max(len(getattr(result, key)) for result in results)
                            for key in ("candidates", "spelling", "semantic_associations")})


def _memory():
    try:
        import resource
    except ImportError:
        return {}
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != "darwin":
        peak *= 1024
    try:
        kb = int(subprocess.check_output(["ps", "-o", "rss=", "-p", str(os.getpid())], text=True))
    except (OSError, subprocess.SubprocessError, ValueError):
        return dict(max_rss=peak)
    return dict(max_rss=peak, steady_rss=kb * 1024)


def run(enabled):
    start = perf_counter_ns()
    knowledge = semantic_knowledge() if enabled else pilot_knowledge()
    project_ms = elapsed(start)
    start = perf_counter_ns()
    bundled_vocabulary()
    vocabulary_ms = elapsed(start)
    load = dict(project_ms=project_ms, vocabulary_ms=vocabulary_ms)
    if enabled:
        start = perf_counter_ns()
        wordnet = bundled_wordnet()
        load["wordnet_validation_and_index_ms"] = elapsed(start)
        start = perf_counter_ns()
        bundled_mappings()
        load["mappings_ms"] = elapsed(start)
        load["packed_index_bytes"] = wordnet.packed_index_bytes
        load["source_bundle_bytes"] = sum(path.stat().st_size for path in (SOURCE, NOTICE, CITATION, MANIFEST))
        start = perf_counter_ns()
        wordnet.exact("โทรศัพท์")
        load["first_exact_us"] = elapsed(start) * 1e3
        for label, lookup in (
            ("warm_exact", lambda: wordnet.exact("โทรศัพท์")),
            ("warm_members", lambda: wordnet.members("pwn:3.0:07575510-n")),
            ("warm_ancestors", lambda: knowledge.ancestors("ชาเย็น")),
        ):
            start = perf_counter_ns()
            for _ in range(5000):
                lookup()
            load[label + "_us"] = elapsed(start) / 5
    workloads = {label: _workload(texts, enabled) for label, texts in
                 (("R13", tuple(text for text, _ in CASES)), ("R14", _PAIRED))}
    stresses = []
    for text, budget in (
        ("โทรศัพท์", Budget(max_semantic_steps=1)),
        ("ศึกษาธิการ " * 40, Budget()),
        ("พี่ดื่มน้้ำชาแล้ว", Budget(max_spelling_steps=1)),
        ("ไรฝุ่น" * 10, Budget(max_paths=2)),
    ):
        result = analyze(text, profile="A", external_semantics=enabled, budget=budget)
        stresses.append((len(text), result.status, result.semantic_limited,
                         len(result.semantic_associations), len(result.candidates)))
    return dict(platform=platform.platform(), python=platform.python_version(), load=load,
                workloads=workloads, memory=_memory(), stress=stresses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("configuration", choices=("r13", "r14"))
    args = parser.parse_args()
    print(json.dumps(run(args.configuration == "r14"), sort_keys=True))


if __name__ == "__main__":
    main()
