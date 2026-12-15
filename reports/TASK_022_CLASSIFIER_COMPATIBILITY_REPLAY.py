"""Public classifier experiment with unchanged Runtime and JSONL schema."""

from dataclasses import replace
from io import StringIO
import json
import sys

from experiments.thai_pilot import analyze
from experiments.thai_pilot.knowledge import (
    ConceptRelation, Form, Resource, Sense, Source, Word, build_knowledge,
    read_resource, snapshot_authority,
)
from experiments.thai_pilot.knowledge_r17 import copula_knowledge
from reports.TASK_022_CROSS_CONSTRUCTION_REPLAY import (
    FLAGS, PATH, has_class_path, has_theme, inspect, matches,
)


# Oracle set before replay. "NO_ASSERTION" allows an unresolved reading or
# clarification but prohibits an asserted Frame, graph claim or Grant.
CASES = (
    ("V1", "vehicle", "นี่ไม่ใช่รถยนต์", "UNSUPPORTED", "CLASSIFY-"),
    ("V2", "vehicle", "เขาได้รถยนต์มาสามคัน", "ACQUIRE:3:คัน", "ACQUIRE:3:คัน"),
    ("V3", "vehicle", "เขามีรถยนต์สามคัน. นี่ไม่ใช่รถยนต์", "UNSUPPORTED", "POSSESS:3:คัน+CLASSIFY-"),
    ("A1", "animal", "นี่ไม่ใช่แมว", "UNSUPPORTED", "CLASSIFY-"),
    ("A2", "animal", "เขามีแมวสี่ตัว", "POSSESS:4:ตัว", "POSSESS:4:ตัว"),
    ("A3", "animal", "นี่ไม่ใช่แมว. เขาได้แมวมาสี่ตัว", "UNSUPPORTED", "CLASSIFY-+ACQUIRE:4:ตัว"),
    ("B1", "beverage", "นี่ไม่ใช่น้ำเปล่า", "UNSUPPORTED", "CLASSIFY-"),
    ("B2", "beverage", "เขาได้น้ำเปล่ามาสามขวด", "ACQUIRE:3:ขวด", "ACQUIRE:3:ขวด"),
    ("B3", "beverage", "นี่ไม่ใช่น้ำเปล่า. เขามีน้ำเปล่าสองขวด", "UNSUPPORTED", "CLASSIFY-+POSSESS:2:ขวด"),
    ("P1", "document", "นี่ไม่ใช่หนังสือ", "CLASSIFY-", "CLASSIFY-"),
    ("P2", "document", "เขาได้หนังสือมาสามเล่ม", "ACQUIRE:3:เล่ม", "ACQUIRE:3:เล่ม"),
    ("P3", "document", "เขามีสมุดสามเล่ม. นี่ไม่ใช่หนังสือ", "POSSESS:3:เล่ม+CLASSIFY-", "POSSESS:3:เล่ม+CLASSIFY-"),
    ("D1", "device", "นี่ไม่ใช่โทรศัพท์", "CLASSIFY-", "CLASSIFY-"),
    ("D2", "device", "เขาได้โทรศัพท์มาสามเครื่อง", "UNSUPPORTED", "UNSUPPORTED"),
    ("D3", "device", "เขาได้โทรศัพท์. นี่ไม่ใช่โทรศัพท์", "ACQUIRE+CLASSIFY-", "ACQUIRE+CLASSIFY-"),
    ("L1", "vehicle", "เขามีจักรยานสามคัน", "UNSUPPORTED", "POSSESS:3:คัน"),
    ("L2", "vehicle", "เขาได้จักรยานมาสองคัน. นี่ไม่ใช่จักรยาน", "UNSUPPORTED", "ACQUIRE:2:คัน+CLASSIFY-"),
    ("L3", "beverage", "เขามีนมสองขวด", "UNSUPPORTED", "POSSESS:2:ขวด"),
    ("L4", "beverage", "นี่ไม่ใช่นม. เขาได้นมมาสามขวด", "UNSUPPORTED", "CLASSIFY-+ACQUIRE:3:ขวด"),
    ("T1", "animal", "เขาได้ช้างมาสามตัว", "ACQUIRE:3:ตัว", "ACQUIRE:3:ตัว"),
    ("T2", "beverage", "เขามีชาเย็นสามขวด", "POSSESS:3:ขวด", "POSSESS:3:ขวด"),
    ("T3", "beverage", "นี่ไม่ใช่น้ำผลไม้. เขาได้น้ำผลไม้มาสองขวด",
     "CLASSIFY-+ACQUIRE:2:ขวด", "CLASSIFY-+ACQUIRE:2:ขวด"),
    ("N1", "vehicle", "รถยนต์สองตัว", "NO_ASSERTION", "NO_ASSERTION"),
    ("N2", "document", "หนังสือสองเครื่อง", "NO_ASSERTION", "NO_ASSERTION"),
    ("N3", "device", "โทรศัพท์สองคัน", "NO_ASSERTION", "NO_ASSERTION"),
    ("N4", "vehicle", "เขาได้รถยนต์มาสองตัว", "NO_ASSERTION", "NO_ASSERTION"),
    ("N5", "document", "เขามีหนังสือสามคัน", "NO_ASSERTION", "NO_ASSERTION"),
    ("N6", "device", "เขาได้โทรศัพท์มาสองคัน", "NO_ASSERTION", "NO_ASSERTION"),
    ("N7", "unresolved", "เขามีซซซสองตัว", "NO_ASSERTION", "NO_ASSERTION"),
    ("N8", "animal", "เขาได้ลามาสองตัว", "AMBIGUOUS", "AMBIGUOUS"),
    ("N9", "oov", "เขาไม่ใช่ครู. ผมอ่านปุ้มมา", "PARTIAL:CLASSIFY-", "PARTIAL:CLASSIFY-"),
)


