"""Replay the TASK-022 knowledge audit from the repository root."""

from dataclasses import asdict, replace
from io import StringIO
import json
from pathlib import Path
import sys

from experiments.thai_pilot import analyze
from experiments.thai_pilot.knowledge import (
    ConceptRelation, Form, Resource, Sense, Source, Word, build_knowledge,
    read_resource, snapshot_authority,
)
from experiments.thai_pilot.knowledge_r17 import copula_knowledge
from experiments.thai_pilot.lexicon import edge_is_issued
from experiments.thai_pilot.source_binding import candidate_is_admitted


PATH = Path("experiments/thai_pilot/noun_roles.jsonl")
FLAGS = dict(conversation_foundation=True, compositional=True, joint_recovery=True)

# Expected semantic labels for A (baseline) and B (unchanged shipped overlay).
# TRANSFER rows use nouns absent from the shipped overlay.
CASES = (
    ("V1", "vehicle", "construction", "นั่นใช่รถยนต์", "UNSUPPORTED", "CLASSIFY+"),
    ("V2", "vehicle", "construction", "เขามีรถยนต์ ๓ คัน", "POSSESS:3:คัน", "POSSESS:3:คัน"),
    ("V3", "vehicle", "construction", "นี่ไม่ใช่รถยนต์. เขามีรถยนต์สามคัน",
     "UNSUPPORTED", "CLASSIFY-+POSSESS:3:คัน"),
    ("A1", "animal", "construction", "นี่ใช่แมว", "UNSUPPORTED", "CLASSIFY+"),
    ("A2", "animal", "construction", "เขาได้แมวมาสี่ตัว", "ACQUIRE:4:ตัว", "ACQUIRE:4:ตัว"),
    ("A3", "animal", "construction", "เขาได้แมวมาสี่ตัว. นั่นไม่ใช่แมว",
     "UNSUPPORTED", "ACQUIRE:4:ตัว+CLASSIFY-"),
    ("P1", "publication", "transfer", "นั่นใช่หนังสือ", "CLASSIFY+", "CLASSIFY+"),
    ("P2", "publication", "transfer", "เขามีสมุดสามเล่ม", "POSSESS:3:เล่ม", "POSSESS:3:เล่ม"),
    ("P3", "publication", "transfer", "นี่ไม่ใช่สมุด. เขาได้หนังสือมาสองเล่ม",
     "CLASSIFY-+ACQUIRE:2:เล่ม", "CLASSIFY-+ACQUIRE:2:เล่ม"),
    ("D1", "device", "transfer", "นี่ไม่ใช่โทรศัพท์", "CLASSIFY-", "CLASSIFY-"),
    ("D2", "device", "transfer", "เขาได้โทรศัพท์", "ACQUIRE", "ACQUIRE"),
    ("D3", "device", "boundary", "เขาได้โทรศัพท์มาสองเครื่อง", "UNSUPPORTED", "UNSUPPORTED"),
    ("D4", "device", "transfer", "นี่ไม่ใช่โทรศัพท์. เขาได้โทรศัพท์", "CLASSIFY-+ACQUIRE", "CLASSIFY-+ACQUIRE"),
    ("E1", "animal", "boundary", "นี่ไม่ใช่ช้าง", "UNSUPPORTED", "UNSUPPORTED"),
    ("E2", "animal", "transfer", "เขาได้ช้างมาสองตัว", "ACQUIRE:2:ตัว", "ACQUIRE:2:ตัว"),
    ("E3", "animal", "transfer", "เขามีช้างสามตัว", "POSSESS:3:ตัว", "POSSESS:3:ตัว"),
    ("E4", "animal", "transfer", "เขาได้ช้างมาสองตัว. นี่ไม่ใช่สมุด",
     "ACQUIRE:2:ตัว+CLASSIFY-", "ACQUIRE:2:ตัว+CLASSIFY-"),
    ("B1", "beverage", "transfer", "นี่ไม่ใช่ชาเย็น", "CLASSIFY-", "CLASSIFY-"),
    ("B2", "beverage", "transfer", "เขามีชาเย็นสองขวด", "POSSESS:2:ขวด", "POSSESS:2:ขวด"),
    ("B3", "beverage", "transfer", "นี่ไม่ใช่ชาเย็น. เขาได้ชาเย็นมาสองขวด",
     "CLASSIFY-+ACQUIRE:2:ขวด", "CLASSIFY-+ACQUIRE:2:ขวด"),
    ("N1", "vehicle", "negative", "เขาได้รถยนต์มาสองตัว", "NO_ASSERTION", "NO_ASSERTION"),
    ("N2", "publication", "negative", "เขาได้หนังสือมาสองคัน", "NO_ASSERTION", "NO_ASSERTION"),
    ("N3", "animal", "negative", "เขาดื่มช้าง", "NO_ASSERTION", "NO_ASSERTION"),
    ("N4", "animal", "negative", "เขาได้ลามาสองตัว", "AMBIGUOUS", "AMBIGUOUS"),
    ("N5", "oov", "negative", "ซซซ", "NO_ASSERTION", "NO_ASSERTION"),
    ("N6", "oov", "negative", "เขาไม่ใช่ครู. ผมอ่านปุ้มมา", "PARTIAL:CLASSIFY-", "PARTIAL:CLASSIFY-"),
    ("N7", "oov", "negative", "ผมอ่านปุ้มมา. เขาไม่ใช่ครู", "PARTIAL:CLASSIFY-", "PARTIAL:CLASSIFY-"),
)


