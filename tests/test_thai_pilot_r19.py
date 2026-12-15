"""Public independent oracles for compositional event transfer."""

import unittest
from dataclasses import replace

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.planner import plan


class CompositionalEventTests(unittest.TestCase):
    def event(self, text):
        result = analyze(text)
        self.assertEqual(result.status, "SUPPORTED")
        frame, = result.frames
        self.assertIsNotNone(frame.event)
        self.assertEqual(text, result.view.raw)
        return result, frame

    def test_lexical_features_and_family_transfer(self):
        for text, concept, manner in (
            ("ฉันกำลังวิ่งช้า", "RUN", "SLOW"),
            ("ฉันกำลังอ่านหนังสือเร็ว", "READ", "FAST"),
            ("ฉันกำลังทำงานช้า", "WORK", "SLOW"),
        ):
            with self.subTest(text=text):
                result, frame = self.event(text)
                self.assertEqual((frame.concept, frame.actor, frame.aspect), (concept, "SPEAKER", "ONGOING"))
                modifier, = frame.event.modifiers
                self.assertEqual((modifier.kind, modifier.value), ("MANNER", manner))
                a, b = modifier.evidence.raw_span
                self.assertEqual(text[a:b], modifier.surface)
                self.assertTrue(any(edge.entry.kind == "MANNER" and edge.entry.status == "GROUNDED"
                                    for edge in result.candidates[result.selected_indices[0]].lexical_path))

    def test_attachment_and_unseen_combinations(self):
        rows = (
            ("ฉันอ่านหนังสือเร็วมากทุกวัน", "หนังสือ", ("MANNER", "DEGREE", "FREQUENCY")),
            ("ฉันทำงานช้าสองชั่วโมง", None, ("MANNER", "DURATION")),
            ("เมื่อวานฉันไปวิ่งช้า", None, ("MANNER",)),
        )
        for text, theme, expected in rows:
            with self.subTest(text=text):
                result, frame = self.event(text)
                self.assertEqual(frame.object, theme)
                self.assertEqual(tuple(m.kind for m in frame.event.modifiers), expected)
                self.assertIn("ช้า" if "ช้า" in text else "เร็วมากทุกวัน", result.plan.text)
                if text.startswith("เมื่อวาน"):
                    self.assertEqual((frame.time, frame.direction), ("PAST", "AWAY"))
                    self.assertIn("เมื่อวานคุณไปวิ่งช้า", result.plan.text)

    def test_event_phase_transfer(self):
        for text, concept, operators, wording in (
            ("ฉันเริ่มทำงาน", "WORK", ("START",), "เริ่มทำงาน"),
            ("ฉันหยุดกินข้าว", "EAT", ("STOP",), "หยุดกินข้าว"),
            ("ฉันอ่านหนังสือเสร็จ", "READ", ("FINISH",), "อ่านหนังสือเสร็จ"),
            ("ฉันกำลังเริ่มเขียน", "WRITE", ("ONGOING", "START"), "กำลังเริ่มเขียน"),
        ):
            with self.subTest(text=text):
                result, frame = self.event(text)
                self.assertEqual(frame.concept, concept)
                self.assertEqual(tuple(op.value for op in frame.event.operators), operators)
                self.assertIn(wording, result.plan.text)
                self.assertEqual(result.acts[0].function, "SHARE")

    def test_operator_order_and_question(self):
        for text, values, wording in (
            ("ฉันไม่อยากหยุดอ่าน", ("NEGATIVE", "DESIRED", "STOP"), "ไม่อยากหยุดอ่าน"),
            ("ฉันอยากไม่หยุดอ่าน", ("DESIRED", "NEGATIVE", "STOP"), "อยากไม่หยุดอ่าน"),
            ("ฉันไม่ต้องเริ่มทำงาน", ("NEGATIVE", "OBLIGATED", "START"), "ไม่ต้องเริ่มทำงาน"),
            ("ฉันต้องไม่เริ่มทำงาน", ("OBLIGATED", "NEGATIVE", "START"), "ต้องไม่เริ่มทำงาน"),
            ("ฉันดื่มน้ำชาไม่ไหว", ("NEGATIVE", "ABLE"), "ดื่มน้ำชาไม่ไหว"),
            ("เขาเริ่มวิ่งไหม", ("QUESTIONED", "START"), "ยังยืนยันไม่ได้"),
        ):
            with self.subTest(text=text):
                result, frame = self.event(text)
                self.assertEqual(tuple(op.value for op in frame.event.operators), values)
                self.assertIn(wording, result.plan.text)
                if "ไหม" in text:
                    self.assertEqual((frame.modality, result.acts[0].function), ("QUESTIONED", "CONFIRM"))

    def test_clause_scope_and_pragmatics(self):
        for text, relation, scopes in (
            ("ฉันเริ่มทำงานแต่เขาหยุดอ่าน", "CONTRAST", ("DIRECT", "DIRECT")),
            ("เขาพูดว่า“ฉันหยุดอ่าน”", "ELABORATION", ("DIRECT", "QUOTED")),
            ("ถ้าฉันหยุดวิ่งเขาจะเริ่มทำงาน", "CONDITION", ("HYPOTHETICAL", "HYPOTHETICAL")),
        ):
            with self.subTest(text=text):
                reading = analyze(text)
                self.assertEqual(reading.status, "SUPPORTED")
                self.assertEqual(tuple(f.scope for f in reading.frames), scopes)
                self.assertEqual(reading.relations[0].kind, relation)
                self.assertTrue(reading.frames[-1].event)
                if relation != "CONTRAST":
                    self.assertEqual(reading.plan.strategy, "ACKNOWLEDGE_SCOPED")
        standalone = analyze("หยุด")
        self.assertEqual((standalone.status, standalone.plan.strategy), ("AMBIGUOUS", "CLARIFY"))
        self.assertEqual({act.function for c in standalone.candidates for act in c.acts}, {"STOP_TOPIC", "CLOSE"})

    def test_negative_controls_and_budget(self):
        for text in ("ฉันหยุดหนังสือ", "ฉันวิ่งช้าเร็ว", "ฉันหยุดวิ่งสองชั่วโมง", "ฉันเริ่มอ่านช้า", "ฉันดื่มข้าวช้า"):
            with self.subTest(text=text):
                reading = analyze(text)
                self.assertNotEqual(reading.status, "SUPPORTED")
                self.assertFalse(any(x.decision == "ACCEPTED" for x in reading.spelling))
        exhausted = analyze("ฉันทำงานช้า", budget=Budget(max_edges=1))
        self.assertEqual(exhausted.status, "ABSTAIN")
        self.assertFalse(exhausted.frames)

    def test_spelling_and_evidence(self):
        result, frame = self.event("ฉันดื่มน้้ำชาไม่ไหว")
        self.assertEqual(frame.object, "น้ำชา")
        self.assertEqual(tuple(op.value for op in frame.event.operators), ("NEGATIVE", "ABLE"))
        accepted, = (p for p in result.spelling if p.decision == "ACCEPTED")
        self.assertEqual(accepted.edit.operation, "DELETE")
        self.assertEqual(accepted.edit.evidence.mapping, "EXACT")

    def test_independent_planner_representation(self):
        from experiments.thai_pilot.model import Act, Frame
        from experiments.thai_pilot.features import EventComposition, Modifier, Operator

        surface = view("ข้อความสมมติ")
        frame = Frame("DO_ACTIVITY", "READ", actor="SPEAKER", object="หนังสือ", time="PAST",
                      event=EventComposition("อ่าน", (Modifier("MANNER", "SLOW", "ช้า"),),
                                             (Operator("PHASE", "START"),)))
        act = Act("SHARE", (0, len(surface.nfc)))
        for changes, wording in (
            ({}, "ก่อนหน้านี้คุณเริ่มอ่านหนังสือช้า"),
            ({"actor": "THIRD_PARTY", "time": "FUTURE"}, "ในอนาคตคนที่พูดถึงจะเริ่มอ่านหนังสือช้า"),
        ):
            with self.subTest(changes=changes):
                result = plan(surface, "SUPPORTED", (), (replace(frame, **changes),), (act,), ())
                self.assertIn(wording, result.text)

    def test_communication_family_uses_same_event_slots(self):
        for text, expected_modifiers, expected_operators in (
            ("เขาพูดคุยบ่อย", ("FREQUENCY",), ()),
            ("เขาเริ่มพูดคุย", (), ("START",)),
        ):
            with self.subTest(text=text):
                result, frame = self.event(text)
                self.assertEqual((frame.concept, frame.actor), ("CONVERSE", "THIRD_PARTY"))
                self.assertEqual(tuple(m.kind for m in frame.event.modifiers), expected_modifiers)
                self.assertEqual(tuple(op.value for op in frame.event.operators), expected_operators)
                self.assertIn("พูดคุย", result.plan.text)

        sequence = analyze("เขาเริ่มเขียนแล้วฉันหยุดอ่าน")
        self.assertEqual(sequence.status, "SUPPORTED")
        self.assertEqual([link.kind for link in sequence.relations], ["TEMPORAL"])
        self.assertIn("เริ่มเขียน แล้วคุณหยุดอ่าน", sequence.plan.text)