def jsonl(resource):
    return read_resource(StringIO(resource.to_jsonl()))


def unit_probe(base, status, arguments):
    source = Source("classifier.device", "1", "Project-authored", "In-memory classifier audit", "SYNTHETIC")
    resource = Resource(
        "classifier.device", (source,), (Word("classifier.device.word", "เครื่อง", "CLASSIFIER", source.id),),
        (Sense("classifier.device.sense", "classifier.device.word", status,
               "DEVICE_COUNT" if status == "GROUNDED" else "", arguments=arguments),),
        (Form("เครื่อง", "classifier.device.sense", "UNMARKED"),), (), (), (),
    )
    return build_knowledge(jsonl(resource), base=base)


def lexical_trace(text, snapshot):
    result = analyze(text, knowledge=snapshot, graph_profile="E", **FLAGS)
    return dict(
        lexemes=[dict(surface=edge.surface, kind=edge.entry.kind, status=edge.entry.status,
                      span=edge.evidence.nfc_span)
                 for edge in result.lexemes if edge.surface.strip()],
        unresolved=[dict(role=reference.role, quantity_parts=[part.quantity for part in reference.phrase.parts
                                                              if part.quantity] if reference.phrase else [])
                    for index in result.selected_indices for reference in result.candidates[index].references],
    )


