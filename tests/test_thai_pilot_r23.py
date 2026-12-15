"""Public R23 oracles fixed before changing runtime."""

import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.experimental_context import new_session, step

from tests._pilot_provenance_fixtures import plan_owned


class SemanticCompositionR23(unittest.TestCase):
    def turn(self, state, text):
        return step(state, text, write=len, flush=lambda: None)

    def test_orphan_mark_and_anchored_particle(self):
        for text, concept, edits in (
            ("ทำไีรได้", "DO", 1),
            ("กินไีรดี", "EAT", 1),
            ("เพราะผมขี้เกรียจครั", "LOW_MOTIVATION", 2),
            ("วันนี้เหนื่ยครั", "TIREDNESS", 2),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertEqual(result.frames[0].concept, concept)
                self.assertEqual(sum(edit.decision == "ACCEPTED" for edit in result.spelling), edits)
                self.assertEqual(result.view.raw, text)
        edit, = [edit for edit in analyze("ทำไีรได้").spelling if edit.decision == "ACCEPTED"]
        self.assertEqual((edit.edit.before, edit.edit.evidence.raw_span), ("ี", (3, 4)))

    def test_question_range_and_incomplete_requests(self):
        for text in ("ทำอะไรได้บ้าง", "คุณอ่านอะไรได้บ้าง"):
            with self.subTest(text=text):
                frame, = analyze(text).frames
                self.assertTrue(frame.ability)
                self.assertEqual((frame.modality, frame.question_range), ("QUESTIONED", "OPEN_SET"))
        for text, recipient in (("ทำอะไรให้ผมหน่อย", "SPEAKER"), ("อ่านอะไรให้เขาหน่อย", "THIRD_PARTY")):
            with self.subTest(text=text):
                result = analyze(text)
                frame, = result.frames
                self.assertEqual((frame.modality, frame.object), ("REQUESTED", None))
                self.assertEqual(frame.recipient_label, recipient)
                self.assertEqual(result.plan.strategy, "CLARIFY_REQUEST_THEME")

    def test_attention_is_not_an_assertion(self):
        for text in ("คุณ", "คุณครับ", "คุณคะ", "คุณคร้าบ"):
            result = analyze(text)
            self.assertEqual((result.status, result.acts[0].function), ("SUPPORTED", "GET_ATTENTION"))
            self.assertFalse(result.frames)
        self.assertNotEqual(analyze("แก").plan.strategy, "ACKNOWLEDGE_ATTENTION")

    def test_complete_and_partial_elaboration(self):
        for text in ("ผมไปห้างมาสนุกมาก", " ผมไปห้างมาสนุกมาก"):
            result = analyze(text)
            frame, = result.frames
            self.assertEqual((result.status, frame.concept, frame.degree), ("PARTIAL", "ENJOYMENT", "HIGH"))
            self.assertEqual((frame.actor, frame.scope, frame.modality), (None, "UNRESOLVED", "UNRESOLVED"))
            self.assertEqual(result.plan.strategy, "CLARIFY_PARTIAL_ELABORATION")
        result = analyze("วันนี้ผมไปเที่ยวมาสนุกมาก")
        self.assertEqual((result.status, result.relations[0].kind), ("SUPPORTED", "ELABORATION"))
        self.assertIsNone(result.frames[1].actor)
        for text in ("ถ้าผมไปห้างมาสนุกมาก", "ผมไม่ได้ไปห้างมาสนุกมาก",
                     "เขาบอกว่า “ผมไปห้างมาสนุกมาก”", "ผมไปห้างมาสนุกมากไหม"):
            self.assertFalse(any(frame.scope == "UNRESOLVED" for frame in analyze(text).frames), text)

    def test_classified_quantities_and_authorization(self):
        state = new_session("r23-quantities")
        for text, predicate, actor, amount, classifier, aspect in (
            ("ผมได้ขนมมา5ชิ้น", "ACQUIRE", "SPEAKER", 5, "ชิ้น", "PRIOR"),
            ("ผมมีขนม5ชิ้น", "POSSESS", "SPEAKER", 5, "ชิ้น", None),
            ("เขามีหนังสือ ๐ เล่ม", "POSSESS", "THIRD_PARTY", 0, "เล่ม", None),
            ("ฉันมีสมุด 2 เล่ม", "POSSESS", "SPEAKER", 2, "เล่ม", None),
        ):
            with self.subTest(text=text):
                turn = self.turn(state, text)
                frame, = turn.analysis.frames
                self.assertEqual((frame.predicate, frame.actor, *frame.quantity, frame.aspect),
                                 (predicate, actor, amount, classifier, aspect))
                self.assertIn(str(amount) + " " + classifier, turn.text)
                self.assertIs(turn.state.memory, state.memory)
                self.assertIsNone(turn.memory_proposal)
                state = turn.state
        for text in ("ผมมีขนม 2 เล่ม", "ผมมีขนม 2.5 ชิ้น", "ผมมีขนม ๕2 ชิ้น"):
            self.assertFalse(any(frame.quantity for frame in analyze(text).frames), text)

    def test_final_provenance_and_context_boundary(self):
        first = self.turn(new_session("r23-context"), "วันนี้ผมไปเที่ยวมา")
        second = self.turn(first.state, "สนุกมาก")
        self.assertIn("PUBLISHED_FOLLOW_UP", second.response_provenance)
        self.assertIsNone(second.context_origin)
        self.assertIsNone(second.analysis.frames[0].actor)
        self.assertTrue(second.text.startswith(second.analysis.plan.text))
        clarify = self.turn(second.state, "ทำอะไรได้")
        answer = self.turn(clarify.state, "ถามคุณ")
        self.assertEqual(answer.context_origin, clarify.turn_id)
        self.assertIn("CONTEXT_RESOLUTION", answer.response_provenance)

    def test_exhaustion_and_exact_negative_controls(self):
        self.assertEqual(analyze("ทำไีรได้", budget=Budget(max_spelling_steps=1)).status, "ABSTAIN")
        for text in ("ไม่อยากกินข้าว", "คุณมาทำอะไร", "หวัดดีคับ"):
            self.assertFalse(any(edit.decision == "ACCEPTED" for edit in analyze(text).spelling), text)

    def test_same_runtime_with_local_noun_resource(self):
        from io import StringIO
        from experiments.thai_pilot.knowledge import build_knowledge, read_resource
        from experiments.thai_pilot.knowledge_r17 import robust_knowledge

        local = StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r23"}
{"type":"source","id":"R23_FIXTURE","version":"1","license":"Project-authored","origin":"Local test fixture","review":"SYNTHETIC"}
{"type":"lexeme","id":"fixture.eraser","canonical":"ยางลบ","kind":"NOUN","source":"R23_FIXTURE"}
{"type":"sense","id":"fixture.eraser.object","lexeme":"fixture.eraser","status":"GROUNDED","concept":"ยางลบ"}
{"type":"form","surface":"ยางลบ","sense":"fixture.eraser.object","register":"UNMARKED"}
""")
        base = robust_knowledge()
        extra = build_knowledge(read_resource(local), base=base)
        for text, predicate in (("ฉันมียางลบ ๔ ชิ้น", "POSSESS"), ("เขาได้ยางลบมา4ชิ้น", "ACQUIRE")):
            old, new = [analyze(text, knowledge=snapshot, conversation_foundation=True)
                        for snapshot in (base, extra)]
            self.assertFalse(any(frame.quantity for frame in old.frames))
            self.assertEqual(new.status, "SUPPORTED")
            self.assertEqual((new.frames[0].predicate, new.frames[0].object, new.frames[0].quantity),
                             (predicate, "ยางลบ", (4, "ชิ้น")))
            self.assertIn("ยางลบ 4 ชิ้น", new.plan.text)
        self.assertNotEqual(analyze("ฉันมียางลบ ๔ เล่ม", knowledge=extra,
                                    conversation_foundation=True).status, "SUPPORTED")

    def test_independent_planner_and_publication_guards(self):
        from io import StringIO

        analysis = analyze("ผมไปร้านกาแฟมาเหนื่อยมาก")
        self.assertEqual(analysis.status, "PARTIAL")
        response = plan_owned(analysis)
        self.assertIn("เหนื่อยมาก", response.text)
        self.assertNotIn("คุณเหนื่อย", response.text)
        self.assertNotIn("xxxx", response.text)
        sink = StringIO()
        state = new_session("r23-write-boundary")
        for text in ("ผมไปห้างมาสนุกมาก", "ถ้าผมมีหนังสือ 3 เล่ม", "ผมไม่มีหนังสือ 3 เล่ม",
                     "เขาบอก “ฉันมีหนังสือ 3 เล่ม”", "ผมมีหนังสือ 3 เล่มไหม", "ผมชื่อบุคคลสมมตินะ"):
            turn = step(state, text, write=sink.write, flush=sink.flush)
            self.assertEqual(turn.publication, "PUBLISHED")
            self.assertIs(turn.state.memory, state.memory)
            self.assertIsNone(turn.memory_proposal)
            state = turn.state
        self.assertIn(turn.text, sink.getvalue())
