"""Frozen R31 report, knowledge and publication oracles."""

from io import StringIO
import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.knowledge import build_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.model import Act, Frame
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.planner import plan


class FoundationR31Tests(unittest.TestCase):
    def test_direct_affect_preserves_semantic_roles_and_operators(self):
        cases = (
            ("เมื่อวานเขาเหนื่อยมาก", "THIRD_PARTY", "PAST", "ASSERTED", "POSITIVE",
             "เมื่อวานคนที่พูดถึงเหนื่อยมาก"),
            ("เมื่อวานคุณเหนื่อยมาก", "ADDRESSEE", "PAST", "ASSERTED", "POSITIVE", "เมื่อวานผมเหนื่อยมาก"),
            ("เมื่อเช้าเขาไม่กังวลมาก", "THIRD_PARTY", "PAST", "ASSERTED", "NEGATIVE",
             "เมื่อเช้าคนที่พูดถึงไม่กังวลมาก"),
            ("เขาคงเหนื่อยมาก", "THIRD_PARTY", None, "POSSIBLE", "POSITIVE", "คนที่พูดถึงอาจเหนื่อยมาก"),
        )
        for text, actor, time, modality, polarity, detail in cases:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.actor, frame.time, frame.modality, frame.polarity),
                                 ("FEEL", actor, time, modality, polarity))
                self.assertEqual(frame.degree, "HIGH")
                self.assertIn(detail, result.plan.text)
                self.assertIn("ที่เล่า", result.plan.text)

    def test_timed_activity_without_a_modified_nominal(self):
        for text, label in (("เมื่อวานเขาดื่มน้ำ", "เมื่อวานคนที่พูดถึงดื่มน้ำ"),
                            ("เมื่อเช้าเขาอ่านหนังสือ", "เมื่อเช้าคนที่พูดถึงอ่านหนังสือ")):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertIsNone(result.frames[0].argument_phrase)
                self.assertIn(label, result.plan.text)

    def test_planner_alone_uses_typed_frame(self):
        frame = Frame("FEEL", "JOY", actor="THIRD_PARTY", time="PAST", degree="HIGH")
        reply = plan(view("x"), "SUPPORTED", (), (frame,), (Act("STATE", (0, 1)),), (),
                     conversation_foundation=True)
        self.assertIn("ก่อนหน้านี้คนที่พูดถึงดีใจมาก", reply.text)

    def test_report_realizer_does_not_supply_defaults_as_evidence(self):
        for text, stated, unwanted in (
            ("เขาไม่ขี้เกียจมาก", "ไม่ขี้เกียจมาก", "ไม่ยังไม่"),
            ("เมื่อวานผมอ่าน", "เมื่อวานคุณอ่าน", "หนังสือ"),
            ("พรุ่งนี้เขาจะไม่เหนื่อย", "จะไม่เหนื่อย", "ตั้งใจ"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertIn(stated, result.plan.text)
                self.assertNotIn(unwanted, result.plan.text)

    def test_independent_partial_reuses_direct_report(self):
        base = "เมื่อวานเขาเหนื่อยมาก"
        result = analyze("ผมไปร้านกาแฟมา. " + base)
        self.assertEqual(result.status, "PARTIAL")
        self.assertEqual(result.sufficiency.unresolved, "OPTIONAL")
        self.assertIn("เมื่อวานคนที่พูดถึงเหนื่อยมาก", result.plan.text)
        self.assertEqual(result.plan.text, analyze(base).plan.text)
        self.assertIn("independent clause", result.plan.basis)
        self.assertEqual(result.candidates[result.selected_indices[0]].references[0].role, "DESTINATION")

    def test_scope_and_missing_evidence_controls(self):
        for text, status, strategy in (
            ("วันนี้เหนื่อยมาก", "SUPPORTED", "ACKNOWLEDGE_AFFECT"),
            ("คุณเหนื่อยมากไหม", "SUPPORTED", "CONFIRM_LIMIT"),
            ("เขาพูดว่า“เมื่อวานเขาเหนื่อยมาก”", "SUPPORTED", "ACKNOWLEDGE_SCOPED"),
            ("ถ้าพรุ่งนี้ต้องสอบคงเหนื่อยมาก", "SUPPORTED", "ACKNOWLEDGE_SCOPED"),
            ("ผมไปห้างมาสนุกมาก", "PARTIAL", "CLARIFY_PARTIAL_ELABORATION"),
            ("รองเท้าคับ", "UNSUPPORTED", "UNSUPPORTED"),
            ("แกเป็นใคร", "AMBIGUOUS", "CLARIFY_REFERENT"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual((result.status, result.plan.strategy), (status, strategy))
        limited = analyze("เมื่อวานเขาเหนื่อยมาก", budget=Budget(max_edges=1))
        self.assertEqual(limited.status, "ABSTAIN")
        self.assertFalse(limited.frames)

    def test_resource_only_transfer_and_snapshot_isolation(self):
        resource = read_resource(StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r31"}
{"type":"source","id":"R31_TEST","version":"1","license":"Project-authored","origin":"Synthetic test aliases and noun classes","review":"SYNTHETIC"}
{"type":"lexeme","id":"r31.fatigue","canonical":"ล้ากายทดลอง","kind":"AFFECT","source":"R31_TEST"}
{"type":"sense","id":"r31.fatigue.sense","lexeme":"r31.fatigue","status":"GROUNDED","concept":"TIREDNESS"}
{"type":"form","surface":"ล้ากายทดลอง","sense":"r31.fatigue.sense","register":"UNMARKED"}
{"type":"lexeme","id":"r31.notebook","canonical":"สมุดสีครามทดลอง","kind":"NOUN","source":"R31_TEST"}
{"type":"sense","id":"r31.notebook.sense","lexeme":"r31.notebook","status":"GROUNDED","concept":"สมุดสีครามทดลอง"}
{"type":"form","surface":"สมุดสีครามทดลอง","sense":"r31.notebook.sense","register":"UNMARKED"}
{"type":"relation","concept":"สมุดสีครามทดลอง","relation":"IS_A","target":"สมุด"}
"""))
        original = foundation_knowledge()
        extended = build_knowledge(resource, base=original)
        for text, predicate, fragment in (
            ("เมื่อวานเขาล้ากายทดลองมาก", "FEEL", "เมื่อวานคนที่พูดถึงเหนื่อยมาก"),
            ("เมื่อเช้าเขาอ่านสมุดสีครามทดลอง", "DO_ACTIVITY", "เมื่อเช้าคนที่พูดถึงอ่านสมุดสีครามทดลอง"),
        ):
            with self.subTest(text=text):
                before = analyze(text, knowledge=original, conversation_foundation=True)
                after = analyze(text, knowledge=extended, conversation_foundation=True)
                self.assertNotEqual(before.status, "SUPPORTED")
                self.assertEqual(after.status, "SUPPORTED")
                self.assertEqual(after.frames[0].predicate, predicate)
                self.assertTrue(any(edge.entry.source == "R31_TEST" for edge in after.lexemes))
                if predicate == "DO_ACTIVITY":
                    self.assertTrue(any(edge.target == "สมุด" for edge in after.concept_evidence))
                self.assertEqual(before, analyze(text, knowledge=original, conversation_foundation=True))
                self.assertIn(fragment, after.plan.text)

    def test_publication_distinguishes_report_and_memory_authority(self):
        first = new_session("r31-public")
        sink = StringIO()

        def send(state, text, write=sink.write):
            return step(state, text, write=write, flush=sink.flush)

        report = send(first, "เมื่อวานเขาเหนื่อยมาก")
        self.assertEqual(report.publication, "PUBLISHED")
        self.assertEqual(report.text, sink.getvalue())
        self.assertIn("เมื่อวานคนที่พูดถึงเหนื่อยมาก", report.text)
        self.assertIsNone(report.memory_proposal)
        self.assertIs(report.state.memory, first.memory)
        self.assertNotIn("PUBLISHED_FOLLOW_UP", report.response_provenance)
        failed = send(report.state, "จำไว้ว่า ผมมีขนม 5 ชิ้น", lambda _: 0)
        self.assertEqual(failed.publication, "PUBLICATION_UNCONFIRMED")
        self.assertIs(failed.state.memory, first.memory)
        self.assertEqual(send(failed.state, "ผมเหลือขนมเท่าไหร่").memory_status, "UNKNOWN")
        written = send(failed.state, "จำไว้ว่า ผมมีขนม 5 ชิ้น")
        self.assertEqual(written.memory_status, "WRITE")
        simulated = send(written.state, "ถ้าหักขนมของผม 3 ชิ้น จะเหลือเท่าไหร่")
        self.assertEqual(simulated.memory_status, "SIMULATED")
        self.assertIn("2 ชิ้น", simulated.text)
        self.assertIs(simulated.state.memory, written.state.memory)
        self.assertIn("5 ชิ้น", send(simulated.state, "ผมเหลือขนมเท่าไหร่").text)
