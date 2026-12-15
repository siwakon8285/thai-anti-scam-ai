"""Test-first public oracles for recovery and experimental conversation."""

import io
import unittest

from experiments.thai_pilot import analyze


class RetryTests(unittest.TestCase):
    def test_exact_known_attachment_across_families(self):
        for text, concept in (("ฉันเริ่มอ่านช้า", "READ"), ("ฉันเริ่มทำงานเร็ว", "WORK"),
                              ("ฉันหยุดวิ่งสองชั่วโมง", "RUN")):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "AMBIGUOUS")
                self.assertEqual(result.spelling, ())
                leaders = [result.candidates[i] for i in result.selected_indices]
                self.assertEqual({f.concept for c in leaders for f in c.frames}, {concept})
                self.assertEqual({f.event.modifiers[0].attachment for c in leaders for f in c.frames},
                                 {"PHASE", "EVENT"})
                self.assertIn("ATTACHMENT", [stage.stage for stage in result.recovery])
                self.assertFalse(result.frames)

    def test_spelling_sense_and_exact_guards(self):
        corrected = analyze("ฉันอานหนงสือค้าบ")
        self.assertEqual(corrected.status, "SUPPORTED")
        self.assertEqual(sum(p.decision == "ACCEPTED" for p in corrected.spelling), 2)
        self.assertIn("ORTHOGRAPHY", [stage.stage for stage in corrected.recovery])
        for raw in ("ฉันดื่มข้าวช้า", "แกเป็นใคร", "ฉันอ่านข่าว"):
            reading = analyze(raw)
            self.assertFalse(any(stage.stage == "ORTHOGRAPHY" for stage in reading.recovery))
            self.assertFalse(any(p.decision == "ACCEPTED" for p in reading.spelling))

    def test_exact_segmentation_and_sense_candidates_use_evidence(self):
        compound = analyze("ฉันดื่มน้ำชา")
        self.assertEqual(compound.frames[0].object, "น้ำชา")
        self.assertGreater(compound.recovery[0].attempts, 1)
        question = analyze("คุณทำไร")
        self.assertIn("REQUEST_INFO", [act.function for act in question.acts])
        self.assertTrue(any(edge.entry.kind == "NOUN" and edge.surface == "ไร" for edge in question.lexemes))
        self.assertFalse(compound.spelling or question.spelling)

    def test_attachment_budget_returns_no_partial_winner(self):
        from experiments.thai_pilot import Budget
        a = analyze("ฉันเริ่มอ่านช้า", budget=Budget(max_reattach=1))
        self.assertEqual((a.status, a.frames), ("ABSTAIN", ()))
        self.assertTrue(any(s.stage == "ATTACHMENT" and s.limit for s in a.recovery))


