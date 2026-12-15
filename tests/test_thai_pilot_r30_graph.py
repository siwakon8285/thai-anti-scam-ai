"""Frozen R30 oracles for diagnostic observations and noun proof compatibility."""

from io import StringIO
import json
import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.knowledge import build_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge


def supplement(base, status, surfaces):
    records = [
        {"type": "manifest", "schema": "thai-lexical-kb.1", "version": "test.r30.graph"},
        {"type": "source", "id": "R30_GRAPH_FIXTURE", "version": "1", "license": "Project-authored",
         "origin": "In-memory surface observations", "review": "SYNTHETIC"},
    ]
    for index, surface in enumerate(surfaces):
        lexeme = f"r30.fixture.noun{index}"
        sense = f"{lexeme}.sense"
        annotation = ({"concept": surface} if status == "GROUNDED"
                      else {"definition": "รายการสำหรับตรวจรูปคำ"})
        records.extend((
            {"type": "lexeme", "id": lexeme, "canonical": surface, "kind": "NOUN", "source": "R30_GRAPH_FIXTURE"},
            {"type": "sense", "id": sense, "lexeme": lexeme, "status": status, **annotation},
            {"type": "form", "surface": surface, "sense": sense, "register": "UNMARKED"},
        ))
    source = StringIO("\n".join(json.dumps(record, ensure_ascii=False) for record in records))
    return build_knowledge(read_resource(source), base=base)


def read(text, snapshot, **options):
    return analyze(text, knowledge=snapshot, graph_profile="E", conversation_foundation=True, **options)


class R30GraphIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = foundation_knowledge()
        cls.observed = supplement(cls.base, "LEXICAL_ONLY", ("แมว", "รถยนต์", "โกโก้", "น้ำอัดลม", "กำไร"))
        cls.grounded = supplement(cls.base, "GROUNDED", ("แมว",))

    def test_lexical_only_does_not_remove_preexisting_slot_proofs(self):
        cases = (
            ("เขาได้แมวมาสองตัว", "ได้", "ACQUIRE", "แมว", (2, "ตัว"), "PRIOR", "ANIMAL"),
            ("เขามีแมว 2 ตัว", "มี", "POSSESS", "แมว", (2, "ตัว"), None, "ANIMAL"),
            ("เขาได้รถยนต์มา 2 คัน", "ได้", "ACQUIRE", "รถยนต์", (2, "คัน"), "PRIOR", "VEHICLE"),
            ("เขาดื่มโกโก้", "ดื่ม", "DO_ACTIVITY", "โกโก้", None, None, "DRINK"),
        )
        for text, head, predicate, noun, quantity, aspect, label in cases:
            with self.subTest(text=text):
                a = read(text, self.base)
                b = read(text, self.observed)
                self.assertEqual((a.status, b.status), ("SUPPORTED", "SUPPORTED"))
                self.assertEqual((a.frames, a.acts, a.plan, a.graph_inferences),
                                 (b.frames, b.acts, b.plan, b.graph_inferences))
                frame, = b.frames
                self.assertEqual((frame.predicate, frame.object, frame.quantity, frame.aspect),
                                 (predicate, noun, quantity, aspect))
                self.assertEqual((frame.scope, frame.polarity, frame.modality),
                                 ("DIRECT", "POSITIVE", "ASSERTED"))
                observed, = (edge for edge in b.lexemes if edge.surface == noun and edge.entry.status == "LEXICAL_ONLY")
                self.assertTrue(b.graph_inferences)
                for proof in b.graph_inferences:
                    self.assertEqual(proof.evidence, observed.evidence)
                    self.assertIn(proof.evidence, frame.evidence)
                    self.assertEqual(text[slice(*proof.evidence.raw_span)], noun)
                    self.assertEqual(b.view.nfc[slice(*proof.evidence.nfc_span)], noun)
                    self.assertEqual(b.view.nfc[slice(*proof.head_span)], head)
                    self.assertEqual((proof.anchor.role, proof.anchor.label), ("THEME", label))
                    self.assertEqual(proof.anchor.predicate, frame.concept if predicate == "DO_ACTIVITY" else predicate)
                    self.assertEqual(proof.path[-1].target if proof.path else proof.synset, proof.anchor.synset)
                self.assertIn(noun, b.plan.text)
                if quantity:
                    amount, unit = quantity
                    self.assertIn(f"{amount} {unit}", b.plan.text)

    def test_compatible_synsets_still_compete(self):
        text = "เขาดื่มน้ำอัดลม"
        readings = tuple(read(text, snapshot) for snapshot in (self.base, self.observed))
        synsets = []
        for result in readings:
            self.assertEqual(result.status, "AMBIGUOUS")
            self.assertFalse(result.frames or result.graph_inferences)
            self.assertEqual(result.plan.strategy, "CLARIFY_GRAPH_SENSE")
            synsets.append({proof.synset for index in result.selected_indices
                            for proof in result.candidates[index].graph_inferences})
            self.assertGreaterEqual(len(synsets[-1]), 2)
        self.assertEqual(*synsets)

    def test_grounded_binding_and_reviewed_mapping_keep_precedence(self):
        text = "เขาได้แมวมาสองตัว"
        self.assertEqual(read(text, self.base).status, "SUPPORTED")
        result = read(text, self.grounded)
        self.assertEqual(result.status, "UNSUPPORTED")
        self.assertFalse(result.frames or result.graph_inferences)
        for snapshot in (self.base, self.observed):
            result = read("เขาดื่มเบียร์", snapshot)
            self.assertEqual(result.status, "PARTIAL")
            self.assertFalse(result.graph_inferences)

    def test_scope_classifier_and_search_controls(self):
        for snapshot in (self.base, self.observed):
            for text in ("เขาได้แมวมาสองคัน", "เขาได้รถยนต์มา 2 ตัว", "เขาพูดว่า“เขาได้แมวมาสองตัว”",
                         "ผมชื่อแมว", "เขากินกำไร"):
                with self.subTest(text=text):
                    result = read(text, snapshot)
                    self.assertEqual(result.status, "UNSUPPORTED")
                    self.assertFalse(result.frames or result.graph_inferences)
            bounded = read("เขาได้แมวมาสองตัว", snapshot, budget=Budget(max_graph_steps=1))
            self.assertEqual(bounded.status, "ABSTAIN")
            self.assertTrue(bounded.graph_limited)
            self.assertFalse(bounded.frames or bounded.graph_inferences)
        baseline = read("เขามีปลา 2 ตัว", self.base)
        self.assertEqual(baseline.status, "SUPPORTED")
        self.assertEqual(baseline, read("เขามีปลา 2 ตัว", self.observed))

    def test_publication_keeps_diagnostic_only_data_out_of_memory(self):
        for snapshot in (self.base, self.observed):
            session = new_session("r30-graph-authority")
            sink = StringIO()
            reported = step(session, "เขาได้แมวมาสองตัว",
                            write=sink.write, flush=sink.flush, knowledge=snapshot)
            self.assertEqual((reported.publication, reported.strategy), ("PUBLISHED", "ACKNOWLEDGE_QUANTITY"))
            self.assertIn("แมว 2 ตัว", reported.text)
            self.assertIs(reported.state.memory, session.memory)
            self.assertIsNone(reported.memory_proposal)
            command = step(reported.state, "จำไว้ว่า ฉันมีแมว 2 ตัว",
                           write=sink.write, flush=sink.flush, knowledge=snapshot)
            self.assertIs(command.state.memory, session.memory)
            self.assertIsNone(command.memory_proposal)
