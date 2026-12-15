"""Public contrasts for lexical noun knowledge and counted semantic roles."""

from dataclasses import replace
from pathlib import Path
from unittest import TestCase

from experiments.thai_pilot import analyze
from experiments.thai_pilot.knowledge import ConceptRelation, build_knowledge, load_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import copula_knowledge
from experiments.thai_pilot.lexicon import edge_is_issued
from experiments.thai_pilot.source_binding import candidate_is_admitted


RESOURCE = Path(__file__).resolve().parents[1] / "experiments/thai_pilot/noun_roles.jsonl"


def analyze_with(text, snapshot):
    return analyze(text, knowledge=snapshot, graph_profile="E", conversation_foundation=True,
                   compositional=True, joint_recovery=True)


class NounRoleTests(TestCase):
    def assert_owned_frame(self, result, expected):
        self.assertEqual(result.status, "SUPPORTED", result.issues)
        selected, = result.selected_indices
        candidate = result.candidates[selected]
        frame, = result.frames
        self.assertEqual((frame.predicate, frame.actor, frame.object, frame.polarity, frame.quantity), expected)
        self.assertEqual((frame.scope, frame.modality), ("DIRECT", "ASSERTED"))
        self.assertIs(frame, candidate.frames[0])
        owner = result._sources.registered_owner(candidate)
        self.assertTrue(candidate_is_admitted(owner))
        self.assertIs(owner.origin.view, result.view)
        grant = result.plan.publication_decision.result.witness
        self.assertIs(grant.owner, owner)
        self.assertIs(grant.frame, frame)
        self.assertTrue(all(any(piece is edge.evidence for edge in candidate.lexical_path)
                            for piece in frame.evidence))
        return frame

    def test_classification_and_counted_theme_keep_semantics_in_both_snapshot_orders(self):
        base = copula_knowledge()
        overlay = load_knowledge(RESOURCE, base=base)
        cases = (
            ("รถยนต์", "นี่ไม่ใช่รถยนต์", "PROXIMAL", "เขาได้รถยนต์มาสองคัน", "ACQUIRE",
             (2, "คัน"), "VEHICLE", "ยานพาหนะ", "noun-roles.car.sense"),
            ("แมว", "นั่นไม่ใช่แมว", "DISTAL", "เขามีแมวสามตัว", "POSSESS",
             (3, "ตัว"), "ANIMAL", "สัตว์", "noun-roles.cat.sense"),
        )
        for noun, classification, actor, counted, predicate, quantity, label, parent, sense in cases:
            for order in ((base, overlay), (overlay, base)):
                for snapshot in order:
                    enabled = snapshot is overlay
                    with self.subTest(noun=noun, overlay_first=order[0] is overlay, enabled=enabled):
                        category = analyze_with(classification, snapshot)
                        if enabled:
                            self.assert_owned_frame(category, ("CLASSIFY", actor, noun, "NEGATIVE", None))
                            category_head, = (edge for edge in category.lexemes if edge.surface == noun)
                            self.assertIs(category_head.entry, snapshot.sense(sense)[0].entry)
                            self.assertFalse(category.graph_inferences)
                        else:
                            self.assertEqual(category.status, "UNSUPPORTED")
                            self.assertIsNone(category.plan.publication_decision)
                        result = analyze_with(counted, snapshot)
                        frame = self.assert_owned_frame(result, (predicate, "THIRD_PARTY", noun, "POSITIVE", quantity))
                        head = frame.argument_phrase.head
                        if enabled:
                            self.assertFalse(result.graph_inferences)
                            self.assertIs(head.entry, category_head.entry)
                            self.assertEqual(frame.argument_phrase.parts[-1].class_evidence,
                                             (ConceptRelation(noun, "IS_A", parent),))
                        else:
                            self.assert_graph_theme(result, frame, label)
                        self.assertTrue(edge_is_issued(head, result.view, snapshot))
                        foreign = base if enabled else overlay
                        self.assertFalse(edge_is_issued(head, result.view, foreign))
                        self.assertFalse(edge_is_issued(head, category.view, snapshot))

    def assert_graph_theme(self, result, frame, label):
        candidate = result.candidates[result.selected_indices[0]]
        proof, = candidate.graph_inferences
        inferred = frame.argument_phrase.head
        self.assertIs(proof, inferred.inference)
        self.assertIs(proof.evidence, inferred.evidence)
        self.assertTrue(any(item is proof for item in result.graph_inferences))
        self.assertEqual((proof.anchor.label, proof.anchor.predicate, proof.anchor.role),
                         (label, frame.predicate, "THEME"))

    def test_noun_only_ablation_and_unrelated_graph_theme(self):
        base = copula_knowledge()
        with RESOURCE.open(encoding="utf-8") as stream:
            resource = read_resource(stream)
        noun_only = build_knowledge(replace(resource, relations=()), base=base)
        for text in ("เขาได้รถยนต์มาสองคัน", "เขามีแมวสามตัว"):
            with self.subTest(text=text):
                result = analyze_with(text, noun_only)
                self.assertEqual(result.status, "UNSUPPORTED")
                self.assertFalse(result.frames or result.graph_inferences)
        for snapshot in (base, load_knowledge(RESOURCE, base=base)):
            with self.subTest(overlay=snapshot is not base):
                result = analyze_with("เขาได้ช้างมาสองตัว", snapshot)
                frame = self.assert_owned_frame(result, ("ACQUIRE", "THIRD_PARTY", "ช้าง", "POSITIVE", (2, "ตัว")))
                self.assert_graph_theme(result, frame, "ANIMAL")
                self.assertTrue(edge_is_issued(frame.argument_phrase.head, result.view, snapshot))
                ambiguous = analyze_with("เขาได้ลามาสองตัว", snapshot)
                self.assertEqual(ambiguous.status, "AMBIGUOUS")
                self.assertFalse(ambiguous.frames)
                self.assertIsNone(ambiguous.plan.publication_decision)

    def test_independent_clauses_keep_classification_and_acquisition_in_both_orders(self):
        snapshot = load_knowledge(RESOURCE, base=copula_knowledge())
        clauses = ("เขาได้รถยนต์มาสองคัน", "นี่ไม่ใช่รถยนต์")
        predicates = ("ACQUIRE", "CLASSIFY")
        for order, expected in ((clauses, predicates), (clauses[::-1], predicates[::-1])):
            with self.subTest(order=order):
                result = analyze_with(". ".join(order), snapshot)
                self.assertEqual((result.status, result.plan.strategy), ("SUPPORTED", "ACKNOWLEDGE_COMPOSITE"))
                self.assertEqual(tuple(frame.predicate for frame in result.frames), expected)
                self.assertEqual({(frame.predicate, frame.object, frame.polarity, frame.quantity)
                                  for frame in result.frames},
                                 {("ACQUIRE", "รถยนต์", "POSITIVE", (2, "คัน")),
                                  ("CLASSIFY", "รถยนต์", "NEGATIVE", None)})
                selected, = result.selected_indices
                candidate = result.candidates[selected]
                owner = result._sources.registered_owner(candidate)
                self.assertTrue(candidate_is_admitted(owner))
                grants = result.plan.publication_decision.result.witness
                for frame, owned, grant in zip(result.frames, candidate.frames, grants, strict=True):
                    self.assertIs(frame, owned)
                    self.assertIs(grant.frame, frame)
                    self.assertIs(grant.owner, owner)

    def test_lexical_controls_and_unlicensed_constructions(self):
        snapshot = load_knowledge(RESOURCE, base=copula_knowledge())
        for text, expected in (
            ("นี่ไม่ใช่หนังสือ", ("CLASSIFY", "PROXIMAL", "หนังสือ", "NEGATIVE", None)),
            ("นี่ไม่ใช่โทรศัพท์", ("CLASSIFY", "PROXIMAL", "โทรศัพท์", "NEGATIVE", None)),
            ("เขาได้หนังสือมาสองเล่ม", ("ACQUIRE", "THIRD_PARTY", "หนังสือ", "POSITIVE", (2, "เล่ม"))),
            ("เขาได้รถยนต์", ("ACQUIRE", "THIRD_PARTY", "รถยนต์", "POSITIVE", None)),
            ("ใช่ครับ", ("POLAR_RESPONSE", None, None, "POSITIVE", None)),
            ("ไม่ใช่ครับ", ("POLAR_RESPONSE", None, None, "NEGATIVE", None)),
        ):
            with self.subTest(text=text):
                result = analyze_with(text, snapshot)
                self.assert_owned_frame(result, expected)
                self.assertFalse(result.graph_inferences)
        for text in ("เขาได้รถยนต์มาสองตัว", "เขามีแมวสามคัน",
                     "เขาได้โทรศัพท์มาสองเครื่อง", "รถยนต์เป็นสิ่งที่เขาได้รับมา",
                     "เขาได้รถยนต์มา แต่สิ่งนี้ไม่ใช่รถยนต์"):
            with self.subTest(text=text):
                result = analyze_with(text, snapshot)
                self.assertEqual(result.status, "UNSUPPORTED")
                self.assertFalse(result.frames)
                self.assertIsNone(result.plan.publication_decision)
        result = analyze_with("เขาไม่ใช่ครู. ผมอ่านปุ้มมา", snapshot)
        self.assertEqual((result.status, result.plan.strategy), ("PARTIAL", "ACKNOWLEDGE_CLASSIFICATION"))
        self.assertEqual(tuple(result.view.nfc[start:end] for start, end in result.unknown), ("ผมอ่านปุ้มมา",))