class ContextAndMemoryTests(unittest.TestCase):
    def setUp(self):
        from experiments.thai_pilot import experimental_context
        self.e = experimental_context
        self.s = self.e.new_session("trial")

    def turn(self, text, *, fail=False, key=None, advance=True):
        stream = io.StringIO()

        def flush():
            if fail:
                raise OSError("synthetic sink failure")

        result = self.e.step(self.s, text, write=stream.write, flush=flush, key=key)
        if advance:
            self.s = result.state
        self.assertEqual(stream.getvalue(), result.text)
        return result

    def test_capability_uses_only_published_clarification(self):
        standalone = analyze("ถามคุณครับ")
        self.assertEqual(standalone.acts[0].function, "ASK_TOPIC")
        opening = self.turn("ทำไรได้")
        self.assertEqual((opening.strategy, opening.publication), ("CLARIFY_CAPABILITY", "PUBLISHED"))
        follow = self.turn("ถามคุณครับ")
        self.assertEqual(follow.strategy, "CAPABILITY_LIMIT")
        self.assertEqual(follow.context_origin, "t1")
        self.assertEqual(self.turn("ถามคุณครับ").strategy, "ASK_TOPIC")
        self.turn("ทำไรได้", fail=True)
        self.assertEqual(self.turn("ถามคุณครับ").strategy, "ASK_TOPIC")
        self.turn("ทำไรได้")
        self.turn("วันนี้เหนื่อยมาก")
        self.assertEqual(self.turn("ถามคุณครับ").strategy, "ASK_TOPIC")
        self.turn("พรุ่งนี้ทำไรได้")
        self.assertEqual(self.turn("ถามคุณครับ").strategy, "ASK_TOPIC")

    def test_existing_cause_projection_and_failed_short_write(self):
        opening = self.turn("วันนี้เหนื่อย")
        self.assertEqual(analyze("สอบมา").acts[0].function, "SHARE")
        reply = self.turn("สอบมา")
        self.assertEqual(reply.context_origin, opening.turn_id)
        self.assertEqual(reply.resolved_frames[0].concept, "EXAM")
        result = self.e.step(self.s, "จำไว้ว่า ฉันมีหนังสือ 3 เล่ม", write=lambda _: 1, flush=lambda: None)
        self.assertEqual(result.publication, "PUBLICATION_UNCONFIRMED")
        self.assertFalse(result.state.memory.facts)
        self.assertEqual(result.memory_validation, "WRITE")

    def test_processing_failure_cannot_publish_or_commit(self):
        from unittest.mock import patch
        before = self.s
        sink = io.StringIO()
        with patch.object(self.e.memory, "prepare", side_effect=RuntimeError("synthetic validation fault")):
            with self.assertRaisesRegex(RuntimeError, "synthetic validation fault"):
                self.e.step(before, "จำไว้ว่า ฉันมีหนังสือ 2 เล่ม", write=sink.write, flush=sink.flush)
        self.assertEqual(sink.getvalue(), "")
        self.assertFalse(before.memory.facts)
        self.assertEqual(before.conversation.version.sequence, 0)

    def test_owned_memory_quantity_attribute_and_correction(self):
        self.assertEqual(self.turn("ฉันมีหนังสือกี่เล่ม").memory_status, "UNKNOWN")
        first = self.turn("จำไว้ว่า ฉันมีหนังสือ 0 เล่ม")
        self.assertEqual(first.memory_status, "WRITE")
        self.assertIn("0 เล่ม", self.turn("ฉันมีหนังสือกี่เล่ม").text)
        self.assertEqual(self.turn("แก้จำนวนหนังสือของฉันเป็น 3 เล่ม").memory_status, "WRITE")
        self.assertIn("3 เล่ม", self.turn("ฉันมีหนังสือกี่เล่ม").text)
        self.assertEqual(self.turn("จำไว้ว่า จักรยานของฉันสีแดง").memory_status, "WRITE")
        self.assertIn("สีแดง", self.turn("จักรยานของฉันสีอะไร").text)
        self.assertEqual(self.turn("จำไว้ว่า ฉันมีหนังสือ 4 เล่ม").memory_status, "CONFLICT")
        self.assertIn("3 เล่ม", self.turn("ฉันมีหนังสือกี่เล่ม").text)

    def test_reference_requires_matching_unit_or_explicit_choice(self):
        self.turn("จำไว้ว่า ฉันมีหนังสือ 2 เล่ม")
        self.turn("จำไว้ว่า ฉันมีจักรยาน 1 คัน")
        self.assertIn("2 เล่ม", self.turn("มีกี่เล่ม").text)
        self.turn("จำไว้ว่า ฉันมีสมุด 5 เล่ม")
        ask = self.turn("มีกี่เล่ม")
        self.assertEqual(ask.strategy, "CLARIFY_MEMORY_REFERENT")
        follow = self.turn("สมุด")
        self.assertEqual(follow.context_origin, ask.turn_id)
        self.assertIn("5 เล่ม", follow.text)
        self.assertNotEqual(self.turn("สมุด").strategy, "MEMORY_READ")

    def test_failure_ownership_scope_name_reset(self):
        first = self.turn("จำไว้ว่า ฉันมีหนังสือ 3 เล่ม", fail=True)
        self.assertEqual(first.publication, "PUBLICATION_UNCONFIRMED")
        self.assertNotEqual(first.memory_status, "WRITE")
        for text in ("เขามีหนังสือ 5 เล่ม", "จำไว้ว่า เขามีหนังสือ 5 เล่ม", "ถ้าฉันมีหนังสือ 3 เล่ม",
                     "จำไว้ว่า ฉันไม่ได้มีหนังสือ 3 เล่ม", 'จำไว้ว่า “ฉันมีหนังสือ 3 เล่ม”',
                     "ฉันอยากมีหนังสือ 3 เล่ม"):
            self.assertNotEqual(self.turn(text).memory_status, "WRITE")
        self.assertEqual(self.turn("ฉันมีหนังสือกี่เล่ม").memory_status, "UNKNOWN")
        self.turn("ผมชื่อสมชาย")
        self.assertIn("สมชาย", self.turn("ผมชื่ออะไร").text)
        self.turn("จำไว้ว่า ฉันมีหนังสือ 2 เล่ม")
        last = self.s
        self.s = self.e.reset_session(self.s)
        self.assertGreater(self.s.conversation.version.generation, last.conversation.version.generation)
        self.assertEqual(self.turn("ฉันมีหนังสือกี่เล่ม").memory_status, "UNKNOWN")
        self.assertNotIn("สมชาย", self.turn("ผมชื่ออะไร").text)

    def test_foreign_stale_key_rejected_before_write(self):
        from thai_ai.conversation import TurnKey
        for key in (TurnKey("another", 0, 1), TurnKey("trial", 1, 1)):
            with self.assertRaises(ValueError):
                self.turn("จำไว้ว่า ฉันมีหนังสือ 2 เล่ม", key=key)
        key = TurnKey("trial", 0, 1)
        self.turn("จำไว้ว่า ฉันมีหนังสือ 2 เล่ม", key=key)
        with self.assertRaises(ValueError):
            self.turn("แก้จำนวนหนังสือของฉันเป็น 8 เล่ม", key=key)
        self.assertIn("2 เล่ม", self.turn("ฉันมีหนังสือกี่เล่ม").text)
