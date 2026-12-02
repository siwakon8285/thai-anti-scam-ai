"""Contract probes through the real Analyzer and Planner entry points."""

import unittest

from tests.linguistic_oracle import ANALYZER, PLANNER, context_fixture, require_module


class LinguisticPipelineTests(unittest.TestCase):
    def test_guarded_variants_compose_with_question_and_particle_slots(self):
        api = require_module(self, ANALYZER)
        for text, predicate in (
            ("ฉันทำไรได้คะ", "CAPABILITY"),
            ("คุณทำอารัยอยู่ครับ", "DO_ACTIVITY"),
        ):
            with self.subTest(text=text):
                result = api.analyze(text)
                frames = [frame for item in result.candidates if item.id in result.selected
                          for frame in item.interpretation.frames]
                self.assertEqual([item.predicate for item in frames], [predicate])
                self.assertFalse(result.write_authorized)
        for text in ("คุณทำไรฝุ่น", "เพื่อนผมดีครับที่งานผ่าน"):
            with self.subTest(text=text):
                result = api.analyze(text)
                functions = {act.function for item in result.candidates if item.id in result.selected
                             for act in item.interpretation.acts}
                self.assertFalse({"GREET", "REQUEST_INFO"} & functions)

    def test_real_reference_evidence_controls_fact_disclosure(self):
        api = require_module(self, ANALYZER)
        planner = require_module(self, PLANNER)
        text = "ตอนนี้อันนั้นสีอะไร"
        outcomes = {
            "ONE": ("DIRECT_ANSWER", ("เขียว",)),
            "TWO": ("REFERENCE_CLARIFY", ()),
            "SWITCHED": ("REFERENCE_CLARIFY", ()),
            "EXPIRED": ("REFERENCE_CLARIFY", ()),
        }
        for label, (strategy, colors) in outcomes.items():
            with self.subTest(label=label):
                context = context_fixture(api, label)
                answers = tuple(planner.Answer(fact.predicate, fact.target_id, "VALUE", fact.value,
                                               api.Evidence("CONTEXT_ORIGIN", fact.origin))
                                for fact in context.facts)
                result = planner.plan_response(api.analyze(text, context=context), available_answers=answers)
                self.assertEqual(result.strategy, strategy)
                self.assertEqual(tuple(color for color in ("เขียว", "ฟ้า") if color in result.allowed_content), colors)

    def test_real_negated_quoted_and_hypothetical_affect_do_not_assert_user_mood(self):
        api = require_module(self, ANALYZER)
        planner = require_module(self, PLANNER)
        actual = planner.plan_response(api.analyze("ตอนนี้ฉันเสียใจ"))
        self.assertEqual(actual.strategy, "EMPATHETIC_ACK")
        for text in ("ตอนนี้ฉันไม่เสียใจ", "เพื่อนบอกว่า “ผมเสียใจ”", "ถ้าฉันแพ้คงเสียใจ",
                     "ถ้าฉันแพ้ ฉันเสียใจ", "ฉันไม่เสียใจแล้ว"):
            with self.subTest(text=text):
                result = api.analyze(text)
                self.assertTrue(result.selected)
                self.assertNotEqual(planner.plan_response(result).strategy, "EMPATHETIC_ACK")
                self.assertFalse(result.write_authorized)
        uncertain_name = api.analyze("ผมชื่อปริม?")
        frames = [frame for item in uncertain_name.candidates if item.id in uncertain_name.selected
                  for frame in item.interpretation.frames]
        self.assertEqual([(frame.predicate, frame.mode) for frame in frames], [("NAME", "QUESTIONED")])
        self.assertEqual(planner.plan_response(uncertain_name).strategy, "CONTEXT_CLARIFY")

    def test_real_output_reuses_caller_history_without_mutating_analysis(self):
        api = require_module(self, ANALYZER)
        planner = require_module(self, PLANNER)
        analysis = api.analyze("สวัสดีค่ะ")
        plan = planner.plan_response(analysis)
        self.assertEqual(plan.strategy, "SOCIAL_ACK")
        self.assertIsNotNone(plan.variant_id)
        recent = (plan.variant_id,)
        varied = planner.plan_response(analysis, recent_variants=recent)
        self.assertEqual((varied.strategy, varied.allowed_content), (plan.strategy, plan.allowed_content))
        self.assertNotEqual(varied.variant_id, plan.variant_id)
        self.assertEqual(planner.plan_response(analysis, recent_variants=recent), varied)
        self.assertEqual(planner.plan_response(analysis), plan)
