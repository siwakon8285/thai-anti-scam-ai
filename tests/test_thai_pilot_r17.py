"""Frozen owner-derived and independent semantic-to-response checks."""

import unittest

from experiments.thai_pilot import analyze


OWNER = (
    "ดีครับ", "สวสดี", "ทำไรได้", "ถามคุณครับ", "ถามคุณ",
    "วันนี้ไม่ได้ไปเรียน", "เพราะเป็นวันหยุด", "ผมหิวข้าวมาก", "ไม่รู้จะกินอะไรดีช่วยแนะนำหน่อย",
)

from tests._pilot_provenance_fixtures import plan_owned


class R17Tests(unittest.TestCase):
    def test_owner_semantic_oracle(self):
        a = [analyze(text, conversation_foundation=False, graph_profile="E") for text in OWNER]
        self.assertEqual([r.status for r in a], ["UNSUPPORTED", "SUPPORTED", "SUPPORTED",
                         "UNSUPPORTED", "UNSUPPORTED", "SUPPORTED", "UNSUPPORTED", "UNSUPPORTED", "UNSUPPORTED"])
        b = [analyze(text) for text in OWNER]
        self.assertTrue(all(r.status == "SUPPORTED" for r in b))
        self.assertEqual([r.acts[-1].function for r in b],
                         ["SOCIAL_OPEN", "GREET", "REQUEST_INFO", "ASK_TOPIC", "ASK_TOPIC",
                          "SHARE", "EXPLAIN_REASON", "STATE", "REQUEST_ADVICE"])
        self.assertTrue(any(s.decision == "ACCEPTED" and s.edit.operation == "INSERT" for s in b[1].spelling))
        self.assertIsNone(b[2].frames[0].actor)
        self.assertIn("คุณทำอะไรได้", b[2].plan.text)
        for question in b[3:5]:
            self.assertEqual((question.frames[0].object, question.frames[0].requested_role),
                             ("ADDRESSEE", "THEME"))
            self.assertIsNone(question.acts[0].antecedent_turn_id)
        event, = b[5].frames
        self.assertEqual((event.concept, event.time, event.polarity, event.direction),
                         ("LEARN", "PRESENT", "NEGATIVE", "AWAY"))
        self.assertIn("วันนี้ไม่ได้ไปเรียน", b[5].plan.text)
        self.assertEqual((b[6].frames[0].concept, b[6].frames[0].scope), ("HOLIDAY", "REASON_FRAGMENT"))
        hunger, = b[7].frames
        self.assertEqual((hunger.predicate, hunger.concept, hunger.actor, hunger.degree, hunger.object),
                         ("FEEL", "HUNGER", "SPEAKER", "HIGH", None))
        uncertainty, request = b[8].frames
        self.assertEqual((uncertainty.concept, uncertainty.polarity), ("KNOW", "NEGATIVE"))
        self.assertEqual((request.concept, request.requested_role), ("EAT", "THEME"))
        self.assertEqual(b[8].plan.answer_availability, "SUPPORTED_EXAMPLES")

    def test_independent_event_realization(self):
        examples = (
            ("เมื่อวานเขาไม่ได้ไปสอบ", "เมื่อวานคนที่พูดถึงไม่ได้ไปสอบ"),
            ("วันนี้ผมกำลังไปทำงาน", "วันนี้คุณกำลังไปทำงานอยู่"),
            ("ฉันไม่อยากไปเรียน", "คุณไม่อยากไปเรียน"),
            ("ฉันอยากไม่ไปเรียน", "คุณอยากไม่ไปเรียน"),
            ("พรุ่งนี้เขาจะไม่ไปเรียน", "พรุ่งนี้คนที่พูดถึงจะไม่ไปเรียน"),
        )
        for raw, expected in examples:
            with self.subTest(raw=raw):
                reply = plan_owned(analyze(raw), conversation_foundation=True)
                self.assertIn(expected, reply.text)

    def test_independent_advice_planning_with_and_without_answer(self):
        for raw, concept, expected in (("ดื่มอะไรดี", "DRINK", "SUPPORTED_EXAMPLES"),
                                       ("อ่านอะไรดี", "READ", "UNAVAILABLE")):
            analysis = analyze(raw)
            self.assertEqual(analysis.frames[0].concept, concept)
            response = plan_owned(analysis, conversation_foundation=True)
            self.assertEqual(response.answer_availability, expected)
            if concept == "DRINK":
                self.assertIn("น้ำเปล่า", response.text)
            else:
                self.assertNotIn("น้ำเปล่า", response.text)

    def test_generalization_and_controls(self):
        for text, act, concept in (
            ("แม่หิวน้ำมาก", "STATE", "THIRST"),
            ("ผมไม่ได้หิวข้าว", "STATE", "HUNGER"),
            ("เพราะเหนื่อย", "EXPLAIN_REASON", "TIREDNESS"),
            ("วันนี้เป็นวันทำงาน", "STATE", "WORKDAY"),
            ("เขาถามคุณ", "SHARE", "ASK_QUESTION"),
            ("ไม่รู้จะดื่มอะไรดีช่วยแนะนำหน่อย", "REQUEST_ADVICE", "DRINK"),
            ("ช่วยแนะนำหน่อย", "REQUEST_ADVICE", "ADVISE"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertEqual((result.acts[-1].function, result.frames[-1].concept), (act, concept))
        self.assertEqual(analyze("ผมไม่ได้หิวข้าว").frames[0].polarity, "NEGATIVE")
        self.assertEqual(analyze("ช่วยแนะนำหน่อย").plan.answer_availability, "NEEDS_TOPIC")
        self.assertEqual(analyze("ดี").status, "UNSUPPORTED")
        self.assertFalse(analyze("หนูชื่อหิวข้าว ๒").frames)
        reason = analyze("เพราะฉันมีน้ำ")
        self.assertNotIn("ทำกิจกรรม", reason.plan.text)
        self.assertIn("ถามพ่อ", analyze("เขาถามพ่อ").plan.text)
        linked = analyze("วันนี้ไปกินข้าวเพราะเป็นวันหยุด")
        self.assertEqual(linked.status, "SUPPORTED")
        self.assertEqual([relation.kind for relation in linked.relations], ["CAUSE"])
        self.assertIn("วันนี้ไปกินข้าว", linked.plan.text)
        self.assertIn("เพราะเป็นวันหยุด", linked.plan.text)