def frame_label(frame):
    if frame.quantity:
        amount, unit = frame.quantity
        return f"{frame.predicate}:{amount}:{unit}"
    if frame.predicate == "CLASSIFY":
        return "CLASSIFY-" if frame.polarity == "NEGATIVE" else "CLASSIFY+"
    return frame.predicate


def inspect(text, snapshot, graph="E"):
    result = analyze(text, knowledge=snapshot, graph_profile=graph, **FLAGS)
    frames = result.frames
    owners = tuple(result._sources.registered_owner(result.candidates[index]) for index in result.selected_indices)
    decision = result.plan.publication_decision
    witness = decision.result.witness if decision else None
    grants = witness if isinstance(witness, tuple) else (witness,) if witness else ()
    owned_frames = all(
        any(candidate_is_admitted(owner) and owner.origin.view is result.view
            and any(frame is item for item in owner.candidate.frames)
            and all(any(piece is edge.evidence for edge in owner.candidate.lexical_path)
                    for piece in frame.evidence)
            for owner in owners)
        for frame in frames
    )
    exact_grants = all(
        any(grant.owner is owner and any(grant.frame is frame for frame in frames) for owner in owners)
        for grant in grants
    )
    groups = result._sources._equivalent_groups if result.graph_inferences else ()
    equivalents = tuple(peer for group in groups
                        if any(group[0] is owner for owner in owners)
                        for peer in group[1:] if candidate_is_admitted(peer))
    proof_edges = tuple(edge for owner in (*owners, *equivalents) for edge in owner.candidate.lexical_path
                        if edge.inference is not None)
    exact_graph = all(
        any(edge.inference is proof and edge.evidence is proof.evidence
            and edge_is_issued(edge, result.view, snapshot)
            for edge in proof_edges)
        for proof in result.graph_inferences
    )
    label = "+".join(map(frame_label, frames)) or result.status
    if frames and result.status == "PARTIAL":
        label = f"PARTIAL:{label}"
    return dict(
        status=result.status, label=label, selected=list(result.selected_indices), issues=list(result.issues),
        unknown=[result.view.nfc[start:end] for start, end in result.unknown],
        frames=[dict(predicate=frame.predicate, actor=frame.actor, object=frame.object,
                     quantity=frame.quantity, polarity=frame.polarity, scope=frame.scope,
                     modality=frame.modality, evidence=[piece.nfc_span for piece in frame.evidence],
                     class_evidence=[asdict(relation) for part in frame.argument_phrase.parts
                                     for relation in part.class_evidence] if frame.argument_phrase else [])
                for frame in frames],
        proof=[dict(surface=proof.surface, synset=proof.synset, predicate=proof.anchor.predicate,
                    role=proof.anchor.role, path=[asdict(step) for step in proof.path])
               for proof in result.graph_inferences],
        lexical_paths=[[(edge.surface, edge.entry.kind, edge.entry.sense_id, edge.entry.status)
                        for edge in owner.candidate.lexical_path] for owner in owners],
        admitted=[candidate_is_admitted(owner) for owner in owners], owned_frames=owned_frames,
        exact_graph=exact_graph, grants=[grant.frame.predicate for grant in grants], exact_grants=exact_grants,
        strategy=result.plan.strategy, response=result.plan.text,
    )


