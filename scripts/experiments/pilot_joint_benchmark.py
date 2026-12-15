"""Replay the resource-only experiment or benchmark paired Pilot search profiles."""

import argparse
from collections import Counter
from io import StringIO
import json
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import tracemalloc

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.evaluate import resource_fingerprints
from experiments.thai_pilot.knowledge import build_knowledge, load_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import joint_knowledge
from scripts.experiments.pilot_compositional_benchmark import COMPOSITION
from scripts.experiments.pilot_noun_graph_benchmark import R16_TEXTS
from scripts.experiments.pilot_semantic_benchmark import _memory


FIXTURE = Path(__file__).with_name("fixtures") / "r20_variation.jsonl"
JOINT = ("คุณทำอไร", "ฉันดื่มน้ำช", "ฉันดื่มน้ ำชา", "ฉันอานหนงสือค้าบ",
         "ฉันจะไม่เริ่มอานคร้าบ", "ฉันอ่านข่าวคร้าบ", "ฉันดื่มชาน้ำค้าบ",
         "วันนี้เหนื่อยมากค้าบ", "สวสัดีคร้าบ", "ัวสดี")


def _measure(texts, read):
    results = tuple(map(read, texts))
    elapsed = []
    for _ in range(50):
        for text in texts:
            start = perf_counter_ns()
            read(text)
            elapsed.append((perf_counter_ns() - start) / 1e6)
    tracemalloc.start()
    try:
        for text in texts:
            read(text)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return dict(p50_ms=median(elapsed), p95_ms=sorted(elapsed)[ceil(.95 * len(elapsed)) - 1],
                allocation_peak=peak, statuses=Counter(item.status for item in results),
                max_candidates=max(len(item.candidates) for item in results),
                max_edges=max(len(item.lexemes) for item in results),
                max_proposals=max(len(item.spelling) for item in results))


def benchmark(enabled):
    def read(text):
        return analyze(text, graph_profile="E", conversation_foundation=True, compositional=True,
                       joint_recovery=enabled)

    started = perf_counter_ns()
    read("เขากินทุเรียน")
    cold_ms = (perf_counter_ns() - started) / 1e6
    workloads = {label: _measure(texts, read) for label, texts in
                 (("r16", R16_TEXTS), ("composition", COMPOSITION), ("joint", JOINT))}
    exhausted = analyze("คุณทำอไร", joint_recovery=enabled, budget=Budget(max_spelling_steps=1))
    assert exhausted.status == "ABSTAIN" and not exhausted.frames
    return dict(workloads=workloads, memory=_memory(), cold_analysis_ms=cold_ms,
                budget_status=exhausted.status)


def resource_experiment():
    fingerprint = resource_fingerprints()
    base = joint_knowledge()
    extra = load_knowledge(FIXTURE, base=base)

    def analyze_both(text):
        return tuple(analyze(text, knowledge=knowledge, conversation_foundation=True,
                             joint_recovery=True) for knowledge in (base, extra))

    results = []
    for text, act in (("โอเคค๊าบ", "ACKNOWLEDGE"), ("ช่วยแนะนำหน่อยค๊าบ", "REQUEST_ADVICE"),
                      ("วันนี้เหนื่อยมากค๊าบ", "STATE")):
        a, b = analyze_both(text)
        assert a.status != "SUPPORTED" and b.status == "SUPPORTED" and b.acts[0].function == act
        particle = b.candidates[b.selected_indices[0]].lexical_path[-1]
        assert (particle.surface, particle.entry.canonical, particle.entry.sense_id) == ("ค๊าบ", "ครับ", "s.081")
        assert not b.spelling
        results.append(dict(a=a.status, b=b.status, act=act))

    for text, status, variants in (("ฉันดื่มชาแทม", "SUPPORTED", {"ชาแทว", "ชาแทน"}),
                                   ("ฉันดื่มชาทูล", "AMBIGUOUS", {"ชาทูม", "ชาทูน"})):
        a, b = analyze_both(text)
        assert a.status == "UNSUPPORTED" and b.status == status
        assert {item.canonical for item in b.spelling if item.decision == "COMPETING"} == variants
        assert all(item.decision != "ACCEPTED" for item in b.spelling)
        if status == "SUPPORTED":
            assert b.frames[0].object == "น้ำชา" and "น้ำชา" in b.plan.text
        else:
            assert len(b.selected_indices) == 2 and b.plan.strategy == "CLARIFY"
        results.append(dict(a=a.status, b=b.status, competing=sorted(variants)))

    conflicted = FIXTURE.read_text(encoding="utf-8").replace('"surface":"ค๊าบ"', '"surface":"ไม่"')
    try:
        build_knowledge(read_resource(StringIO(conflicted)), base=base)
    except ValueError as error:
        assert str(error) == "supplement_conflicts_with_base"
        results.append(dict(b=str(error)))
    else:
        raise AssertionError("The local form collided with an existing negator.")
    assert fingerprint == resource_fingerprints()
    return dict(runtime_resources_sha256=fingerprint[0], base=base.digest, supplement=extra.digest, rows=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("r19", "r20", "resource"))
    args = parser.parse_args()
    result = resource_experiment() if args.profile == "resource" else benchmark(args.profile == "r20")
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
