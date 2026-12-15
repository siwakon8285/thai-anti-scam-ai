"""Public behavior and evidence ownership for project classifier paths."""

from dataclasses import replace
from unittest import TestCase

from experiments.thai_pilot import analyze
from experiments.thai_pilot.knowledge import ConceptRelation, Resource, build_knowledge
from experiments.thai_pilot.knowledge_r17 import copula_knowledge
from experiments.thai_pilot.source_binding import CandidateOwner, admit_candidate, candidate_is_admitted


def with_relations(snapshot, *relations):
    resource = Resource("classifier.contract.1", (), (), (), (), relations, (), ())
    return build_knowledge(resource, base=snapshot)


def read(text, snapshot):
    return analyze(text, knowledge=snapshot, graph_profile="E", conversation_foundation=True,
                   compositional=True, joint_recovery=True)


class ConceptClassifierTests(TestCase):
    def assert_owned(self, result, predicates):
        self.assertEqual(result.status, "SUPPORTED", result.issues)
        self.assertEqual(tuple(frame.predicate for frame in result.frames), predicates)
        selected, = result.selected_indices
        candidate = result.candidates[selected]
        owner = result._sources.registered_owner(candidate)
        self.assertTrue(candidate_is_admitted(owner))
        witness = result.plan.publication_decision.result.witness
        grants = (witness,) if len(predicates) == 1 else witness
        for frame, owned, grant in zip(result.frames, candidate.frames, grants, strict=True):
            self.assertIs(frame, owned)
            self.assertIs(grant.owner, owner)
            self.assertIs(grant.frame, frame)
        return owner

    def test_project_paths_license_counted_possession_and_acquisition(self):
        snapshot = copula_knowledge()
        examples = (
            ("G1", "เขามีจักรยานสามคัน", "POSSESS", "จักรยาน", (3, "คัน"), ("ยานพาหนะ",)),
            ("G2", "เขาได้จักรยานมาสองคัน", "ACQUIRE", "จักรยาน", (2, "คัน"), ("ยานพาหนะ",)),
            ("T1", "เขามีรถรางสองคัน", "POSSESS", "รถราง", (2, "คัน"), ("ยานพาหนะโดยสาร", "ยานพาหนะ")),
            ("T2", "เขาได้น้ำขิงมาสองขวด", "ACQUIRE", "น้ำขิง", (2, "ขวด"), ("น้ำสมุนไพร", "เครื่องดื่ม")),
            ("T4", "เขาดื่มน้ำขิงสองขวด", "DO_ACTIVITY", "น้ำขิง", (2, "ขวด"), ("น้ำสมุนไพร", "เครื่องดื่ม")),
        )
        for case, text, predicate, noun, quantity, targets in examples:
            with self.subTest(id=case):
                result = read(text, snapshot)
                owner = self.assert_owned(result, (predicate,))
                frame, = result.frames
                self.assertEqual((frame.object, frame.quantity), (noun, quantity))
                part = frame.argument_phrase.parts[-1]
                self.assertEqual(tuple(edge.target for edge in part.class_evidence), targets)
                self.assertFalse(result.graph_inferences)
                for edge in part.class_evidence:
                    self.assertTrue(any(item is edge for item in snapshot.concept_graph.direct(edge.concept)))
                    self.assertTrue(any(item is edge for item in result.concept_evidence))
                for operand in (frame.argument_phrase.head, *part.lexemes):
                    self.assertTrue(any(edge is operand for edge in owner.candidate.lexical_path))

    def test_project_quantity_and_classification_have_independent_grants(self):
        clauses = ("นี่ไม่ใช่จักรยาน", "เขาได้จักรยานมาสองคัน")
        for order, predicates in ((clauses, ("CLASSIFY", "ACQUIRE")), (clauses[::-1], ("ACQUIRE", "CLASSIFY"))):
            with self.subTest(id="G3", order=order):
                result = analyze(". ".join(order))
                self.assert_owned(result, predicates)
                by_predicate = {frame.predicate: frame for frame in result.frames}
                self.assertEqual(by_predicate["CLASSIFY"].polarity, "NEGATIVE")
                self.assertEqual(by_predicate["ACQUIRE"].quantity, (2, "คัน"))
                self.assertEqual({frame.object for frame in result.frames}, {"จักรยาน"})

    def test_project_classifier_and_wordnet_theme_coexist_in_both_clause_orders(self):
        snapshot = copula_knowledge()
        clauses = ("เขามีจักรยานสามคัน", "เขาได้ช้างมาสองตัว")
        for order, predicates in ((clauses, ("POSSESS", "ACQUIRE")), (clauses[::-1], ("ACQUIRE", "POSSESS"))):
            with self.subTest(id="T5", order=order):
                result = read(". ".join(order), snapshot)
                self.assert_owned(result, predicates)
                frames = {frame.object: frame for frame in result.frames}
                path_edge, = frames["จักรยาน"].argument_phrase.parts[-1].class_evidence
                self.assertIs(path_edge, snapshot.concept_graph.direct("จักรยาน")[0])
                self.assertEqual(frames["จักรยาน"].quantity, (3, "คัน"))
                self.assertEqual(frames["ช้าง"].quantity, (2, "ตัว"))
                proof, = result.graph_inferences
                self.assertIs(proof, frames["ช้าง"].argument_phrase.head.inference)
                self.assertEqual((proof.anchor.predicate, proof.anchor.role), ("ACQUIRE", "THEME"))

    def test_issued_quantity_does_not_accept_foreign_project_evidence(self):
        snapshot = copula_knowledge()
        result = read("เขาได้จักรยานมาสองคัน", snapshot)
        owner = self.assert_owned(result, ("ACQUIRE",))
        frame, = result.frames
        phrase = frame.argument_phrase
        part, = phrase.parts
        proof, = part.class_evidence
        other = with_relations(snapshot)
        foreign, = other.concept_graph.direct("จักรยาน")
        self.assertEqual(foreign, proof)
        self.assertIsNot(foreign, proof)
        for label, evidence, quantity in (
            ("copied", (replace(proof),), frame.quantity),
            ("foreign_snapshot", (foreign,), frame.quantity),
            ("missing", (), frame.quantity),
            ("wrong_amount", (proof,), (3, "คัน")),
        ):
            with self.subTest(id="N4", evidence=label):
                new_part = replace(part, class_evidence=evidence)
                new_frame = replace(frame, quantity=quantity, argument_phrase=replace(phrase, parts=(new_part,)))
                candidate = replace(owner.candidate, frames=(new_frame,), concept_evidence=evidence)
                forged = CandidateOwner(owner.origin, candidate)
                self.assertEqual(admit_candidate(forged)[0], "FOREIGN_CLASSIFIER_EVIDENCE")
                self.assertFalse(candidate_is_admitted(forged))
                self.assertTrue(candidate_is_admitted(owner))

    def test_unlicensed_relations_and_duplicate_edges_do_not_add_compatibility(self):
        snapshot = copula_knowledge()
        with self.assertRaisesRegex(ValueError, "^duplicate_concept_edge$"):
            with_relations(snapshot, ConceptRelation("จักรยาน", "IS_A", "ยานพาหนะ"))
        for relation in ("RELATED", "INSTANCE_OF"):
            with self.subTest(id="N3", relation=relation):
                altered = with_relations(snapshot, ConceptRelation("โทรศัพท์", relation, "ยานพาหนะ"))
                result = read("เขาได้โทรศัพท์มาสองคัน", altered)
                self.assertFalse(result.frames or result.graph_inferences)
                self.assertIsNone(result.plan.publication_decision)

    def test_preserved_lexical_and_wordnet_routes_and_negative_controls(self):
        snapshot = copula_knowledge()
        for text, predicate, quantity, graph_proof in (
            ("เขาได้รถยนต์มาสองคัน", "ACQUIRE", (2, "คัน"), True),
            ("เขามีแมวสามตัว", "POSSESS", (3, "ตัว"), True),
            ("เขาได้หนังสือมาสองเล่ม", "ACQUIRE", (2, "เล่ม"), False),
        ):
            with self.subTest(text=text):
                result = read(text, snapshot)
                self.assert_owned(result, (predicate,))
                self.assertEqual(result.frames[0].quantity, quantity)
                self.assertEqual(bool(result.graph_inferences), graph_proof)
        result = read("เขาได้ช้างมาสองตัว. นี่ไม่ใช่จักรยาน", snapshot)
        owner = self.assert_owned(result, ("ACQUIRE", "CLASSIFY"))
        proof, = result.graph_inferences
        self.assertIs(proof, owner.candidate.frames[0].argument_phrase.head.inference)
        self.assertEqual((proof.anchor.predicate, proof.anchor.role), ("ACQUIRE", "THEME"))
        for text, status in (("เขาได้จักรยานมาสองตัว", "UNSUPPORTED"),
                             ("เขาได้โทรศัพท์มาสองเครื่อง", "UNSUPPORTED"),
                             ("เขาได้ลามาสองตัว", "AMBIGUOUS"),
                             ("เขามีซซซสองตัว", "PARTIAL")):
            with self.subTest(text=text):
                result = read(text, snapshot)
                self.assertEqual(result.status, status)
                self.assertFalse(result.frames or result.graph_inferences)
                self.assertIsNone(result.plan.publication_decision)
                if status == "PARTIAL":
                    self.assertEqual(tuple(result.view.nfc[a:b] for a, b in result.unknown), ("ซซซ",))
