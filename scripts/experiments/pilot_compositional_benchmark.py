"""Compare R17 and R19 on matched workloads or test a local lexicon supplement."""

import argparse
from collections import Counter
from io import StringIO
import json
import math
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import tracemalloc

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.evaluate import resource_fingerprints
from experiments.thai_pilot.knowledge import build_knowledge, load_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import compositional_knowledge
from scripts.experiments.pilot_noun_graph_benchmark import R16_TEXTS
from scripts.experiments.pilot_semantic_benchmark import _memory
from tests.test_thai_pilot_r17 import OWNER


FIXTURE = Path(__file__).with_name("fixtures") / "r19_local_lexicon.jsonl"
COMPOSITION = (
    "ฉันกำลังอ่านหนังสือเร็ว",
    "ฉันอ่านหนังสือเร็วมากทุกวัน",
    "เมื่อวานฉันไปวิ่งช้า",
    "ฉันไม่อยากหยุดอ่าน",
    "ฉันต้องไม่เริ่มทำงาน",
    "ฉันดื่มน้้ำชาไม่ไหว",
    "เขาเริ่มวิ่งไหม",
    "เขาพูดคุยบ่อยแต่ฉันไม่อยากเริ่มเขียน",
    "ฉันเริ่มทำงานเร็ว",
    "เขาวิ่งไปโรงเรียน",
)


def _measure(texts, enabled):
    def read(text):
        return analyze(text, graph_profile="E", conversation_foundation=True, compositional=enabled)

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
                allocation_peak=peak, statuses=Counter(result.status for result in results),
                max_candidates=max(len(r.candidates) for r in results),
                max_lexical_edges=max(len(r.lexemes) for r in results))


def compare(enabled):
    start = perf_counter_ns()
    analyze("เขากินทุเรียน", graph_profile="E", conversation_foundation=True, compositional=enabled)
    cold = (perf_counter_ns() - start) / 1e6
    workloads = {label: _measure(texts, enabled) for label, texts in
                 (("owner9", OWNER), ("r16", R16_TEXTS), ("composition10", COMPOSITION))}
    stressed = analyze("ฉันทำงานช้า", compositional=enabled, budget=Budget(max_edges=1))
    assert stressed.status == "ABSTAIN" and not stressed.frames
    return dict(cold_analysis_ms=cold, workloads=workloads, memory=_memory(),
                mandatory_budget_status=stressed.status)


def _versions(text, base, extended):
    return tuple(analyze(text, knowledge=snapshot, conversation_foundation=True, compositional=True)
                 for snapshot in (base, extended))


def experiment():
    original_sha = resource_fingerprints()
    base = compositional_knowledge()
    extended = load_knowledge(FIXTURE, base=base)
    rows = {}
    for id_, text, canonical, concept, modifiers, operators in (
        ("R01", "ฉันศึกษาค้นคว้าสองชั่วโมง", "ศึกษาค้นคว้า", "LEARN", ("TWO_HOURS",), ()),
        ("R02", "เมื่อวานเขาเริ่มจดบันทึก", "จดบันทึก", "WRITE", (), ("START",)),
        ("R03", "ฉันกำลังวิ่งเหยาะช้า", "วิ่งเหยาะ", "RUN", ("SLOW",), ("ONGOING",)),
        ("R04", "พรุ่งนี้ฉันไม่อยากหยุดศึกษาค้นคว้า", "ศึกษาค้นคว้า", "LEARN", (),
         ("NEGATIVE", "DESIRED", "STOP")),
    ):
        old, new = _versions(text, base, extended)
        assert not any(frame.event and frame.event.verb == canonical for frame in old.frames), id_
        assert new.status == "SUPPORTED", (id_, new.status)
        frame, = new.frames
        assert (frame.concept, frame.event.verb) == (concept, canonical), id_
        assert tuple(item.value for item in frame.event.modifiers) == modifiers, id_
        assert tuple(item.value for item in frame.event.operators) == operators, id_
        assert canonical in new.plan.text, id_
        if id_ == "R02":
            assert (frame.actor, frame.time) == ("THIRD_PARTY", "PAST")
        if id_ == "R04":
            assert frame.time == "FUTURE"
        rows[id_] = dict(a=old.status, b=new.status, concept=frame.concept, response=new.plan.text)
    old, new = _versions("เขาซูแนบช้า", base, extended)
    assert new.status == "AMBIGUOUS" and new.plan.strategy == "CLARIFY_EVENT"
    concepts = sorted({f.concept for i in new.selected_indices for f in new.candidates[i].frames})
    assert concepts == ["READ", "RUN"]
    rows["R05"] = dict(a=old.status, b=new.status, competing=concepts)
    old, new = _versions("ฉันปะลิมบ่อย", base, extended)
    assert new.status == "UNSUPPORTED" and not new.frames
    assert any(edge.entry.status == "LEXICAL_ONLY" and edge.surface == "ปะลิม" for edge in new.lexemes)
    rows["R06"] = dict(a=old.status, b=new.status)
    raw = FIXTURE.read_text(encoding="utf-8")
    for id_, old, replacement in (
        ("R07", '"concept":"LEARN"', '"concept":"UNVERIFIED_ACTION"'),
        ("R08", "จดบันทึก", "อ่าน"),
    ):
        try:
            build_knowledge(read_resource(StringIO(raw.replace(old, replacement))), base=base)
        except ValueError as error:
            rows[id_] = dict(b=str(error))
        else:
            raise AssertionError(id_)
    assert rows["R07"]["b"] == "unreviewed_supplement_grounding"
    assert rows["R08"]["b"] in ("conflicting_lexeme", "supplement_conflicts_with_base")
    assert original_sha == resource_fingerprints()
    return dict(runtime_sha256=original_sha[0], base_snapshot=base.digest, extended_snapshot=extended.digest,
                rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("configuration", choices=("r17", "r19", "resource"))
    args = parser.parse_args()
    measurements = experiment() if args.configuration == "resource" else compare(args.configuration == "r19")
    print(json.dumps(measurements, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