def main():
    a = copula_knowledge()
    with PATH.open(encoding="utf-8") as stream:
        standard = build_knowledge(read_resource(stream), base=a)
    source = Source("classifier.transfer", "1", "Project-authored", "In-memory classifier audit", "SYNTHETIC")
    bicycle = ConceptRelation("จักรยาน", "IS_A", "ยานพาหนะ")
    relations = (ConceptRelation("นม", "IS_A", "เครื่องดื่ม"),)
    extra = Resource(
        "classifier.transfer", (source,), (Word("classifier.water", "น้ำเปล่า", "NOUN", source.id),),
        (Sense("classifier.water.sense", "classifier.water", "GROUNDED", "น้ำเปล่า"),),
        (Form("น้ำเปล่า", "classifier.water.sense", "UNMARKED"),),
        (*relations, ConceptRelation("น้ำเปล่า", "IS_A", "เครื่องดื่ม")), (), (),
    )
    b = build_knowledge(jsonl(extra), base=standard)
    related = build_knowledge(jsonl(replace(extra, relations=tuple(
        replace(relation, relation="RELATED") for relation in extra.relations
    ))), base=standard)
    typed_relations = replace(extra, lexemes=(), senses=(), forms=(), relations=relations)
    relation_only = build_knowledge(typed_relations, base=a)
    rows = []
    for case, family, text, expected_a, expected_b in CASES:
        baseline, overlay, reverted = (inspect(text, snapshot) for snapshot in (a, b, a))
        row = dict(id=case, family=family, input=text, expected=[expected_a, expected_b, expected_a],
                   A=baseline, B=overlay, reverted_equal=baseline == reverted,
                   passed=baseline == reverted and matches(baseline, expected_a) and matches(overlay, expected_b))
        if case.startswith("N") or case == "D2":
            row["lexical_trace"] = {key: lexical_trace(text, snapshot) for key, snapshot in (("A", a), ("B", b))}
        rows.append(row)
    indexed = {row["id"]: row for row in rows}

    class_rows = (
        ("V2", "รถยนต์", "ยานพาหนะ", "ACQUIRE"),
        ("A2", "แมว", "สัตว์", "POSSESS"),
        ("B2", "น้ำเปล่า", "เครื่องดื่ม", "ACQUIRE"),
    )
    controls = {
        "base_graph_and_overlay_class_paths": all(
            has_theme(indexed[key]["A"], noun, predicate)
            and has_class_path(indexed[key]["B"], noun, parent) and not indexed[key]["B"]["proof"]
            for key, noun, parent, predicate in class_rows
        ),
        "untouched_graph_theme": all(has_theme(indexed["T1"][key], "ช้าง", "ACQUIRE") for key in ("A", "B")),
        "ungrounded_device_count": all(indexed["D2"][key]["unknown"] == ["เครื่อง"] for key in ("A", "B")),
        "transitive_compatibility": all(
            has_class_path(indexed["T2"][key], "ชาเย็น", "เครื่องดื่มเย็น", "เครื่องดื่ม")
            for key in ("A", "B")
        ),
        "untouched_transfer": all(row["A"] == row["B"] for row in rows
                                  if row["id"] in ("P1", "P2", "P3", "D1", "D3", "T1", "T2", "T3")),
        "retained_lexical_evidence": all(
            any(edge["surface"] == noun and edge["kind"] == "NOUN"
                for edge in indexed[key]["lexical_trace"]["B"]["lexemes"])
            for key, noun in (("N1", "รถยนต์"), ("N2", "หนังสือ"), ("N3", "โทรศัพท์"))
        ),
        "unresolved_quantity": all(
            indexed["N7"]["lexical_trace"][key]["unresolved"] == [{"role": "THEME", "quantity_parts": [(2, "ตัว")]}]
            and indexed["N7"][key]["unknown"] == ["ซซซ"]
            for key in ("A", "B")
        ),
    }
    row = indexed["L3"]
    licensed = inspect(row["input"], relation_only)
    diagnostic = inspect(row["input"], related)
    variants = [dict(id="L3", relation_only=licensed, related=diagnostic,
                     passed=matches(licensed, row["expected"][1])
                     and has_class_path(licensed, "นม", "เครื่องดื่ม")
                     and matches(diagnostic, "UNSUPPORTED"))]

    validations = []
    for label, action, expected in (
        ("device_lexical_id", lambda: unit_probe(a, "GROUNDED", ("r15.phone",)), "unreviewed_supplement_grounding"),
        ("device_class", lambda: unit_probe(a, "GROUNDED", ("class.DEVICE",)), "unreviewed_supplement_grounding"),
        ("relations_only_jsonl", lambda: jsonl(typed_relations), "empty_lexical_resource"),
        ("bicycle_duplicate", lambda: build_knowledge(
            jsonl(replace(extra, relations=(*extra.relations, bicycle))), base=standard
        ), "duplicate_concept_edge"),
    ):
        try:
            action()
        except ValueError as error:
            actual = str(error)
        else:
            actual = "ACCEPTED"
        validations.append(dict(id=label, expected=expected, actual=actual, passed=actual == expected))
    observed = unit_probe(a, "LEXICAL_ONLY", ())
    device = inspect(indexed["D2"]["input"], observed)
    controls["device_diagnostic_only"] = (matches(device, "UNSUPPORTED")
                                          and [(row.entry.kind, row.entry.status) for row in observed.exact("เครื่อง")]
                                          == [("CLASSIFIER", "LEXICAL_ONLY")])
    controls["bicycle_graph_separation"] = (
        any(edge.relation == "IS_A" and edge.target == bicycle.target
            for edge in a.concept_graph.direct(bicycle.concept))
        and not list(a.ancestor_paths(bicycle.concept))
        and indexed["L1"]["B"] == indexed["L1"]["A"]
        and indexed["L2"]["B"] == indexed["L2"]["A"]
    )
    print(json.dumps(dict(
        python=sys.version.split()[0], schema="thai-lexical-kb.1",
        fingerprints={label: snapshot_authority(snapshot).graph_fingerprint
                      for label, snapshot in (("A", a), ("B", b), ("A_reverted", a), ("relation_only", relation_only))},
        cases=rows, evidence_checks=controls, variants=variants, validation=validations,
        lexical_only_device=device,
    ), ensure_ascii=False, indent=2))
    return int(not (all(controls.values()) and all(row["passed"] for row in (*rows, *variants, *validations))))


if __name__ == "__main__":
    raise SystemExit(main())
