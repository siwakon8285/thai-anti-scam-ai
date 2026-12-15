"""Compare Pilot snapshots and exercise the isolated typed-memory prototype."""

import argparse
from io import StringIO
import json
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import tracemalloc

from experiments.thai_pilot import analyze
from experiments.thai_pilot.evaluate import resource_fingerprints
from experiments.thai_pilot.knowledge import build_knowledge, load_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import joint_knowledge, pragmatic_knowledge
from scripts.experiments.pilot_joint_benchmark import JOINT
from scripts.experiments.pilot_noun_graph_benchmark import R16_TEXTS
from scripts.experiments.pilot_semantic_benchmark import _memory


FIXTURE = Path(__file__).with_name("fixtures") / "r21_address.jsonl"
PRAGMATIC = ("มึงเป็นใคร", "แกเหนื่อยมากไหม", "กูไม่ได้ไปเรียน", "กูโคตรเหนื่อย",
             "ไอ้บ้า, วันนี้เหนื่อยมาก", 'เขาพูดว่า“มึงโง่”', "มึง", "ไอ้สัส",
             "กูไม่อยากเริ่มอานคร้าบ", "ไอ้ห่า, มึงกำลังทำงานช้าไหม")


def _read(text, snapshot):
    return analyze(text, knowledge=snapshot, graph_profile="E", conversation_foundation=True, joint_recovery=True)


def _samples(operation, iterations):
    values = []
    for i in range(iterations):
        start = perf_counter_ns()
        operation(i)
        values.append((perf_counter_ns() - start) / 1e6)
    return dict(p50_ms=median(values), p95_ms=sorted(values)[ceil(len(values) * .95) - 1])


def language(enabled):
    start = perf_counter_ns()
    snapshot = pragmatic_knowledge() if enabled else joint_knowledge()
    _read("เขากินทุเรียน", snapshot)
    cold_ms = (perf_counter_ns() - start) / 1e6
    output = {}
    for label, texts in (("r16", R16_TEXTS), ("r20", JOINT), ("pragmatic", PRAGMATIC)):
        def run(i):
            return _read(texts[i % len(texts)], snapshot)

        objects = [run(i) for i in range(len(texts))]
        measurement = _samples(run, 50 * len(texts))
        tracemalloc.start()
        try:
            for i in range(len(texts)):
                run(i)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        output[label] = dict(**measurement, peak_bytes=peak,
                             max_paths=max(len(a.candidates) for a in objects),
                             supported=sum(a.status == "SUPPORTED" for a in objects))
    return dict(workloads=output, cold_ms=cold_ms, memory=_memory())


def resource():
    fingerprint = resource_fingerprints()
    base = pragmatic_knowledge()
    extended = load_knowledge(FIXTURE, base=base)
    rows = []
    for text, expected in (("เอ็งเป็นใคร", "IDENTITY"), ("เอ็งเหนื่อยมากไหม", "TIREDNESS"),
                           ("เอ็งกำลังอ่านหนังสือเร็ว", "READ")):
        a, b = (_read(text, snapshot) for snapshot in (base, extended))
        assert a.status != "SUPPORTED" and b.status == "SUPPORTED"
        frame, = b.frames
        assert (frame.actor, frame.concept, frame.register) == ("ADDRESSEE", expected, "FAMILIAR")
        assert not b.spelling and any(p.role == "ADDRESSEE" for p in b.pragmatic_evidence)
        rows.append(dict(a=a.status, b=b.status, concept=frame.concept, strategy=b.plan.strategy))
    raw = FIXTURE.read_text(encoding="utf-8").replace('"surface":"เอ็ง"', '"surface":"ไม่"')
    try:
        build_knowledge(read_resource(StringIO(raw)), base=base)
    except ValueError as error:
        assert str(error) == "supplement_conflicts_with_base"
    else:
        raise AssertionError("existing negator cannot be replaced")
    assert fingerprint == resource_fingerprints()
    return dict(rows=rows, base=base.digest, extended=extended.digest, runtime=fingerprint[0],
                conflict="supplement_conflicts_with_base")


def memory():
    from experiments.thai_pilot import structured_memory as m
    from thai_ai.conversation import TurnKey

    def fill(count):
        state = m.new_store("benchmark", "owner", max_facts=128)
        for i in range(count):
            key = m.FactKey("owner", f"object-{i}", "QUANTITY")
            command = m.Command(TurnKey("benchmark", 0, i + 1), "SET", key, m.Quantity(i, "unit"))
            proposal = m.prepare(state, command)
            state = m.commit(state, proposal, m.Receipt(proposal, True)).state
        assert len(state.facts) == count
        return state

    result = {}
    for count in (1, 32, 128):
        tracemalloc.start()
        try:
            state = fill(count)
            current, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        last = state.facts[-1]
        command = m.Command(TurnKey("benchmark", 0, count + 1), "INCREASE", last.key, m.Quantity(1, "unit"),
                            prior_revision=last.revision)

        def preview_commit(_):
            proposal = m.prepare(state, command)
            return m.commit(state, proposal, m.Receipt(proposal, True))

        expected = preview_commit(0)
        assert expected.value == m.Quantity(count, "unit") and preview_commit(1) == expected
        result[count] = dict(**_samples(preview_commit, 500), current_bytes=current, peak_bytes=peak)
    key = m.FactKey("owner", "overflow", "QUANTITY")
    command = m.Command(TurnKey("benchmark", 0, 129), "SET", key, m.Quantity(1, "unit"))
    assert m.prepare(state, command).preview.status == "CAPACITY_LIMIT"
    assert not m.reset(state).facts
    return dict(facts=result, rss=_memory(), capacity="CAPACITY_LIMIT")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("r20", "r21", "resource", "memory"))
    args = parser.parse_args()
    run = {"r20": lambda: language(False), "r21": lambda: language(True), "resource": resource, "memory": memory}
    print(json.dumps(run[args.mode](), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