def matches(actual, expected):
    if expected == "NO_ASSERTION":
        return not (actual["frames"] or actual["grants"] or actual["proof"])
    if actual["label"] != expected:
        return False
    if not actual["frames"]:
        return not actual["grants"]
    return (actual["owned_frames"] and actual["exact_grants"] and actual["exact_graph"]
            and all(frame["scope"] == "DIRECT" and frame["modality"] == "ASSERTED"
                    for frame in actual["frames"])
            and actual["grants"] == [frame["predicate"] for frame in actual["frames"]])


def has_theme(record, noun, predicate):
    return (record["exact_graph"] and bool(record["proof"])
            and all((proof["surface"], proof["predicate"], proof["role"]) == (noun, predicate, "THEME")
                    for proof in record["proof"]))


def has_class_path(record, noun, *targets):
    return any(frame["object"] == noun
               and tuple(item["target"] for item in frame["class_evidence"]) == targets
               and all(item["relation"] == "IS_A" for item in frame["class_evidence"])
               for frame in record["frames"])


def main():
    a = copula_knowledge()
    with PATH.open(encoding="utf-8") as stream:
        resource = read_resource(stream)
    b = build_knowledge(resource, base=a)
    related = build_knowledge(replace(
        resource, relations=tuple(replace(relation, relation="RELATED") for relation in resource.relations)
    ), base=a)
    # Independent resource recipe demonstration for a beverage. The shipped
    # A/B snapshots contain no authored grounding for this noun.
    source = Source("transfer.beverage", "1", "Project-authored", "In-memory development control", "SYNTHETIC")
    beverage = Resource(
        "transfer.beverage", (source,), (Word("transfer.water", "น้ำเปล่า", "NOUN", source.id),),
        (Sense("transfer.water.sense", "transfer.water", "GROUNDED", "น้ำเปล่า"),),
        (Form("น้ำเปล่า", "transfer.water.sense", "UNMARKED"),),
        (ConceptRelation("น้ำเปล่า", "IS_A", "เครื่องดื่ม"),), (), (),
    )
    c = build_knowledge(read_resource(StringIO(beverage.to_jsonl())), base=b)
    rows = []
    for case, family, group, text, expected_a, expected_b in CASES:
        baseline = inspect(text, a)
        overlay = inspect(text, b)
        replay = inspect(text, a)
        rows.append(dict(id=case, family=family, group=group, input=text, expected=[expected_a, expected_b],
                         A=baseline, B=overlay, replay_equal=baseline == replay,
                         passed=matches(baseline, expected_a) and matches(overlay, expected_b)
                         and baseline == replay))

    extra = (
        ("N8", "vehicle", "related", "เขามีรถยนต์สามคัน", "UNSUPPORTED", related, "E"),
        ("N9", "vehicle", "related", "นี่ไม่ใช่รถยนต์", "CLASSIFY-", related, "E"),
        ("N10", "animal", "no_graph", "เขาได้ช้างมาสองตัว", "NO_ASSERTION", b, "A"),
        ("N11", "vehicle", "no_graph", "เขามีรถยนต์สามคัน", "POSSESS:3:คัน", b, "A"),
        ("R1", "beverage", "recipe", "นี่ไม่ใช่น้ำเปล่า", "CLASSIFY-", c, "E"),
        ("R2", "beverage", "recipe", "เขามีน้ำเปล่าสองขวด", "POSSESS:2:ขวด", c, "E"),
        ("R3", "beverage", "recipe", "นี่ไม่ใช่น้ำเปล่า. เขามีน้ำเปล่าสองขวด", "CLASSIFY-+POSSESS:2:ขวด", c, "E"),
    )
    for case, family, group, text, expected, snapshot, graph in extra:
        actual = inspect(text, snapshot, graph)
        control = inspect(text, b) if group == "recipe" else None
        rows.append(dict(id=case, family=family, group=group, input=text, expected=expected, actual=actual,
                         B=control, passed=matches(actual, expected)
                         and (group != "recipe" or matches(control, "NO_ASSERTION"))))

    try:
        build_knowledge(replace(resource, relations=(ConceptRelation("รถยนต์", "IS_A", "ประเภทไม่มีทะเบียน"),)),
                        base=a)
    except ValueError as error:
        rows.append(dict(id="N12", group="schema", expected="invalid_concept_relation", actual=str(error),
                         passed=str(error) == "invalid_concept_relation"))
    else:
        rows.append(dict(id="N12", group="schema", expected="invalid_concept_relation", passed=False))

    indexed = {row["id"]: row for row in rows}
    # Preserve the original oracle results and verify the narrower observed behavior separately.
    n3 = indexed["N3"]
    n3["adjudicated"] = n3["replay_equal"] and all(
        matches(n3[lane], "PARTIAL:DO_ACTIVITY")
        and n3[lane]["frames"][0]["object"] is None and not n3[lane]["proof"]
        and n3[lane]["strategy"] == "CLARIFY"
        for lane in ("A", "B")
    )
    r2 = indexed["R2"]
    r2["adjudicated"] = (matches(r2["B"], "POSSESS:2:ขวด") and has_theme(r2["B"], "น้ำเปล่า", "POSSESS")
                         and matches(r2["actual"], "POSSESS:2:ขวด")
                         and has_class_path(r2["actual"], "น้ำเปล่า", "เครื่องดื่ม")
                         and not r2["actual"]["proof"])
    evidence_checks = {
        "vehicle_precedence": has_theme(indexed["V2"]["A"], "รถยนต์", "POSSESS")
        and has_class_path(indexed["V2"]["B"], "รถยนต์", "ยานพาหนะ") and not indexed["V2"]["B"]["proof"],
        "cat_precedence": has_theme(indexed["A2"]["A"], "แมว", "ACQUIRE")
        and has_class_path(indexed["A2"]["B"], "แมว", "สัตว์") and not indexed["A2"]["B"]["proof"],
        "elephant_graph_survives": all(
            has_theme(indexed[key][lane], "ช้าง", predicate)
            for key, predicate in (("E2", "ACQUIRE"), ("E3", "POSSESS"), ("E4", "ACQUIRE"))
            for lane in ("A", "B")
        ),
        "transitive_beverage_class": all(
            has_class_path(indexed[key][lane], "ชาเย็น", "เครื่องดื่มเย็น", "เครื่องดื่ม")
            for key in ("B2", "B3") for lane in ("A", "B")
        ),
        "unknowns_preserved": all(
            indexed[key][lane]["unknown"] == [unknown] for lane in ("A", "B")
            for key, unknown in (("D3", "เครื่อง"), ("N5", "ซซซ"), ("N6", "ผมอ่านปุ้มมา"), ("N7", "ผมอ่านปุ้มมา"))
        ),
    }
    print(json.dumps(
        dict(python=sys.version.split()[0], schema="thai-lexical-kb.1",
             fingerprints={label: snapshot_authority(snapshot).graph_fingerprint
                           for label, snapshot in (("A", a), ("B", b), ("related", related), ("C", c))},
             cases=rows, evidence_checks=evidence_checks),
        ensure_ascii=False, indent=2,
    ))
    return int(any(not row["passed"] for row in rows) or not all(evidence_checks.values()))


if __name__ == "__main__":
    raise SystemExit(main())
