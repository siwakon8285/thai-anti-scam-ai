"""Public oracles for participant roles, scope and pragmatic transfer."""

import unittest

from experiments.thai_pilot import Budget, analyze

from tests._pilot_provenance_fixtures import plan_owned


class PragmaticsTests(unittest.TestCase):
    def test_person_role_and_register_transfer(self):
        for raw, actor, concept in (
            ("มึงเป็นใคร", "ADDRESSEE", "IDENTITY"),
            ("กูไม่ได้ไปเรียน", "SPEAKER", "LEARN"),
            ("กูอยากหยุดอ่าน", "SPEAKER", "READ"),
            ("มึงกำลังวิ่งช้าไหม", "ADDRESSEE", "RUN"),
        ):
            with self.subTest(raw=raw):
                result = analyze(raw)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.actor, frame.concept, frame.register), (actor, concept, "VULGAR"))
                self.assertEqual(result.view.raw, raw)
                self.assertEqual(result.spelling, ())
                self.assertTrue(any(x.function == "PERSON_MARKER" and x.role == actor
                                    for x in result.pragmatic_evidence))
                self.assertNotIn(raw.split(" ")[0][0:2], result.plan.text)

    def test_referent_ambiguity_and_no_subject_from_vocative(self):
        result = analyze("แกเป็นใคร")
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertEqual({f.actor for c in result.candidates for f in c.frames}, {"THIRD_PARTY", "ADDRESSEE"})
        self.assertEqual(result.plan.strategy, "CLARIFY_REFERENT")
        event = analyze("แกกำลังอ่านหนังสือเร็ว")
        self.assertEqual((event.status, event.plan.strategy), ("AMBIGUOUS", "CLARIFY_REFERENT"))
        result = analyze("ไอ้บ้า, วันนี้เหนื่อยมาก")
        self.assertEqual(result.status, "SUPPORTED")
        self.assertIsNone(result.frames[0].actor)
        self.assertTrue(any(x.function == "VOCATIVE" and x.role == "ADDRESSEE" for x in result.pragmatic_evidence))
        self.assertNotIn("บ้า", result.plan.text)

    def test_unresolved_fragments_and_literal_control(self):
        for raw in ("ไอ้ห่า", "ไอ้โง่", "ไอ้สัส", "ไอ้ควย", "ควย", "สัส"):
            with self.subTest(raw=raw):
                result = analyze(raw)
                self.assertEqual(result.plan.strategy, "CLARIFY_EXPRESSION")
                self.assertFalse(result.frames)
                self.assertTrue(all(x.role is None for x in result.pragmatic_evidence))
                self.assertFalse(any(x.function == "EVALUATIVE_PREDICATE" for x in result.pragmatic_evidence))
                self.assertNotIn(raw, result.plan.text)
        result = analyze("คำว่า ควย หมายถึงอะไร")
        self.assertTrue(any(x.entry.status == "LEXICAL_ONLY" and x.surface == "ควย" for x in result.lexemes))
        self.assertFalse(any(x.function == "VOCATIVE" for x in result.pragmatic_evidence))

    def test_reported_and_evaluative_scope(self):
        for raw, polarity in (("เขาไม่โง่", "NEGATIVE"), ("เขาบ้า", "POSITIVE")):
            result = analyze(raw)
            frame, = result.frames
            self.assertEqual((frame.predicate, frame.actor, frame.polarity),
                             ("EVALUATION", "THIRD_PARTY", polarity))
            self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_EVALUATION")
        result = analyze('เขาพูดว่า“มึงโง่”')
        self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
        self.assertEqual(result.frames[-1].scope, "QUOTED")
        self.assertIsNone(result.frames[-1].actor)
        self.assertTrue(any(x.scope == "QUOTED" and x.role is None for x in result.pragmatic_evidence))

    def test_intensities_and_budget(self):
        for raw, concept in (("กูโคตรเหนื่อย", "TIREDNESS"), ("ฉันโคตรเบื่อ", "BOREDOM")):
            result = analyze(raw)
            frame, = result.frames
            self.assertEqual((frame.concept, frame.degree), (concept, "EXTREME"))
            self.assertTrue(any(x.function == "INTENSIFIER" for x in result.pragmatic_evidence))
            self.assertNotIn("โคตร", result.plan.text)
        result = analyze("กูโคตรเหนื่อย", budget=Budget(max_edges=1))
        self.assertEqual(result.status, "ABSTAIN")

    def test_planner_independent_of_input_register(self):
        for raw, register in (("คุณเป็นใคร", "UNMARKED"), ("มึงเป็นใคร", "VULGAR")):
            analysis = analyze(raw)
            self.assertEqual(analysis.frames[0].register, register)
            result = plan_owned(analysis)
            self.assertEqual(result.strategy, "ANSWER_IDENTITY")
            self.assertIn("thai-anti-scam-ai", result.text)
